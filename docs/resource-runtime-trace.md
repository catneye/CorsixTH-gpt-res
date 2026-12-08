# Runtime resource tracing

This procedure records resource access by a running CorsixTH process. It is intended to validate the static inventory and reveal lazy-loaded resources that are only requested after opening particular screens or playing particular game situations.

## Scope and compatibility

The patch point below is in `CorsixTH/Lua/app.lua`, inside `App:init()`, immediately after the filesystem module is loaded. Depending on the engine revision, the line is either `cth_require("filesystem")` or `corsixth.require("filesystem")`. In the user's tested local revision it is:

```lua
  corsixth.require("filesystem")
```

The insertion is before:

```lua
local good_install_folder, error_message, charset = self:checkInstallFolder()
```

At this point the `FileSystem` class is loaded. The `App` methods are already defined because the Lua module has been loaded before `App:init()` is called.

The trace is diagnostic only. It does not change lookup order, return values, decompression, or file contents. It logs:
- `FileSystem:listFiles`, `readContents`, `fileExists`, `fileSize`, and `fileUri`;
- `App:readDataFile`, `readBitmapDataFile`, and `readMapDataFile`;
- direct `io.open` calls (including bitmap, custom graphics/font, map, save, and configuration paths);
- `lfs.dir` directory enumeration.

It does not log the content of any file.

## Apply the patch automatically (recommended)

The repository includes `tools/apply-resource-trace.py`. It recognizes either supported filesystem-require spelling and refuses to patch unless exactly one is present. From the resource repository checkout, run:

```bash
python3 tools/apply-resource-trace.py ~/game/CorsixTH/CorsixTH-src/CorsixTH/Lua/app.lua
```

The script verifies the expected insertion marker, creates a byte-for-byte backup named `app.lua.resource-trace.bak`, and inserts a marked trace block. It refuses to patch if the backup already exists, if the block is already present, or if the expected marker is missing. It does not modify any other engine file.

To remove the instrumentation after the run:

```bash
python3 tools/apply-resource-trace.py --remove ~/game/CorsixTH/CorsixTH-src/CorsixTH/Lua/app.lua
```

The backup is deliberately retained for comparison/recovery.

## Manual instrumentation patch

If applying manually, insert the following block immediately after `cth_require("filesystem")` inside `App:init()`:

```lua
  -- TEMPORARY resource inventory trace. Remove after the audit.
  do
    local trace_path = "/tmp/corsixth-resource-trace.log"
    local trace_file = assert(io.open(trace_path, "w"))
    local real_io_open = io.open
    local real_lfs_dir = lfs.dir

    local function trace(operation, path, extra)
      trace_file:write(
        os.date("!%Y-%m-%dT%H:%M:%SZ"),
        "\t", operation,
        "\t", tostring(path or ""),
        extra and ("\t" .. tostring(extra)) or "",
        "\n"
      )
      trace_file:flush()
    end

    local function wrap_method(class_table, method_name)
      local original = class_table[method_name]
      if type(original) ~= "function" then
        trace("TRACE-WARNING", method_name, "method not found")
        return
      end
      class_table[method_name] = function(self, ...)
        local args = {...}
        local path_parts = {}
        for _, part in ipairs(args) do
          path_parts[#path_parts + 1] = tostring(part)
        end
        trace(method_name, table.concat(path_parts, "/"))
        return original(self, ...)
      end
    end

    -- FileSystem methods accept a virtual path plus optional path segments.
    wrap_method(FileSystem, "listFiles")
    wrap_method(FileSystem, "readContents")
    wrap_method(FileSystem, "fileExists")
    wrap_method(FileSystem, "fileSize")
    wrap_method(FileSystem, "fileUri")

    -- App methods accept a path or a directory/name pair.
    wrap_method(App, "readDataFile")
    wrap_method(App, "readBitmapDataFile")
    wrap_method(App, "readMapDataFile")

    io.open = function(path, mode)
      trace("io.open", path, mode)
      return real_io_open(path, mode)
    end

    lfs.dir = function(path)
      trace("lfs.dir", path)
      return real_lfs_dir(path)
    end

    trace("TRACE-START", trace_path, "temporary instrumentation active")
  end
```

The script's trace file is opened before `io.open` is wrapped, so the trace writer does not recursively trace itself. Each record is flushed immediately to reduce loss if the process exits abnormally. The insertion point is inside `App:init()`, where the file-scope `lfs` local and the global `FileSystem` / `App` classes are available in the inspected upstream source.

If `App` is not visible as a global in a locally modified engine revision, omit the three `wrap_method(App, ...)` lines; `FileSystem`, `io.open`, and `lfs.dir` still provide the main access record. Do not silently adapt the patch to an unknown class layout.

## Run procedure

1. Make a backup of the local `CorsixTH/Lua/app.lua`.
2. Apply the temporary block at the exact insertion point.
3. Start the same binary and data configuration used for normal development.
4. Reach the main menu and leave it open briefly.
5. Start a campaign and play until the map is fully loaded.
6. Visit every screen that is available in that run: staff, research, bank/finances, objectives, options, room/build menus, hire dialogs, award screens, and any other optional panels.
7. Trigger representative gameplay that loads objects and animations: patients, staff, machines, doors, windows, room construction/editing, repairs, and level transitions.
8. If movie playback, music, or sound is enabled, let at least one of each play. If the run is demo-only, record that fact.
9. Exit normally and preserve `/tmp/corsixth-resource-trace.log`.
10. Restore the original `app.lua` so the diagnostic code does not become a permanent engine modification.

A single session cannot prove that every conditional resource has been loaded. The log should be labelled with the build/branch, data set (full/demo), enabled features (FFmpeg/audio), and the screens/gameplay actually exercised.

## Reading the trace

- `readContents` and `readDataFile` are the primary resource reads through CorsixTH's filesystem abstraction.
- `readBitmapDataFile` and `io.open` expose paths that bypass the ordinary `App:readDataFile` route.
- `listFiles` and `lfs.dir` expose directory-based discovery. A listed file is not necessarily read or required.
- `fileExists` / `fileSize` may be validation or optional-feature probes, not actual loads.
- `fileUri` usually indicates a resource handed to an external decoder (notably movies); the decoder's later reads may not pass through Lua.
- Repeated accesses are expected. Deduplicate by operation and normalized path, but retain the raw log as evidence.
- Paths under save, screenshot, config, log, user music, or user-selected directories are not automatically part of the replaceable Theme Hospital resource set.

The trace does not see every file read performed internally by a native library after receiving a URI, nor operating-system library loads. Those require separate OS-level tracing if they become relevant.

## Output expected from the audit

For each unique path, classify it as one of:
1. original Theme Hospital resource required at runtime;
2. CorsixTH-owned resource;
3. user data/configuration/save;
4. optional external resource (SoundFont, user music, movie decoder input);
5. directory enumeration only;
6. startup validation/probe;
7. unresolved.

Do not infer that a resource is mandatory merely because it appears in the log. Conversely, absence from one run is not proof of irrelevance: lazy or conditional paths may not have been exercised.


## First captured run (2026-12-08)

The first trace from the user's local demo installation has been captured and documented in the runtime section of [resource-inventory.md](resource-inventory.md). It covers startup, the main menu, loading and playing the demo level, selected lazy dialogs/fonts, sound archive access, and autosaves. It does not cover the full-game-only screens or all optional systems.

The user supplied the trace file while the task was in progress. Before removing the instrumentation, confirm that the game session has ended and the trace is complete. Then run the removal command above. The helper retains the original `app.lua.resource-trace.bak`; do not overwrite or delete that backup until the patched file has been compared with it.
