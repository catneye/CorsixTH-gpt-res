#!/usr/bin/env python3
"""Temporarily instrument CorsixTH/Lua/app.lua for resource access tracing.

Usage:
  python3 apply-resource-trace.py /path/to/CorsixTH/Lua/app.lua
  python3 apply-resource-trace.py --remove /path/to/CorsixTH/Lua/app.lua

The script creates app.lua.resource-trace.bak before editing. It refuses to
overwrite an existing backup or to patch an unexpected source layout.
"""
from pathlib import Path
import argparse
import sys

BEGIN = "  -- BEGIN TEMPORARY RESOURCE TRACE"
END = "  -- END TEMPORARY RESOURCE TRACE"

BLOCK = r'''  -- BEGIN TEMPORARY RESOURCE TRACE
  do
    local trace_path = "/tmp/corsixth-resource-trace.log"
    local trace_file, trace_error = io.open(trace_path, "w")
    assert(trace_file, "Cannot create " .. trace_path .. ": " .. tostring(trace_error))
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

    wrap_method(FileSystem, "listFiles")
    wrap_method(FileSystem, "readContents")
    wrap_method(FileSystem, "fileExists")
    wrap_method(FileSystem, "fileSize")
    wrap_method(FileSystem, "fileUri")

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
  -- END TEMPORARY RESOURCE TRACE
'''

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--remove", action="store_true", help="remove the marked block")
    parser.add_argument("app_lua", type=Path)
    args = parser.parse_args()
    path = args.app_lua.expanduser().resolve()
    if not path.is_file():
        sys.exit(f"File not found: {path}")

    source = path.read_text(encoding="utf-8")
    backup = path.with_name(path.name + ".resource-trace.bak")

    if args.remove:
        if BEGIN not in source or END not in source:
            sys.exit("Trace block not found; app.lua left unchanged.")
        start = source.index(BEGIN)
        end = source.index(END, start) + len(END)
        # Remove the block and its following newline, preserving surrounding source.
        if end < len(source) and source[end:end + 1] == "\n":
            end += 1
        path.write_text(source[:start] + source[end:], encoding="utf-8")
        print(f"Removed trace block from {path}")
        if backup.exists():
            print(f"Original backup remains at {backup}; compare before restoring.")
        return

    if BEGIN in source or END in source:
        sys.exit("A trace block is already present; app.lua left unchanged.")
    if backup.exists():
        sys.exit(f"Backup already exists: {backup}; inspect it before proceeding.")
    markers = (
        '  cth_require("filesystem")\\n',
        '  corsixth.require("filesystem")\\n',
    )
    matches = [(marker, source.count(marker)) for marker in markers]
    total_matches = sum(count for _, count in matches)
    if total_matches != 1:
        expected = " or ".join(repr(marker.rstrip("\\n")) for marker, _ in matches)
        sys.exit(
            f"Expected exactly one filesystem require line ({expected}); "
            "app.lua left unchanged."
        )
    marker = next(marker for marker, count in matches if count == 1)

    backup.write_text(source, encoding="utf-8")
    source = source.replace(marker, marker + BLOCK + "\\n", 1)
    path.write_text(source, encoding="utf-8")
    print(f"Instrumented: {path}")
    print(f"Backup:       {backup}")
    print("Trace output: /tmp/corsixth-resource-trace.log")
    print("After the run, remove the block with this script's --remove option.")

if __name__ == "__main__":
    main()
