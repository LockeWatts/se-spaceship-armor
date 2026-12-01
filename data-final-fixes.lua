-- The plating was copied from the spaceship wall in data.lua. Other mods may have
-- changed the wall since, for example SE Smooth Spaceship Walls replacing its
-- graphics, so the plating's look, health and resistances are taken from the wall
-- again here, once everything else has run.
local config = require("config")
local shared = require("shared")
local plating = require("plating")

local wall = data.raw.wall[config.wall]
for _, tier in ipairs(config.tiers) do
  local entity = data.raw.wall[shared.name(tier)]
  if wall and entity then plating.sync_with_wall(entity, wall, tier) end
end
