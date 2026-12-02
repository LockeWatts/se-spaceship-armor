-- Space Exploration only accepts its own wall, gate, clamp and engines as spaceship
-- hull, by name. A plating entity alone would leave the hull open. So each plating
-- has one of Space Exploration's hull pieces hidden on the same tile: Space
-- Exploration sees a sealed hull, while the plating is what the player places,
-- mines and repairs, and what asteroids wear down.
--
-- This script only keeps the two together. It creates the hull piece when a
-- plating is built, removes it when the plating goes, and re-pairs them when a ship
-- move clones both. It does nothing per tick and stores nothing: the pair is found
-- by position.
local shared = require("shared")

local hull_piece_of = shared.hull_piece_of
local plating_names = shared.plating_names
local hull_piece_names = shared.hull_piece_names

local is_plating = {}
for _, name in ipairs(plating_names) do is_plating[name] = true end
local is_hull_piece = {}
for _, name in ipairs(hull_piece_names) do is_hull_piece[name] = true end

-- Set while this script removes one half of a pair, so the removal of the other
-- half is not answered with another removal.
local removing = false

local function hull_pieces_at(surface, position)
  return surface.find_entities_filtered{ name = hull_piece_names, position = position }
end

local function plating_at(surface, position)
  return surface.find_entities_filtered{ name = plating_names, position = position }[1]
end

-- The hidden piece cannot be damaged, mined, opened or rotated. Damage goes to the
-- plating; the piece is only removed together with it.
local function hide(piece)
  piece.destructible = false
  piece.minable_flag = false
  piece.operable = false
  piece.rotatable = false
  -- A gate must not swing open under the plating.
  piece.disabled_by_script = true
end

-- Leaves exactly one hull piece of the right kind under a plating.
local function pair(plating_entity)
  local surface = plating_entity.surface
  local position = plating_entity.position
  local wanted = hull_piece_of[plating_entity.name]
  local kept
  removing = true
  for _, piece in pairs(hull_pieces_at(surface, position)) do
    if piece.name == wanted and not kept then
      kept = piece
    else
      piece.destroy()
    end
  end
  removing = false
  if not kept then
    kept = surface.create_entity{
      name = wanted,
      position = position,
      force = plating_entity.force,
      create_build_effect_smoke = false,
      -- Space Exploration rechecks a ship's hull when something is built on it.
      raise_built = true,
    }
  end
  if kept and kept.valid then hide(kept) end
end

local function on_built(event)
  local entity = event.entity or event.destination
  if entity and entity.valid and is_plating[entity.name] then pair(entity) end
end

-- A ship move clones both halves, in no promised order. Whichever arrives second
-- finds the other and the pair is put right.
local function on_cloned(event)
  local entity = event.destination
  if not (entity and entity.valid) then return end
  if is_plating[entity.name] then
    pair(entity)
  elseif is_hull_piece[entity.name] then
    local plating_entity = plating_at(entity.surface, entity.position)
    if plating_entity then pair(plating_entity) end
  end
end

-- `died` is true when the entity was killed, false when it was mined or removed
-- by a script.
local function on_removed(event, died)
  if removing then return end
  local entity = event.entity
  if not (entity and entity.valid) then return end
  local surface = entity.surface
  local position = entity.position

  if is_plating[entity.name] then
    -- The plating is going: take its hull piece with it, and let Space
    -- Exploration know a hull piece has gone.
    removing = true
    for _, piece in pairs(hull_pieces_at(surface, position)) do
      piece.destroy{ raise_destroy = true }
    end
    removing = false
  elseif is_hull_piece[entity.name] then
    -- A hull piece is going. If it was the one under a plating, the plating
    -- goes too, so that nothing is left looking sealed when it is not.
    local plating_entity = plating_at(surface, position)
    if plating_entity then
      removing = true
      if died then
        plating_entity.die()
      else
        plating_entity.destroy{ raise_destroy = true }
      end
      removing = false
    end
  end
end

-- A blueprint of plated hull would hold two entities per tile, and the second
-- ghost could not be placed. The hidden pieces are taken out; building the
-- plating puts them back.
-- The blueprint being set up arrives as an item stack, or as a library record when
-- an existing blueprint is reassigned. The two are different kinds of object.
local function blueprint_of(event)
  local stack = event.stack
  if stack and stack.valid_for_read and stack.is_blueprint then return stack end
  local record = event.record
  if record and record.valid and record.type == "blueprint" then return record end
  local player = game.get_player(event.player_index)
  if not player then return nil end
  stack = player.blueprint_to_setup
  if stack and stack.valid_for_read and stack.is_blueprint then return stack end
  stack = player.cursor_stack
  if stack and stack.valid_for_read and stack.is_blueprint then return stack end
  return nil
end

local function strip_hull_pieces(event)
  local blueprint = blueprint_of(event)
  if not blueprint then return end
  local entities = blueprint.get_blueprint_entities()
  if not entities then return end

  local plated = {}
  for _, entity in pairs(entities) do
    if is_plating[entity.name] then
      plated[entity.position.x .. "," .. entity.position.y] = true
    end
  end
  if not next(plated) then return end

  local kept, changed = {}, false
  for _, entity in pairs(entities) do
    if is_hull_piece[entity.name] and plated[entity.position.x .. "," .. entity.position.y] then
      changed = true
    else
      table.insert(kept, entity)
    end
  end
  if changed then blueprint.set_blueprint_entities(kept) end
end

-- Tidying a blueprint must never stop the game. If it fails, the blueprint is
-- left as it was and the reason goes to the log.
local function on_blueprint(event)
  local ok, problem = pcall(strip_hull_pieces, event)
  if not ok then log("se-spaceship-armor: could not tidy blueprint: " .. tostring(problem)) end
end

-- After the mod is added or updated, and after Space Exploration changes, make
-- sure every plating in the save has its hull piece.
local function repair_all()
  for _, surface in pairs(game.surfaces) do
    for _, entity in pairs(surface.find_entities_filtered{ name = plating_names }) do
      pair(entity)
    end
  end
end

local built_filter, removed_filter = {}, {}
for _, name in ipairs(plating_names) do
  table.insert(built_filter, { filter = "name", name = name })
  table.insert(removed_filter, { filter = "name", name = name })
end
for _, name in ipairs(hull_piece_names) do
  table.insert(removed_filter, { filter = "name", name = name })
end

script.on_event(defines.events.on_built_entity, on_built, built_filter)
script.on_event(defines.events.on_robot_built_entity, on_built, built_filter)
script.on_event(defines.events.script_raised_built, on_built, built_filter)
script.on_event(defines.events.script_raised_revive, on_built, built_filter)
script.on_event(defines.events.on_entity_cloned, on_cloned, removed_filter)

script.on_event(defines.events.on_player_mined_entity, function(event) on_removed(event, false) end, removed_filter)
script.on_event(defines.events.on_robot_mined_entity, function(event) on_removed(event, false) end, removed_filter)
script.on_event(defines.events.script_raised_destroy, function(event) on_removed(event, false) end, removed_filter)
script.on_event(defines.events.on_entity_died, function(event) on_removed(event, true) end, removed_filter)

script.on_event(defines.events.on_player_setup_blueprint, on_blueprint)

script.on_init(repair_all)
script.on_configuration_changed(repair_all)
