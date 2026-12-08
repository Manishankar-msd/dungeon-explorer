"""The dungeon levels as ASCII maps. '@' marks where the player starts.

Symbols: # wall  . floor  x stairs  $ coin  p potion  k key  D closed door  d open door
         T trap  t teleporter (pairs)  F fountain  S statue
         H hidden wall  ^ hidden trigger  / switch  G gate
         b blue key  B blue door  r red key  R red door  > fireball flying right  v fireball flying down
"""

LEVEL_1 = """
##########
#@.$.###x#
#.##.###R#
#^F#T###.#
#H##.>...#
#$##.#G#.#
#$b#.#r#.#
####/###.#
#pB..t##t#
##########
"""
