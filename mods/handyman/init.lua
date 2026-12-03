return function(api)
  api.hooks.register("humanoid.animations", function(animations)
    local anims = TheApp.animation_manager.anims

    local north = anims:getAnimations(32, "gpt_handyman_idle_north")
    local _, east = anims:getAnimations(32, "gpt_handyman_idle_east")

    animations.Handyman.idle_north = north
    animations.Handyman.idle_east = east

    api.log("custom idle north assigned: " .. tostring(north))
    api.log("custom idle east assigned: " .. tostring(east))
  end)

  api.hooks.register("humanoid.sweep_floor_animations", function(animation_numbers)
    local sweep = TheApp.animation_manager.anims:getAnimations(
      32, "gpt_handyman_sweep"
    )

    animation_numbers[2] = sweep

    api.log("custom sweep animation assigned: " .. tostring(sweep))
  end)


  api.hooks.register("humanoid.door_animations", function(door_animations)
    local anims = TheApp.animation_manager.anims
    local handyman = door_animations.Handyman

    local function replace(name, field, direction)
      local north, east = anims:getAnimations(32, name)
      local animation = direction == "north" and north or east
      handyman[field] = animation
      api.log("custom " .. field .. " assigned: " .. tostring(animation))
    end

    replace("gpt_handyman_door_enter", "entering", "east")
    replace("gpt_handyman_door_leave", "leaving", "north")
    replace("gpt_handyman_swing_enter", "entering_swing", "east")
    replace("gpt_handyman_swing_leave", "leaving_swing", "north")
  end)

api.hooks.register("humanoid.use_object_animation", function(anim_table, object, humanoid, phase)
  if humanoid.humanoid_class ~= "Handyman" then
    return
  end

  local object_id = object.object_type.id
  local orientation = object.object_type.orientations[object.direction]
  local handyman_position = orientation and orientation.handyman_position
  api.log("use_object hook: object=" .. tostring(object_id) ..
    ", direction=" .. tostring(object.direction) ..
    ", phase=" .. tostring(phase) ..
    ", object_tile=(" .. tostring(object.tile_x) .. "," .. tostring(object.tile_y) .. ")" ..
    ", handyman_tile=(" .. tostring(humanoid.tile_x) .. "," .. tostring(humanoid.tile_y) .. ")" ..
    ", handyman_position=" .. tostring(handyman_position and handyman_position[1]) ..
    "," .. tostring(handyman_position and handyman_position[2]))

  local anims = TheApp.animation_manager.anims

  if object_id == "cardio" then
    if phase == 0 then
      local _, repair = anims:getAnimations(32, "gpt_handyman_repair_cardio")
      anim_table.Handyman = {
        repair,
        object_visible = true,
        mirror = true,
      }
      TheApp.animation_manager:setStaffMarker(repair, {-21, -13, "px"})
      api.log("custom cardio repair assigned: " .. tostring(repair))

    elseif phase == 1 then
      local _, finish = anims:getAnimations(32, "gpt_handyman_repair_cardio_finish")
      anim_table.Handyman = {
        finish,
        object_visible = true,
        mirror = true,
      }
      TheApp.animation_manager:setStaffMarker(finish, {-20, -13, "px"})
      api.log("custom cardio repair finish assigned: " .. tostring(finish))
    end

  elseif object_id == "slicer" and phase == 0 then
    local _, repair = anims:getAnimations(32, "gpt_handyman_repair_slicer")
    anim_table.Handyman = {
      repair,
      object_visible = true,
      mirror = true,
    }
    TheApp.animation_manager:setStaffMarker(repair, {28, -20, "px"})
    api.log("custom slicer repair assigned: " .. tostring(repair))

  elseif object_id == "hair_restorer" and phase == 0 then
    local repair = anims:getAnimations(32, "gpt_handyman_repair_hair_restorer")
    anim_table.Handyman = {
      repair,
      object_visible = true,
    }
    TheApp.animation_manager:setStaffMarker(repair, {61, -36, "px"})
    api.log("custom hair restorer repair assigned: " .. tostring(repair))

  elseif object_id == "ultrascanner" and phase == 0 then
    local _, repair = anims:getAnimations(32, "gpt_handyman_repair_ultrascanner")
    anim_table.Handyman = {
      repair,
      object_visible = true,
      mirror = true,
    }
    TheApp.animation_manager:setStaffMarker(repair, {60, -4, "px"})
    api.log("custom ultrascanner repair assigned: " .. tostring(repair))

  elseif object_id == "inflator" and phase == 0 then
    local _, repair = anims:getAnimations(32, "gpt_handyman_repair_inflator")
    anim_table.Handyman = {
      repair,
      object_visible = true,
      mirror = true,
    }
    TheApp.animation_manager:setStaffMarker(repair, {59, -3, "px"})
    api.log("custom inflator repair assigned: " .. tostring(repair))

  elseif object_id == "scanner" and phase == -4 then
    local repair = anims:getAnimations(32, "gpt_handyman_repair_scanner")
    anim_table.Handyman = {
      repair,
      object_visible = true,
      mirror = true,
    }
    TheApp.animation_manager:setStaffMarker(repair, {-3, -3, "px"})
    api.log("custom scanner repair assigned: " .. tostring(repair))

  elseif object_id == "operating_table" and phase == 0 then
    local _, repair = anims:getAnimations(32, "gpt_handyman_repair_operating_table")
    anim_table.Handyman = {
      repair,
      object_visible = true,
    }
    TheApp.animation_manager:setStaffMarker(repair, {29, -52, "px"})
    api.log("custom operating table repair assigned: " .. tostring(repair))
  end
end)

end