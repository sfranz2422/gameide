# Duskbell: Gemini prompts

Duskbell is a dark storybook adventure with dice. A lone hero comes to a fen village
where a dead bell rings at night. The pictures are paintings for the story's pages, a
title, the four heroes, round tokens for the fight grid, and ground textures. The game
plays now with pictures the build draws itself. Each Gemini picture replaces one once
it's cut into `art/`.

The world is Duskbell's own: a drowned fen, a chapel, a crypt, an old bell. Don't name
any published adventure, game or setting in a prompt.

Paste this style line at the start of every prompt (shown as *[the style]* below):

> Dark storybook fantasy painting: rich oil-paint brushwork, deep shadows, cold mist,
> muted colours (slate blue, fen green, ash grey, bone white) with warm lantern-gold
> and candle light as the only bright colour, eerie and quiet rather than gory, detailed
> and grown-up, not cartoony, no text, no letters, no numbers.

For pictures cut out of a sheet, ask for a **flat magenta (#FF00FF) background** with
clear space between the drawings. The cutting script keys the magenta out. Download each
picture as it comes. The order below is the order the script will expect (raw/01.jpeg,
02 …). Use a new Gemini chat, not one that made another game's pictures, or the style
carries over.

## Scenes (pictures 1–7, two scenes each)

Each scene is a tall picture, 3 wide by 4 high. Ask for two side by side in one
picture, each 3 by 4, with a thin black gap between them. No people in front unless
the prompt says so: the reader is the hero.

**1. The road and the inn.**
> [the style] Two tall paintings side by side, each 3 by 4, a thin black gap between.
> Left: a raised causeway road across a misty fen at dusk, dead reeds, black water
> either side, a crooked signpost, a far village of a few lit windows and a dark bell
> tower. Right: inside a low village inn at night, a big hearth, smoke-dark beams,
> empty tables, a lantern on the bar, shutters closed tight, a cellar trapdoor in the
> floor.

**2. The square and the cottage.**
> [the style] Two tall paintings side by side, each 3 by 4, a thin black gap between.
> Left: a small village square at night, a dry stone well, shuttered houses leaning
> together, one lantern on a post, mist along the cobbles, the bell tower beyond the
> roofs. Right: inside an old widow's cottage, a single candle on a table, dried
> herbs hanging, a narrow bed, a chest with an iron lock, a small window to the
> dark.

**3. The cellar and the Dawn House.**
> [the style] Two tall paintings side by side, each 3 by 4, a thin black gap between.
> Left: an inn's stone cellar lit by one lantern, barrels and broken crates, a gnawed
> hole in the old wall with darkness beyond, a few rat eyes shining. Right: a small
> healers' house at first light, a kind room of white linen and clay jars, a bowl of
> water, warm dawn through a round window: the one safe, warm place in the game.

**4. The churchyard and the chapel.**
> [the style] Two tall paintings side by side, each 3 by 4, a thin black gap between.
> Left: a sunken churchyard in thick mist, leaning gravestones, an iron gate hanging
> open, freshly turned earth over two graves. Right: inside a cold empty chapel,
> broken pews, moonlight through a tall cracked window, a thick bell rope hanging down
> through a hole in the ceiling, a heavy iron door low in the floor at the back.

**5. The tower and the crypt door.**
> [the style] Two tall paintings side by side, each 3 by 4, a thin black gap between.
> Left: the top of a bell tower at night, a huge old bronze bell, green with age,
> cracked, a strange mark scratched into its lip, the fen far below in moonlight.
> Right: a heavy iron crypt door at the bottom of worn steps, old carvings of bells
> around its frame, a big keyhole, cold light seeping from the cracks.

**6. The crypt stair and the niche.**
> [the style] Two tall paintings side by side, each 3 by 4, a thin black gap between.
> Left: a narrow stone stair spiralling down into a crypt, wall niches with old bones,
> a pillar, one candle burning by itself. Right: a quiet alcove in a crypt, a stone
> shelf to sit on, a small shrine with a burnt-down candle and a clay flask, a faint
> warm glow: somewhere to rest a moment.

**7. The ossuary and the bell crypt.**
> [the style] Two tall paintings side by side, each 3 by 4, a thin black gap between.
> Left: an ossuary, walls made of skulls and long bones in patterns, a low arch, a
> shadow on the far wall in the shape of a person with nobody to cast it. Right: a
> great round crypt under the bell tower, the end of the bell rope hanging into it,
> and a tall gaunt gravedigger in a ragged cassock holding the rope, face hidden in a
> hood, a lantern at his feet.

## The title (picture 8)

**8. The title.**
> [the style] A wide painting, 16 by 9: a fen village at night seen from the causeway,
> the bell tower black against a huge pale moon, the bell in it faintly glowing, mist
> over black water, a lone traveller with a lantern small on the road in front. Leave
> the top third quiet sky (the title goes there).

## Heroes and tokens (pictures 9–11)

**9. The four heroes.** MAGENTA.
> [the style] Four portraits in a row, each a tall upright rectangle (7 by 9), head and
> shoulders, painted edge to edge inside its rectangle on a dark misty backdrop, clear
> magenta between them. A fighter in dented plate with a longsword over one shoulder; a
> rogue in a dark hooded leather coat with a short bow; a wizard, young, in a worn
> blue-grey robe with a staff and a small flame floating over one hand; a cleric in
> mail and a white surcoat with a bell symbol, holding a mace and a lantern. A mix of
> ages and of men and women. Flat magenta background.

**10. The monsters.** MAGENTA.
> [the style] Six creatures in two rows of three, each drawn whole and facing the
> viewer, about the same size, clear magenta between them: a giant rat, filthy and
> red-eyed; a shambling drowned zombie in rotten fen clothes; a skeleton with a rusty
> sword; a skeleton archer with a short bow; a shadow, a person-shaped darkness with
> pale eyes; the Hollow Sexton, a tall gaunt gravedigger in a ragged cassock with a
> length of bell rope. Flat magenta background.

**11. The heroes as tokens.** MAGENTA.
> [the style] The same four heroes as picture 9 (fighter, rogue, wizard, cleric), each
> seen from just above, standing, whole body, small and clear, in a row with clear
> magenta between them. Flat magenta background.

## Ground (picture 12)

**12. Floors and walls.** No magenta.
> [the style] A grid of seven square tiles, seen from straight above, each seamless so
> it can repeat: Row 1: packed earth of a cellar floor; wet fen grass; old crypt
> flagstones. Row 2: old red brick wall; leaning gravestones and mud; carved crypt
> stone wall; a wall of stacked skulls and bones. Even light, no shadows from one side,
> thin black lines between the tiles.

## Chapter two (pictures 13–18)

Same style line, same chat if you can (so they match the first twelve).

**13. The forge and the mill.**
> [the style] Two tall paintings side by side, each 3 by 4, a thin black gap between.
> Left: inside a village blacksmith's forge at night, the fire glowing orange, an anvil,
> hammers and tongs on the wall, a suit of armour on a stand, sparks. Right: an old
> watermill beside a slow brown river at dusk, its wheel standing still, a flat marsh
> beyond it stretching to the sky, one lit window.

**14. The marsh and the island.**
> [the style] Two tall paintings side by side, each 3 by 4, a thin black gap between.
> Left: deep in a reed marsh at night, reeds taller than a person, black water and mud
> paths, small pale-blue lights floating low over the water in the distance. Right: a
> low grassy island in the marsh ringed by old standing stones, a child asleep in the
> middle on the grass, and one bright pale-blue light hovering above him, gentle and
> eerie, not frightening.

**15. The folds and the wood.**
> [the style] Two tall paintings side by side, each 3 by 4, a thin black gap between.
> Left: stone sheep pens on a hillside at dusk, a broken wooden gate, a few sheep, a
> sheepdog with a bandaged leg lying by the wall, a dark forest edge above. Right:
> inside a dark old forest at dusk, twisted trees, ferns, a narrow deer path, a few
> yellow wolf eyes glinting in the ferns.

**16. The kilns and the den.**
> [the style] Two tall paintings side by side, each 3 by 4, a thin black gap between.
> Left: a forest clearing of old round brick charcoal kilns, long cold, the whole
> clearing roofed over with thick grey spider web, eight eyes catching the light in the
> dark mouth of the biggest kiln. Right: a hollow under the roots of a huge fallen oak, a
> pack of thin grey wolves, and in front of them a great old grey wolf, big as a pony,
> standing guard.

**17. The creatures of chapter two.** MAGENTA.
> [the style] Five painted cards, each a tall upright rectangle (5 by 7) on its own dark
> misty backdrop, one creature on each, drawn whole and facing the viewer, three in the
> top row and two in the bottom row, clear magenta between them: a giant marsh frog the
> size of a calf, golden-eyed; a will-o'-wisp, a floating ball of pale blue light with a
> faint face in it; a lean grey wolf; a huge dire wolf, grey at the muzzle; a giant
> spider, black and hairy, eight shining eyes. Flat magenta background.

**18. Ground for chapter two.** No magenta.
> [the style] Five square tiles seen from straight above, each seamless so it can repeat,
> thin black lines between them, on a dark background. Row 1, two tiles: marsh mud with
> puddles; forest floor of dead leaves and moss. Row 2, three tiles: deep dark marsh water;
> old grey standing stones in grass; dense dark tree trunks and roots. Even light.

## Chapter three (pictures 19–23)

Same style line, same chat if you can.

**19. The vale road and the empty village.**
> [the style] Two tall paintings side by side, each 3 by 4, a thin black gap between.
> Left: a lonely road climbing a heather valley beside a river at dusk, wild hedges, and
> far ahead where the valley narrows, three tall foundry chimneys with smoke rising.
> Right: an empty stone village at dusk, doors standing open, grass on the doorsteps, a
> bigger house with a small bell over its door, and faint grey misty shapes drifting
> between the houses, eerie but not frightening.

**20. The foundry and its casting hall.**
> [the style] Two tall paintings side by side, each 3 by 4, a thin black gap between.
> Left: an old bell foundry at dusk, a stone wall and a yard full of great clay bell
> moulds, two empty suits of armour standing guard at the gate, a long hall with three
> chimneys behind. Right: inside the casting hall, hot and dim, rows of bronze bells of
> every size hanging from the beams, a workbench heaped with drawings, and a ramp at the
> far end going down into an orange glow.

**21. The bell pit and the dawn.**
> [the style] Two tall paintings side by side, each 3 by 4, a thin black gap between.
> Left: a round stone pit lit by a channel of glowing molten bronze, a huge bronze bell
> hanging above it from great timbers, a clay mould at the edge, a hammer resting on it.
> Right: sunrise over a quiet valley seen from a hillside, mist lifting off a river, a
> small village far below, peaceful and hopeful, the first warm light of the game.

**22. The creatures of chapter three.** MAGENTA.
> [the style] Four painted cards, each a tall upright rectangle (5 by 7) on its own dark
> misty backdrop, one figure on each, drawn whole and facing the viewer, in a row of four
> with clear magenta between them: a specter, a pale grey misty figure, faceless and
> drifting, not frightening; an empty suit of old plate armour walking by itself, holding
> a hammer; a wight, a tall gaunt grey knight in old chain mail with a longsword, its face
> hidden in shadow under a hood; an old grey-bearded bellfounder in a leather apron, a
> big hammer in his hand and a small bell at his belt, tired and sad. Flat magenta background.

**23. Ground for chapter three.** No magenta.
> [the style] Four square tiles seen from straight above, each seamless so it can repeat,
> thin black lines between them, on a dark background, in a row of four: grey ash and
> cobbles with weeds; a foundry floor of soot-stained bricks with spilled bronze; broken
> stone walls of ruined cottages; tall clay bell moulds and stacked bronze ingots. Even light.

## Where each one goes

| Picture | Becomes |
|---|---|
| 1–7 | `scene_road`, `scene_inn`, `scene_square`, `scene_cottage`, `scene_cellar`, `scene_dawnhouse`, `scene_yard`, `scene_chapel`, `scene_tower`, `scene_crypt_door`, `scene_crypt_stair`, `scene_crypt_niche`, `scene_ossuary`, `scene_sexton` |
| 8 | `title_art` |
| 9 | `portrait_fighter`, `_rogue`, `_wizard`, `_cleric` |
| 10 | `token_giant_rat`, `token_zombie`, `token_skeleton`, `token_skeleton_archer`, `token_shadow`, `token_hollow_sexton` (cut round by the build) |
| 11 | `token_fighter`, `_rogue`, `_wizard`, `_cleric` |
| 12 | `floor_cellar`, `floor_grass`, `floor_flagstone`, `wall_brick`, `wall_grave`, `wall_crypt`, `wall_bones` |
| 13–16 | `scene_forge`, `scene_mill`, `scene_marsh`, `scene_island`, `scene_folds`, `scene_wood`, `scene_kilns`, `scene_den` |
| 17 | `token_giant_frog`, `token_will_o_wisp`, `token_wolf`, `token_dire_wolf`, `token_giant_spider` |
| 18 | `floor_mud`, `floor_forest`, `wall_water`, `wall_stones`, `wall_trees` |
| 19–21 | `scene_vale_road`, `scene_vale_village`, `scene_foundry`, `scene_foundry_hall`, `scene_bell_pit`, `scene_dawn` |
| 22 | `token_specter`, `token_animated_armor`, `token_wight`, `token_bellfounder` |
| 23 | `floor_ash`, `floor_foundry`, `wall_ruins`, `wall_moulds` |
