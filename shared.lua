-- Names used by both the data stage and the runtime script.
local config = require("config")

local shared = {}

shared.plating_names = {}   -- every plating entity, weakest tier first
shared.hull_piece_of = {}   -- plating entity name -> hidden hull piece name
shared.hull_piece_names = {} -- every hull piece some plating hides, without repeats

local seen = {}
for _, tier in ipairs(config.tiers) do
  local name = config.prefix .. tier.key
  table.insert(shared.plating_names, name)
  shared.hull_piece_of[name] = tier.hull_piece
  if not seen[tier.hull_piece] then
    seen[tier.hull_piece] = true
    table.insert(shared.hull_piece_names, tier.hull_piece)
  end
end

function shared.name(tier)
  return config.prefix .. tier.key
end

return shared
