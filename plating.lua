-- Builds the plating prototypes from Space Exploration's spaceship wall. Used by
-- data.lua to create them and by data-final-fixes.lua to bring their look and
-- health back in line with the wall after every other mod has had its say.
local config = require("config")
local shared = require("shared")

local plating = {}

-- Lays a colour over every sprite in a graphics table, leaving shadows alone.
function plating.tint_graphics(node, tint)
  if type(node) ~= "table" then return end
  if (node.filename or node.filenames or node.stripes) and not node.draw_as_shadow then
    node.tint = table.deepcopy(tint)
  end
  for key, child in pairs(node) do
    if key ~= "tint" then plating.tint_graphics(child, tint) end
  end
end

local function icons_of(prototype, tint)
  if prototype.icons then
    local icons = table.deepcopy(prototype.icons)
    for _, layer in ipairs(icons) do layer.tint = table.deepcopy(tint) end
    return icons
  end
  return { { icon = prototype.icon, icon_size = prototype.icon_size or 64, tint = table.deepcopy(tint) } }
end
plating.icons_of = icons_of

-- Copies everything that should follow the wall onto a plating entity.
function plating.sync_with_wall(entity, wall, tier)
  entity.max_health = wall.max_health * tier.health_multiplier
  entity.resistances = table.deepcopy(wall.resistances)
  entity.pictures = table.deepcopy(wall.pictures)
  plating.tint_graphics(entity.pictures, tier.tint)
  entity.icons = icons_of(wall, tier.tint)
  entity.icon = nil
  entity.icon_size = nil
end

function plating.entity(wall, tier, next_tier)
  local entity = table.deepcopy(wall)
  entity.name = shared.name(tier)
  entity.localised_name = nil
  entity.localised_description = nil
  entity.minable = table.deepcopy(wall.minable) or { mining_time = 0.2 }
  entity.minable.result = entity.name
  entity.minable.results = nil
  -- Same group and box as the spaceship wall, so a wall can be fast-replaced by
  -- plating and plating by the tier above.
  entity.fast_replaceable_group = wall.fast_replaceable_group
  entity.next_upgrade = next_tier and shared.name(next_tier) or nil
  -- The hull piece hidden on the same tile must never be the one under the cursor.
  entity.selection_priority = (wall.selection_priority or 50) + 1
  plating.sync_with_wall(entity, wall, tier)
  return entity
end

return plating
