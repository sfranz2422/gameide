# Rattletrap: Gemini prompts

Rattletrap is a game about building a car out of junk. Bandit the raccoon drives it, and
has to reach the finish line before it falls apart. The game plays now with pictures its
build draws itself. Each Gemini picture replaces some of them once it's cut into `art/`.

Bandit, the crew and the junkyard are this game's own. Don't name any other game or its
characters in a prompt.

Paste this style line at the start of every prompt (shown as *[the style]* below):

> Chunky cartoon game art: bold dark brown outlines of even thickness, flat colours with
> one soft shadow and one highlight, rusty oranges, warm browns, faded teal and cream,
> cheerful and scruffy, clean edges, no text, no letters, no numbers.

For things cut out of a sheet, ask for a **flat magenta (#FF00FF) background**. Start a
new Gemini chat, not one that made another game's pictures, or that game's style carries
over. Save each picture as it comes: the script will expect them in this order, as
`raw/01.jpeg`, `02` and so on.

## Parts (pictures 1–3)

The parts must be drawn **straight from the side, perfectly square**, or they won't meet
in the grid.

**1. The frame and the driver.**
> [the style] A sheet of 6 separate game pieces in 2 rows of 3, on a flat magenta
> background with wide gaps. Each piece is drawn straight on from the side and fills a
> perfect square. Top row: a wooden crate with a diagonal brace and nailed corners; a
> riveted steel frame with an X brace, grey-blue; a cut-open red metal bucket seat with a
> cheerful raccoon sitting in it, facing right, brass goggles pushed up on his forehead,
> paws on the rim. Bottom row: the same raccoon in the same seat with wide scared eyes and
> an open mouth; the same raccoon cheering with both paws up; the same raccoon dizzy, his
> goggles crooked.

**2. Things that make it go.**
> [the style] A sheet of 6 separate game pieces in 2 rows of 3, on a flat magenta
> background with wide gaps. Each piece is drawn straight on from the side and fills a
> perfect square. Top row: a small mustard-yellow lawnmower engine bolted in a dark square
> frame, with an exhaust pipe on top; an old teal desk fan in a square frame, its blades on
> the left side; the same fan with its blades blurred, spinning. Bottom row: a big brown
> soda bottle lying on its side, its cap on the left, strapped in a metal bracket; the same
> bottle empty and clear; a red party balloon with a knot at the bottom.

**3. Wheels and junk.**
> [the style] A sheet of 6 separate objects in 2 rows of 3, on a flat magenta background
> with wide gaps, each drawn straight on from the side. Top row: a small grey shopping cart
> wheel with five spokes, a perfect circle; a chunky black truck tire with a rusty orange
> hub, a perfect circle; the round end of a green oil drum, a perfect circle. Bottom row: a
> plain cardboard box, taped shut; an old dented cream refrigerator standing up, with a
> magnet on its door; a single long wooden plank lying flat.

## The place (pictures 4–7)

**4. The sky.**
> [the style] A wide empty sky over a junkyard at golden hour, 16 by 9, dusty teal at the
> top fading to warm peach at the bottom, a low pale sun at the right, a few long soft
> clouds. Sky only: no ground, no buildings.

**5. The far heaps.**
> [the style] A wide strip of distant junkyard skyline, 16 by 6: heaps of stacked cars,
> two cranes with hanging claws, a crooked water tower, all in pale hazy grey-brown with
> few details. The left and right edges are at the same height so it can repeat. The whole
> area above the heaps is flat magenta.

**6. The near heaps.**
> [the style] A wide strip of nearer junk heaps, 16 by 5: old tires, crushed cars, washing
> machines, bathtubs, a street lamp leaning, in darker warm browns. The left and right
> edges are at the same height so it can repeat. The whole area above the heaps is flat
> magenta.

**7. The ground.**
> [the style] A square cutaway of packed earth seen from the side, filling the whole
> picture: warm brown at the top getting darker toward the bottom, small pale stones, and
> a few buried things (a tin can, a gear, a bolt, a green bottle). No grass, no surface, no
> sky. The left edge matches the right edge so it can repeat.

## The front (pictures 8–9)

**8. The title.**
> [the style] A wide picture, 16 by 9: the raccoon with brass goggles driving a ridiculous
> car made of crates, a lawnmower engine, two mismatched tires, a desk fan and a red
> balloon, flying off a dirt ramp in a junkyard at golden hour, bolts and a wheel falling
> off behind. The car is at the lower right. The top half and the middle are calm sky, left
> clear for the game's name and buttons.

**9. The flag and the star.**
> [the style] A sheet of 3 separate objects in one row on a flat magenta background with
> wide gaps: a black and white checkered flag flying to the right on a straight metal pole;
> a gold five-pointed star cut from sheet metal with a rivet in the middle; the same star
> as a dull, rusted, empty outline.

# Phase 2: two new worlds

Eleven pictures would be a lot at once: if you only have time for some, do 10 and 11 first.

Two new places and five new parts (the spring, umbrella, snow tire, float drum and paddle wheel; the
umbrella opens). These have the style line already in them, so each block is one copy and paste. Use the
**same Gemini chat** as pictures 1–9 if you still have it, or attach `raw/02.jpeg` and say "match this style".
Save them in this order as `raw/10.jpeg`, `11` and so on.

## Parts and junk (pictures 10–11)

**10. The new parts.**
```
Chunky cartoon game art: bold dark brown outlines of even thickness, flat colours with one soft shadow and one highlight, cheerful and scruffy, clean edges, no text, no letters, no numbers. A sheet of 6 separate game pieces in 2 rows of 3, on a completely flat magenta (#FF00FF) background with wide gaps between them and nothing touching, no shadows on the background. Nothing in the drawings is pink, purple or magenta. Each piece is drawn straight on from the side, not at an angle. Top row: a thick steel coil spring standing upright between two flat square metal plates, filling a square; a closed yellow umbrella standing straight up, with a wooden handle at the bottom; the same yellow umbrella wide open, seen from the side, its handle straight down. Bottom row: a chunky black snow tire with short steel spikes all round its edge and a pale blue hub, a perfect circle, only the wheel with no bracket or axle; a sealed teal oil drum lying on its side in a square rope harness, filling a square; an old wooden paddle wheel with eight flat paddles and a rusty iron hub, a perfect circle, only the wheel with no bracket or axle.
```

**11. Things on the road.**
```
Chunky cartoon game art: bold dark brown outlines of even thickness, flat colours with one soft shadow and one highlight, cheerful and scruffy, clean edges, no text, no letters, no numbers. A sheet of 6 separate objects in 2 rows of 3, on a completely flat magenta (#FF00FF) background with wide gaps between them and nothing touching, no shadows on the background. Nothing in the drawings is pink, purple or magenta. Each is drawn straight on from the side. Top row: a big packed snowball, a perfect circle; a square block of clear pale blue ice with an old boot frozen inside; a scruffy snowman of two snowballs with a saucepan for a hat. Bottom row: a round orange and white harbor buoy, a perfect circle; the round sawn end of a log with its rings showing, a perfect circle; a square wooden fishing crate with a bit of green net hanging over it.
```

## World 2: Frostbite Dump (pictures 12–15)

**12. The winter sky.**
```
Chunky cartoon game art: bold dark brown outlines of even thickness, flat colours with one soft shadow and one highlight, cheerful and scruffy, clean edges, no text, no letters, no numbers. A wide empty winter sky at dusk, 16 by 9: deep blue-teal at the top fading to pale icy yellow at the bottom, a small pale moon at the upper left, a few long soft clouds, a few faint stars. Sky only: no ground, no buildings, no falling snow.
```

**13. The far snowy heaps.**
```
Chunky cartoon game art: bold dark brown outlines of even thickness, flat colours with one soft shadow and one highlight, cheerful and scruffy, clean edges, no text, no letters, no numbers. A wide strip of distant junkyard skyline in winter, 16 by 6: heaps of stacked cars under thick snow, a crane with a hanging claw and icicles, a frozen water tower, all in pale hazy blue-grey with few details. The left and right edges are at the same height so it can repeat. Everything above the heaps is flat magenta (#FF00FF), with no sky and no haze. The bottom edge is solid pale blue-grey snow all the way across, with no gaps.
```

**14. The near snowy heaps.**
```
Chunky cartoon game art: bold dark brown outlines of even thickness, flat colours with one soft shadow and one highlight, cheerful and scruffy, clean edges, no text, no letters, no numbers. A wide strip of nearer junk heaps in winter, 16 by 5: a half-buried car, a bathtub full of snow, old refrigerators, a pile of tires with snow on top, a leaning street lamp with icicles, in darker blue-greys with a few touches of rust. The left and right edges are at the same height so it can repeat. Everything above the heaps is flat magenta (#FF00FF), with no sky and no haze. The bottom edge is solid blue-grey snow all the way across, with no gaps.
```

**15. The frozen ground.**
```
Chunky cartoon game art: bold dark brown outlines of even thickness, flat colours with one soft shadow and one highlight, cheerful and scruffy, clean edges, no text, no letters, no numbers. A square cutaway of frozen earth seen from the side, filling the whole picture: cold blue-grey at the top getting darker toward the bottom, small pale stones, a few streaks of clear ice, and a few buried things (a tin can, a gear, a fish skeleton, an old skate). No snow on top, no surface line, no row of rocks at the top, no sky. The left edge matches the right edge so it can repeat.
```

## World 3: Soggy Bottom (pictures 16–19)

**16. The marsh sky.**
```
Chunky cartoon game art: bold dark brown outlines of even thickness, flat colours with one soft shadow and one highlight, cheerful and scruffy, clean edges, no text, no letters, no numbers. A wide empty sky over a marsh on a misty morning, 16 by 9: soft grey-green at the top fading to pale warm cream at the bottom, a low hazy white sun at the left, a few thin layers of mist. Sky only: no ground, no trees, no water.
```

**17. The far shipyard.**
```
Chunky cartoon game art: bold dark brown outlines of even thickness, flat colours with one soft shadow and one highlight, cheerful and scruffy, clean edges, no text, no letters, no numbers. A wide strip of a distant sunken shipyard, 16 by 6: leaning masts, the rusty front end of an old ship, a crooked lighthouse, bare crooked trees, all in pale hazy grey-green with few details. The left and right edges are at the same height so it can repeat. Everything above the shapes is flat magenta (#FF00FF), with no sky and no haze. The bottom edge is solid pale grey-green all the way across, with no gaps.
```

**18. The near marsh.**
```
Chunky cartoon game art: bold dark brown outlines of even thickness, flat colours with one soft shadow and one highlight, cheerful and scruffy, clean edges, no text, no letters, no numbers. A wide strip of nearer marsh junk, 16 by 5: an upside-down rowboat, wooden pier posts with ropes, tall reeds, a half-sunk car, a stack of fishing crates, an old anchor, in darker mossy greens and browns. The left and right edges are at the same height so it can repeat. Everything above the junk is flat magenta (#FF00FF), with no sky and no haze. The bottom edge is solid dark mossy green all the way across, with no gaps.
```

**19. The muddy ground.**
```
Chunky cartoon game art: bold dark brown outlines of even thickness, flat colours with one soft shadow and one highlight, cheerful and scruffy, clean edges, no text, no letters, no numbers. A square cutaway of wet mud seen from the side, filling the whole picture: dark olive-brown at the top getting darker toward the bottom, small round pebbles, a few roots, and a few buried things (a shell, a bottle, a fish hook, a rusty chain). No grass, no water, no surface line, no row of rocks at the top, no sky. The left edge matches the right edge so it can repeat.
```

## Choosing a world (picture 20)

**20. Three postcards.**
```
Chunky cartoon game art: bold dark brown outlines of even thickness, flat colours with one soft shadow and one highlight, cheerful and scruffy, clean edges, no text, no letters, no numbers. A sheet of 3 separate pictures in one row, on a completely flat magenta (#FF00FF) background with wide gaps between them and nothing touching, no shadows on the background. Nothing in the drawings is pink, purple or magenta. Each is the same size, a wide rectangle with rounded corners and a thick riveted metal frame. The first: a junkyard of stacked cars at golden hour, in oranges and browns. The second: the same junkyard under deep snow at dusk, in blues. The third: a misty green marsh with a half-sunk ship and a wooden pier. No animals or people in any of them.
```
