local config = require("config")
local shared = require("shared")
local plating = require("plating")

local wall = data.raw.wall[config.wall]
local wall_item = data.raw.item[config.wall]
assert(wall and wall_item, "Space Exploration's spaceship wall was not found")

-- Space Exploration rewrites the science packs and levels of other mods' leveled
-- technologies. This is its documented opt-out.
se_procedural_tech_exclusions = se_procedural_tech_exclusions or {}
table.insert(se_procedural_tech_exclusions, config.prefix)

local prototypes = {}
local previous_item = config.wall
local previous_tech = nil

for index, tier in ipairs(config.tiers) do
  local name = shared.name(tier)

  table.insert(prototypes, plating.entity(wall, tier, config.tiers[index + 1]))

  local item = table.deepcopy(wall_item)
  item.name = name
  item.place_result = name
  item.localised_name = nil
  item.localised_description = nil
  item.icons = plating.icons_of(wall_item, tier.tint)
  item.icon = nil
  item.icon_size = nil
  item.order = (wall_item.order or "a") .. "-" .. string.char(96 + index)
  table.insert(prototypes, item)

  local ingredients = {}
  for _, ingredient in ipairs(tier.ingredients) do
    local ingredient_name = ingredient[1] == "previous" and previous_item or ingredient[1]
    table.insert(ingredients, { type = "item", name = ingredient_name, amount = ingredient[2] })
  end
  table.insert(prototypes, {
    type = "recipe",
    name = name,
    energy_required = tier.craft_time,
    categories = { "crafting" },
    ingredients = ingredients,
    results = { { type = "item", name = name, amount = 1 } },
    enabled = false,
    always_show_made_in = false,
  })

  local prerequisites = {}
  if previous_tech then table.insert(prerequisites, previous_tech) end
  for _, tech in ipairs(tier.prerequisites) do
    if data.raw.technology[tech] then table.insert(prerequisites, tech) end
  end
  -- Science packs are plain items in Factorio 2.1; older versions kept them under "tool".
  local science = {}
  for _, pack in ipairs(tier.science) do
    if data.raw.item[pack] or (data.raw.tool and data.raw.tool[pack]) then
      table.insert(science, { pack, 1 })
    end
  end
  table.insert(prototypes, {
    type = "technology",
    name = name,
    icons = plating.icons_of(wall_item, tier.tint),
    effects = { { type = "unlock-recipe", recipe = name } },
    prerequisites = prerequisites,
    unit = { count = tier.research_units, time = 60, ingredients = science },
    order = "e-g",
  })

  previous_item = name
  previous_tech = name
end

data:extend(prototypes)
