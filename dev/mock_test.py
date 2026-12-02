"""Runs the mod's data stage and runtime script against a small stand-in for Factorio.

This catches Lua errors and logic mistakes. It cannot tell what the real game does
with two entities on one tile; see the README for what has to be checked in game.

Usage: python3 dev/mock_test.py     (needs `pip install lupa`)
"""
import os
import sys

import lupa

MOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
failures = []


def check(label, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + label + (f"  ({detail})" if detail and not ok else ""))
    if not ok:
        failures.append(label)


def runtime():
    L = lupa.LuaRuntime(unpack_returned_tuples=True)
    L.globals().MOD_DIR = MOD
    L.execute(r'''
      package.path = MOD_DIR .. "/?.lua;" .. package.path
      function table.deepcopy(o)
        if type(o) ~= "table" then return o end
        local c = {} for k, v in pairs(o) do c[k] = table.deepcopy(v) end return c
      end
      function ser(v)
        if type(v) ~= "table" then return tostring(v) end
        local keys = {} for k in pairs(v) do keys[#keys + 1] = k end
        table.sort(keys, function(a, b) return tostring(a) < tostring(b) end)
        local parts = {}
        for _, k in ipairs(keys) do parts[#parts + 1] = (type(k) == "number" and "" or (tostring(k) .. "=")) .. ser(v[k]) end
        return "{" .. table.concat(parts, ", ") .. "}"
      end
    ''')
    return L


# ----------------------------------------------------------------------------------------
# Data stage
# ----------------------------------------------------------------------------------------
L = runtime()
L.execute(r'''
  -- Factorio 2.1 has no "tool" prototypes: science packs are items. Leaving the
  -- table out makes any code that assumes it fail here as it would in the game.
  data = { raw = { wall = {}, item = {}, recipe = {}, technology = {} } }
  function data:extend(list)
    for _, p in ipairs(list) do
      assert(p.type and p.name, "prototype needs type and name")
      assert(not data.raw[p.type][p.name], "duplicate " .. p.name)
      data.raw[p.type][p.name] = p
    end
  end
  data.raw.wall["se-spaceship-wall"] = { type = "wall", name = "se-spaceship-wall", max_health = 400,
    minable = { mining_time = 0.2, result = "se-spaceship-wall" },
    resistances = { { type = "impact", percent = 50 } },
    fast_replaceable_group = "spaceship-wall", icon = "wall.png", icon_size = 64,
    collision_mask = { layers = { object = true, player = true } },
    se_placement_restriction_text = { "tile-name.se-spaceship-floor" },
    localised_name = { "entity-name.se-spaceship-wall" },
    pictures = { single = { layers = { { filename = "wall-single.png" }, { filename = "wall-single-shadow.png", draw_as_shadow = true } } },
      straight_vertical = { { layers = { { filename = "wall-v-1.png" } } }, { layers = { { filename = "wall-v-2.png" } } } } } }
  data.raw.item["se-spaceship-wall"] = { type = "item", name = "se-spaceship-wall", icon = "wall.png", icon_size = 64,
    place_result = "se-spaceship-wall", stack_size = 50, subgroup = "spaceship-structure", order = "a-c[spaceship-wall]" }
  for _, name in ipairs({ "se-spaceship", "se-heavy-composite", "se-nanomaterial", "se-astronomic-science-pack-3",
      "se-astronomic-science-pack-4", "se-biological-science-pack-4", "se-material-science-pack-4", "se-energy-science-pack-4" }) do
    data.raw.technology[name] = { type = "technology", name = name }
  end
  for _, name in ipairs({ "automation-science-pack", "logistic-science-pack", "chemical-science-pack",
      "se-astronomic-science-pack-3", "se-astronomic-science-pack-4", "se-biological-science-pack-4",
      "se-material-science-pack-4", "se-energy-science-pack-4" }) do
    data.raw.item[name] = { type = "item", name = name }
  end
  dofile(MOD_DIR .. "/data.lua")
''')
raw = L.globals().data.raw
ser = L.globals().ser
t1, t2 = raw.wall["sear-hull-plating"], raw.wall["sear-reinforced-hull-plating"]
check("both plating entities are walls", t1 is not None and t2 is not None and t1.type == "wall")
check("health is 10 and 100 times the wall's", t1.max_health == 4000 and t2.max_health == 40000, f"{t1.max_health} {t2.max_health}")
check("mining returns the plating itself", t1.minable.result == "sear-hull-plating" and t2.minable.result == "sear-reinforced-hull-plating")
check("same fast-replace group as the wall", t1.fast_replaceable_group == "spaceship-wall" and t2.fast_replaceable_group == "spaceship-wall")
check("tier 1 upgrades to tier 2, tier 2 to nothing", t1.next_upgrade == "sear-reinforced-hull-plating" and t2.next_upgrade is None)
check("plating is selected ahead of the hidden piece", t1.selection_priority == 51)
check("wall's own name is not carried over", t1.localised_name is None)
check("sprites are tinted", t1.pictures.single.layers[1].tint is not None and t1.pictures.straight_vertical[2].layers[1].tint is not None)
check("shadows are not tinted", t1.pictures.single.layers[2].tint is None)
check("tiers have different tints", ser(t1.pictures.single.layers[1].tint) != ser(t2.pictures.single.layers[1].tint))
check("the wall itself is untouched", raw.wall["se-spaceship-wall"].pictures.single.layers[1].tint is None
      and raw.wall["se-spaceship-wall"].max_health == 400)
i1 = raw.item["sear-hull-plating"]
check("items place the plating and sit after the wall", i1.place_result == "sear-hull-plating"
      and i1.order == "a-c[spaceship-wall]-a" and raw.item["sear-reinforced-hull-plating"].order == "a-c[spaceship-wall]-b")
r1, r2 = raw.recipe["sear-hull-plating"], raw.recipe["sear-reinforced-hull-plating"]
check("tier 1 recipe: a wall and 2 heavy composite",
      ser(r1.ingredients) == "{{amount=1, name=se-spaceship-wall, type=item}, {amount=2, name=se-heavy-composite, type=item}}", ser(r1.ingredients))
check("tier 2 recipe: a hull plating, 2 heavy composite, 4 nanomaterial",
      ser(r2.ingredients) == "{{amount=1, name=sear-hull-plating, type=item}, {amount=2, name=se-heavy-composite, type=item}, "
      "{amount=4, name=se-nanomaterial, type=item}}", ser(r2.ingredients))
check("recipes start locked", r1.enabled is False and r2.enabled is False)
k1, k2 = raw.technology["sear-hull-plating"], raw.technology["sear-reinforced-hull-plating"]
check("tier 1 technology needs spaceship, heavy composite, astro 3, material 4",
      ser(k1.prerequisites) == "{se-spaceship, se-heavy-composite, se-astronomic-science-pack-3, se-material-science-pack-4}", ser(k1.prerequisites))
check("tier 2 technology needs tier 1 and nanomaterial", "sear-hull-plating" in ser(k2.prerequisites) and "se-nanomaterial" in ser(k2.prerequisites))
check("tier 1 science: 5 packs, tier 2: 7 packs", len(list(k1.unit.ingredients.values())) == 5 and len(list(k2.unit.ingredients.values())) == 7)
check("technologies unlock their recipes", k1.effects[1].recipe == "sear-hull-plating" and k2.effects[1].recipe == "sear-reinforced-hull-plating")
check("opted out of Space Exploration's procedural technology changes", "sear-" in ser(L.globals().se_procedural_tech_exclusions))

L.execute(r'''
  -- Another mod replaces the wall's graphics and health after data.lua.
  data.raw.wall["se-spaceship-wall"].pictures = { single = { layers = { { filename = "smooth-wall.png" } } } }
  data.raw.wall["se-spaceship-wall"].max_health = 500
  dofile(MOD_DIR .. "/data-final-fixes.lua")
''')
check("final fixes pick up the wall's new graphics, tinted",
      t1.pictures.single.layers[1].filename == "smooth-wall.png" and t1.pictures.single.layers[1].tint is not None)
check("final fixes pick up the wall's new health", t1.max_health == 5000 and t2.max_health == 50000)

# ----------------------------------------------------------------------------------------
# Runtime
# ----------------------------------------------------------------------------------------
L = runtime()
L.execute(r'''
  defines = { events = setmetatable({}, { __index = function(_, k) return k end }) }
  handlers, raised = {}, {}
  script = {
    on_event = function(id, fn) handlers[id] = fn end,
    on_init = function(fn) handlers.on_init = fn end,
    on_configuration_changed = function(fn) handlers.on_configuration_changed = fn end,
  }
  function raise(id, event)
    raised[#raised + 1] = id .. ":" .. ((event.entity or event.destination or {}).name or "")
    if handlers[id] then handlers[id](event) end
  end

  local function matches(filter, value)
    if type(filter) == "table" then for _, f in pairs(filter) do if f == value then return true end end return false end
    return filter == nil or filter == value
  end
  local unit = 0
  function new_surface(name)
    local surface = { name = name, entities = {} }
    function surface.find_entities_filtered(filter)
      local found = {}
      for _, e in ipairs(surface.entities) do
        if e.valid and matches(filter.name, e.name)
          and (not filter.position or (e.position.x == filter.position.x and e.position.y == filter.position.y)) then
          found[#found + 1] = e
        end
      end
      return found
    end
    function surface.add(name, x, y)
      unit = unit + 1
      local e = { name = name, position = { x = x, y = y }, surface = surface, force = "player", valid = true, unit_number = unit,
        destructible = true, minable_flag = true, operable = true, rotatable = true, disabled_by_script = false }
      function e.destroy(options)
        if not e.valid then return end
        if options and options.raise_destroy then raise("script_raised_destroy", { entity = e }) end
        e.valid = false
      end
      function e.die()
        if not e.valid then return end
        raise("on_entity_died", { entity = e })
        e.valid = false
        e.died = true
      end
      surface.entities[#surface.entities + 1] = e
      return e
    end
    function surface.create_entity(options)
      local e = surface.add(options.name, options.position.x, options.position.y)
      if options.raise_built then raise("script_raised_built", { entity = e }) end
      return e
    end
    function surface.count(name, x, y)
      return #surface.find_entities_filtered{ name = name, position = x and { x = x, y = y } or nil }
    end
    return surface
  end
  game = { surfaces = {}, get_player = function() return player end }
  dofile(MOD_DIR .. "/control.lua")
''')
G = L.globals()
PLATE, PLATE2, GATE, WALL = "sear-hull-plating", "sear-reinforced-hull-plating", "se-spaceship-gate", "se-spaceship-wall"
raise_ = G["raise"]


def event(**kw):
    return L.table_from(kw)


ship = G.new_surface("ship")
G.game.surfaces["ship"] = ship

# Building
p = ship.add(PLATE, 5, 5)
raise_("on_built_entity", event(entity=p))
gates = list(ship.find_entities_filtered(event(name=GATE, position=p.position)).values())
check("building plating puts one hidden gate under it", len(gates) == 1)
g = gates[0]
check("the hidden gate cannot be damaged, mined, opened, rotated or activated",
      g.destructible is False and g.minable_flag is False and g.operable is False and g.rotatable is False
      and g.disabled_by_script is True)
check("Space Exploration is told the gate was built", "script_raised_built:" + GATE in list(G.raised.values()))
check("the plating itself stays damageable and minable", p.destructible is True and p.minable_flag is True)

# Mining
G.raised = L.table()
raise_("on_player_mined_entity", event(entity=p))
p.valid = False
check("mining plating removes its gate", g.valid is False)
check("Space Exploration is told the gate has gone", "script_raised_destroy:" + GATE in list(G.raised.values()))

# Plating killed by an asteroid
p = ship.add(PLATE, 6, 5)
raise_("on_robot_built_entity", event(entity=p))
g = ship.find_entities_filtered(event(name=GATE, position=p.position))[1]
p.die()
check("plating dying removes its gate", g.valid is False and p.died is True)

# Hull piece killed by Space Exploration (a floor-destroying asteroid kills everything on the tile)
p = ship.add(PLATE2, 7, 5)
raise_("on_built_entity", event(entity=p))
g = ship.find_entities_filtered(event(name=GATE, position=p.position))[1]
g.die()
check("the gate dying takes the plating with it", p.valid is False and p.died is True)

# Hull piece removed by a script (Space Exploration clearing the old surface after a ship move)
p = ship.add(PLATE, 8, 5)
raise_("on_built_entity", event(entity=p))
g = ship.find_entities_filtered(event(name=GATE, position=p.position))[1]
g.destroy(event(raise_destroy=True))
check("the gate being removed by a script removes the plating without a corpse", p.valid is False and p.died is None)

# An ordinary gate elsewhere
other = ship.add(GATE, 20, 20)
p = ship.add(PLATE, 9, 5)
raise_("on_built_entity", event(entity=p))
other.die()
check("an ordinary gate dying leaves plating alone", p.valid is True)
check("an ordinary gate is not hidden", other.destructible is True)

# Upgrade in place: the new tier reuses the gate left by the old one
g = ship.find_entities_filtered(event(name=GATE, position=p.position))[1]
p.valid = False
p2 = ship.add(PLATE2, 9, 5)
raise_("on_built_entity", event(entity=p2))
check("upgrading in place keeps a single gate", ship.count(GATE, 9, 5) == 1 and g.valid is True)

# Ship move: both halves are cloned, in either order
dest = G.new_surface("destination")
cp = dest.add(PLATE, 1, 1)
raise_("on_entity_cloned", event(source=p2, destination=cp))
cg = dest.add(GATE, 1, 1)
raise_("on_entity_cloned", event(source=g, destination=cg))
left = list(dest.find_entities_filtered(event(name=GATE, position=cp.position)).values())
check("cloned plating first, gate second: one hidden gate", len(left) == 1 and left[0].destructible is False)
cg = dest.add(GATE, 2, 1)
raise_("on_entity_cloned", event(source=g, destination=cg))
check("a cloned gate with no plating yet is left alone", cg.valid is True and cg.destructible is True)
cp = dest.add(PLATE, 2, 1)
raise_("on_entity_cloned", event(source=p2, destination=cp))
check("cloned gate first, plating second: the same gate, now hidden",
      dest.count(GATE, 2, 1) == 1 and cg.valid is True and cg.destructible is False)

# A wrong hull piece under plating is replaced
odd = ship.add(PLATE, 12, 5)
ship.add(GATE, 12, 5)
ship.add(GATE, 12, 5)
raise_("script_raised_built", event(entity=odd))
check("extra hull pieces under one plating are reduced to one", ship.count(GATE, 12, 5) == 1)

# Blueprints
L.execute(r'''
  function log() end
  blueprint = { valid_for_read = true, is_blueprint = true, entities = {
    { entity_number = 1, name = "sear-hull-plating", position = { x = 0.5, y = 0.5 } },
    { entity_number = 2, name = "se-spaceship-gate", position = { x = 0.5, y = 0.5 } },
    { entity_number = 3, name = "se-spaceship-gate", position = { x = 3.5, y = 0.5 } },
    { entity_number = 4, name = "se-spaceship-wall", position = { x = 1.5, y = 0.5 } },
  } }
  function blueprint.get_blueprint_entities() return blueprint.entities end
  function blueprint.set_blueprint_entities(list) blueprint.entities = list end
  player = { cursor_stack = blueprint }
''')
raise_("on_player_setup_blueprint", event(player_index=1))
names = [(e.entity_number, e.name) for e in G.blueprint.entities.values()]
check("blueprints drop the hidden gate and keep real gates and walls",
      names == [(1, PLATE), (3, GATE), (4, WALL)], str(names))

# The same blueprint arriving as a library record, which has no valid_for_read
L.execute(r'''
  record_entities = {
    { entity_number = 1, name = "sear-reinforced-hull-plating", position = { x = 0.5, y = 0.5 } },
    { entity_number = 2, name = "se-spaceship-gate", position = { x = 0.5, y = 0.5 } },
  }
  record = setmetatable({}, { __index = function(_, key)
    if key == "valid" then return true end
    if key == "type" then return "blueprint" end
    if key == "get_blueprint_entities" then return function() return record_entities end end
    if key == "set_blueprint_entities" then return function(list) record_entities = list end end
    error("LuaRecord doesn't contain key " .. key)
  end })
  player = { cursor_stack = { valid_for_read = false } }
''')
raise_("on_player_setup_blueprint", event(player_index=1, record=G.record))
check("a library record is tidied too", [e.name for e in G.record_entities.values()] == [PLATE2])
L.execute('record_entities = nil')
raise_("on_player_setup_blueprint", event(player_index=1, record=G.record))
check("a blueprint with nothing in it is left alone", True)
L.execute('player = nil; game.get_player = function() error("no such player") end')
raise_("on_player_setup_blueprint", event(player_index=1))
check("a failure while tidying a blueprint does not stop the game", True)

# Adding the mod to a save, or a mod change: plating without its hull piece gets one
bare = ship.add(PLATE, 30, 30)
G.handlers.on_configuration_changed()
check("plating missing its hull piece is repaired on a mod change", ship.count(GATE, 30, 30) == 1)

print()
print(f"{len(failures)} failure(s)" if failures else "all checks passed")
sys.exit(1 if failures else 0)
