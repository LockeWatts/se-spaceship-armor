-- All balance numbers live here.
local config = {}

-- Prefix for every prototype this mod adds.
config.prefix = "sear-"

-- The Space Exploration prototypes the plating is built from and on.
config.wall = "se-spaceship-wall"
config.gate = "se-spaceship-gate"

-- The two plating tiers, weakest first.
--   health_multiplier : health as a multiple of the spaceship wall's
--   hull_piece        : the Space Exploration hull piece hidden under each plating.
--                       It decides the plating's weight against ship integrity:
--                         config.gate : the tile gets no wall credit (1 per tile, four times a wall)
--                         config.wall : the tile gets the wall credit (0.25 per tile, same as a wall)
--   tint              : colour laid over the spaceship wall's graphics. A tint can only
--                       darken: the wall is the white end, then grey, then off-black.
--   ingredients       : recipe for one plating; `previous` stands for the tier below
--                       (the spaceship wall for the first tier)
--   science           : science packs for the technology, each at 1 per unit
--   prerequisites     : technologies required first; the previous tier's is added
config.tiers = {
  {
    key = "hull-plating",
    health_multiplier = 10,
    hull_piece = config.gate,
    tint = { r = 0.58, g = 0.58, b = 0.60, a = 1.0 },
    ingredients = { { "previous", 1 }, { "se-heavy-composite", 2 } },
    craft_time = 10,
    science = {
      "automation-science-pack", "logistic-science-pack", "chemical-science-pack",
      "se-astronomic-science-pack-3", "se-material-science-pack-4",
    },
    research_units = 500,
    prerequisites = {
      "se-spaceship", "se-heavy-composite",
      "se-astronomic-science-pack-3", "se-material-science-pack-4",
    },
  },
  {
    key = "reinforced-hull-plating",
    health_multiplier = 100,
    hull_piece = config.gate,
    tint = { r = 0.27, g = 0.27, b = 0.30, a = 1.0 },
    ingredients = { { "previous", 1 }, { "se-heavy-composite", 2 }, { "se-nanomaterial", 4 } },
    craft_time = 20,
    science = {
      "automation-science-pack", "logistic-science-pack", "chemical-science-pack",
      "se-astronomic-science-pack-4", "se-biological-science-pack-4",
      "se-material-science-pack-4", "se-energy-science-pack-4",
    },
    research_units = 1000,
    prerequisites = {
      "se-nanomaterial",
      "se-astronomic-science-pack-4", "se-biological-science-pack-4",
      "se-material-science-pack-4", "se-energy-science-pack-4",
    },
  },
}

return config
