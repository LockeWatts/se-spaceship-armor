# Space Exploration: Spaceship Armor

Armored hull for [Space Exploration](https://mods.factorio.com/mod/space-exploration) spaceships: two tiers of plating that take the place of spaceship walls and stand up to the asteroids that punch through them.

## What it adds

| | Health | Stops, roughly |
|---|---|---|
| Spaceship wall (Space Exploration) | 400 | Small asteroids, and one medium |
| **Spaceship hull plating** | 4,000 | One large asteroid, or twenty medium |
| **Reinforced spaceship hull plating** | 40,000 | Twenty large asteroids |

Space Exploration settles each asteroid strike by comparing the asteroid's strength with the health of what it hit. A large asteroid is worth 2,000, so it goes straight through a 400-health wall and on into the ship. Plating has the health to stop it. The figures above come from those strengths (200 for a medium asteroid, 2,000 for a large one) and leave out the smaller damage of the collision itself.

Plating is built like a wall: on spaceship floor, or over an existing spaceship wall, which is handed back to you. Hull plating upgrades in place to reinforced plating. It counts as hull, so a ship edged with plating is sealed.

## What it costs

**Materials and research**

- Spaceship hull plating: 1 spaceship wall and 2 heavy composite. Needs the Spaceship and Heavy composite technologies, with astronomic science 3 and material science 4.
- Reinforced spaceship hull plating: 1 spaceship hull plating, 2 heavy composite and 4 nanomaterial. Needs Nanomaterial, with astronomic, biological, material and energy science 4.

**Integrity.** Every tile of a ship adds 1 to its structural stress, and each spaceship wall takes 0.75 of that back. Plating earns no such allowance, so a plated tile counts 1 where a walled tile counts 0.25: four times the weight. Both tiers weigh the same.

## Good to know

- The colour is the only difference in look: plating is the spaceship wall's own graphics with a tint. The wall is near white, hull plating is grey and reinforced plating is off-black.
- Under each plating the mod keeps one of Space Exploration's own hull pieces, hidden, because Space Exploration only recognises its own pieces as hull. You never handle it: it appears when plating is built and goes when plating is removed, and it is left out of blueprints.
- Medium and large asteroids that do get through a hull destroy the floor they pass over, whatever stands on it. Plating protects by not letting them through.
- Health, weight, tints, recipes and research are set in `config.lua`.

## Requirements

- Factorio 2.1
- Space Exploration 0.7.64 or later

Works with SE Smooth Spaceship Walls: the plating takes on whatever look the spaceship wall has.

## Credits

Space Exploration is by Earendel. This mod depends on it and contains none of its code or artwork.

Released under the MIT licence; see `LICENSE`.
