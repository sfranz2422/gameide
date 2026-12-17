# Progress

## Counterpoint, phase 3: the last case and awards (2026-12-17, waiting for review)

- **Case 4, "The Harbor Charter"** (`cases/04_charter.txt`): Prosecutor Vance is charged with stealing the town's
  1890 charter (the waterfront belongs to the people) from the courthouse's evidence room, and asks Juno to defend
  him; a city prosecutor, Iris Thorne, takes his place. The developer Desmond Pike took Vance's key card from his
  coat in the unwatched cloakroom while Vance gave a speech. Every tool comes back: two deductions, a clerk tied in
  two knots, pointing at Vance on stage in Teo's photo, three testimonies and a last question.
- A case can stand someone at another seat (`seats: vance witness`): the checker reads it, `seat_of` uses it.
- **Awards** (`AWARDS` in the rules, `_2awards.py`): twelve, one per case and eight for how a case went (no wrong
  answer, every spot, every knot, every deduction, every statement pressed, a comeback, every piece of evidence,
  every case). Read from the case as it's solved, kept across games (save "awards"), each told once by a toast;
  the Awards screen (from the title) shows them all, earned ones lit.
- **The teacher's pictures 35-44 are cut in** (Thorne, Bram, Pike, two new faces for Vance, four places, Teo's photo,
  a 4 × 4 sheet of icons and award medals); spots and the photo's proof measured on them. Vance's new faces came
  drawn bigger and cut off at the bottom, so they're shrunk to his first face's head and hung from its top
  (`MORE_FACES`); Vance's office came inside a cream border (`CROPS`). 138 pictures, 3.9 MB (budget 4.2).
- Tests: case 4 played whole, Vance at the witness stand, the awards from every kind of case, the screen, the
  checker's seats; 7 sabotage cases.

## Counterpoint, phase 2: two more cases and three new tools (2026-12-17, committed)

- **Case 2, "The Regatta Cup"** (`cases/02_cup.txt`): the yacht club's cup found in Rosa Quill's sail bag, 16 and
  the best sailor in the harbor. Commodore Hale took it while his slideshow ran itself, so his grandson could win
  Sunday's race. Five places, three testimonies.
- **Case 3, "The Gull at Dawn"** (`cases/03_gull.txt`): Teo is the client, charged with stealing Isla Marsh's
  painting; the gallery's owner, her nephew Felix, had sold the original and hung his own copy, and the gull in
  it flies the wrong way.
- **Deductions** (`=== deductions`, `a + b -> label`): two pieces put together in the Court Record (pick one,
  Combine with..., pick the other; either order) play a label that adds what Juno worked out. A pair that
  doesn't fit just says so; the record counts "Deductions made: a of b".
- **Knots** (`> knot prompt | ok ev, ev -> label | wrong label`): a witness who won't talk until shown the
  right thing. The topic says "(tied in N knots)"; a wrong piece ends the talk at no cost, "Let it go for
  now" leaves without guessing, and a knot untied stays untied (the topic carries on from there, reloads too).
- **Pointing** (`> point prompt | ev | x1 y1 x2 y2 -> label | wrong label`): in court, Teo's photo fills the
  screen and Juno clicks (or moves the glass to) the proof. A wrong spot costs patience.
- The checker follows all three: knots wait for their evidence (and say which they want), deductions run once
  both pieces are found, only a photo can be pointed at and its proof must be above the words, knots belong to
  the investigation and pointing to the trial.
- **Pictures 21-34** (PROMPTS.md: 5 people, 6 places, Teo's 2 photos, a second icon sheet) came the same day and
  are cut in; every new spot and both photos' proof boxes were measured on them. With 101 pictures the game
  was 6 MB, so its pictures are judged "the same" at 33 dB, not 38 (`SEEN_DB`; quality 75-85 for most, which
  can't be told apart at twice the size): 3.0 MB.
- Tests: cases 2 and 3 played whole by clicking (combining, knots, pointing), each new tool on its own,
  the checker's new refusals; 15 sabotage cases.

## Counterpoint, phase 1: the first case (2026-12-16, committed; the teacher: "much better")

- A courtroom mystery in the genre the teacher asked for (Ace Attorney's), an original one: Juno Reyes, a new
  defense lawyer in the harbour town of Port Merrow; her friend Teo; Prosecutor Vance; Judge Oduya. Thefts and
  mysteries, never murders (the teacher's choice). The board is cases solved.
- Case 1, "The Merrow Light": the town's lighthouse lens stolen in a storm, the night cleaner arrested.
  Investigate five places (examine spots in the picture, talk to people, move), gathering nine pieces of evidence;
  then the trial: three cross-examinations (press a statement to hear more, present the evidence that proves it
  wrong: "OBJECTION!"), a question, two pieces of evidence asked for, a confession, NOT GUILTY.
- A wrong objection or answer costs one of the judge's five gavels of patience; none left, guilty, and back to the
  last safe point with full patience. A reload carries on from the very line being read.
- Cases are text files (cases/*.txt); the build refuses one that can't be solved: evidence the trial wants that the
  investigation never finds, a testimony with no lie in it, a misspelt person, face, label or piece of evidence, a
  trial that stops. Plays by mouse, keys (a magnifying glass to examine) or pad.
- The teacher's 20 Gemini pictures (PROMPTS.md) are cut in (2026-12-17, cut_sheets.py): eight people with all
  their faces, the courtroom's four walls and desks, the five places, the evidence icons and the title. The spots
  to examine were measured again on the real places. Examining now works as the genre does: the person steps
  aside, the words shrink to a strip, and you stay examining until Done looking. Bangers and Nunito type (OFL).
- Phases to come: 2 more cases and harder tools (deductions joining two clues, pointing at the lie in a picture,
  witnesses who won't talk until broken), 3 a last case tying them together and awards.

## Candlemate duels (2026-12-16, waiting for review)

- Two students in a room play each other: "Duel in room ABCD" on the title (the lobby's Find me a match pairs two).
- Dread for both, worked out from the moves: pieces lost and checks raise yours; Fearful fogs their pieces, Haunted
  one of yours won't obey, full Dread loses. Ten minutes each, a clock that waits while your opponent answers a question.
- Black sees the board turned round. Yield, claim a match your opponent left, play again with colours swapped;
  a reload carries on. Moves are checked by both games, so a changed game can't play an illegal move.

## Candlemate, phase 4: pilgrims and awards (2026-12-16, committed 09e900a)

- Six pilgrims chosen before each descent (the Lamplighter always; the Gravedigger, Thief, Penitent, Alchemist
  and Heretic opened by awards), each starting with different relics, rites, recruits, gold or a Scar.
- 18 awards kept across descents (a match won, a Warden beaten, floors, a swift mate, promoting to a Queen,
  en passant, winning without your Queen, the dark yielding, recruits, relics, rites, gold, breaking), each
  told once by a note at the top of any screen; an Awards screen from the title.

## Candlemate, phase 3: omens, Scars and the Lightless One (2026-12-16, committed 9bcae05)

- Omens on a Hall or Crypt while Uneasy or worse (shown at the door): Cold Draught (the dark looks deeper),
  Creeping Shadows (the fog regardless), Rats (no a- and h-pawns), Rot (pieces lost cost more Dread),
  Deathly Silence (the first relic silent), Guttering Light (40 moves to win, or a draw).
- Full Dread breaks your nerve instead of ending the descent: a Scar (Paranoid, Hopeless, Shaking, Haunted
  Eyes) or now and then Resolve (Steadfast, Clear-eyed, Fervent), told on its own screen, mid-match or not.
  Full again while Scarred, the candle goes out.
- The Lightless One on floor 8 (the fog always, Dread every 6 moves). Beaten: home a winner, or on into the
  Deep, where five Greater Wardens wait (the Hollow Bride, the Tithe Collector, the Pale Twins, the Grave
  Worm, the Mirror Saint).
- A steady reference player now reaches floors 4-8 (about 5.5).

## Candlemate, phase 2: the Peddler (2026-12-16, committed 9dc2d31)

- Gold for every match won (more deeper down and from a Warden), a little for a draw.
- The Peddler after every match: a recruit (a piece that stands on your third rank at the start of every
  match from then on, four at most), two relics and a rite; a fresh stock for a price; relics to sell.
- The dark brings pieces of its own from floor 3 (a Knight, then a Bishop, a Rook, a Queen).
- 20 relics and 8 rites, Gloomwick's pictures with chess rules: the Crow's Eye lifts the fog, the Twin Candles
  take back a move, the Raven Quill shows a good move, the Censer of Myrrh wards off curses, and more.
- A camp after each Warden: rest, read (a free rite) or search the ruins (gold).

## Candlemate, phase 1: the board (2026-12-16, committed ce5eaed)

Chess in Gloomwick's dark, the second of the two games the teacher asked for (after Wickjack).
- Full chess against the dark: every legal move (castling, en passant, promotion with a choice), check,
  mate, stalemate, fifty moves, repetition, too little to mate. The move generator matches the standard
  perft counts from six positions.
- Move by clicking, dragging, or the keys (arrows and Space). The dark thinks a little each step, so the
  game never freezes; it looks 1 to 3 moves ahead and judges more carefully deeper down. It yields a game
  it can't save; you can yield too.
- Three matches a floor, the third a Warden's with a chess curse (no Bishops, the Warden's Knights for
  pawns, no castling, a bell that tolls Dread, Knights-only promotion, dearer losses, no double steps).
- Dread from pieces lost and checks, eased by pieces taken and wins. Fearful: a fog hides the dark's pieces
  your own can't see. Haunted: one of your pieces won't obey each move. Full Dread ends the descent.
- The teacher's five Gemini pictures are cut in (`cut_sheets.py`): bone and iron pieces, the stone board, the title and the room.

## Wickjack, phase 4: pilgrims and awards (2026-12-16, pushed 5a0ba9f)

- Six pilgrims, chosen before each descent, with Gloomwick's portraits: the Lamplighter (always open), the
  Gravedigger (Twos and Threes buried from the shoe, the Spade, 85 gold), the Thief (the Crow's Eye, 75
  gold), the Penitent (the Rosary, a Candlemass rite, tables add 2 less Dread), the Alchemist (Gilding and
  Waxing, the Peddler's rites a third cheaper) and the Heretic (the Blood Chalice, the Fear-Eater and the
  Shaking scar). Each but the first is opened by an award.
- 18 awards, kept across every descent and told by a toast on any screen: a blackjack, a doubled hand won,
  five cards won, three hands at once, three blackjacks at a table, a Warden beaten without a hand lost, a
  toll won on the last hand, floors 3, 5 and 10, the Lightless One, 4 relics, 5 rites, 300 gold, breaking
  and Resolve. An award earned by the hand that ends a descent is still kept.
- The bot with each pilgrim (median floor): Lamplighter 5, Gravedigger 5, Thief 4 (it can't use the Crow's
  Eye's view), Penitent 7, Alchemist 5, Heretic 3 (the last one opened, and the hardest).
- Showcase builds keep their WebP pictures in `showcase/.picture_cache/` (git-ignored): Wickjack's build
  went from 3.5 minutes to under 2 seconds, so a bug check's two rebuilds take seconds. The game's bytes
  are the same either way (checked file by file).

## Wickjack, phase 3: omens and the Lightless One (2026-12-15, pushed 32321af: "it looks great so far")

- Omens on a Hall's or Crypt's door once you're Uneasy, more often the more afraid: Cold Draught (two hands
  fewer), Creeping Shadows (cards you draw come face down), Rats (a lost hand costs half again), Rot (eight
  cards count nothing in your hand), Deathly Silence (your first relic is silent), Guttering Light (the toll
  half again). The Censer of Myrrh wards them off.
- Full Dread no longer ends the descent at once: your nerve breaks, leaving a Scar (Paranoid, Hopeless,
  Shaking, Haunted Eyes) or now and then Resolve (Steadfast, Clear-eyed, Fervent), and Dread falls back.
  Full again with a Scar, the candle goes out.
- Floor 8's Warden is the Lightless One. Beat it: home a winner, or on into the Deep, where the five Greater
  Wardens wait (the Hollow Bride, the Tithe Collector, the Pale Twins, the Grave Worm, the Mirror Saint).
- Every picture is Gloomwick's. The bot beats the Lightless One in about one descent in eight.

## Wickjack, phase 2: the Peddler (2026-12-15, reviewed and pushed, aa5af34)

- The Peddler after every table: two relics and two rites, a fresh stock (dearer each time), selling.
  Everything costs purse gold, the same gold you bet with.
- 20 relics, each with Gloomwick's picture: see the dealer's hidden card, see the next card, a 22 that
  counts as 21, ties that win, blackjack 2 to 1, give up a hand for half (G), five cards win, a bigger
  bet, two more hands, Wardens' curses warded off, and more.
- 8 rites, one use each: burn or raise or swap your last card, turn your cards face up, see the hidden
  card and the next, a hand that pays double, Dread down 15, gold.
- The camp after each Warden: rest (Dread down 25), a free rite, or gold.
- Tolls grow faster than bets as you go deeper: with relics the bot went on for ever (floor 86); now
  half its descents reach floor 5 and the best about 28.
- After review: a card a curse makes count nothing is greyed with a red 0; the candle's glow is over the
  candle painted in the corner, and the shoe moved below it.

## Wickjack, phase 1: the table (2026-12-15, reviewed: "remove the glow in the middle")

Blackjack in Gloomwick's dark, the first of the two games the teacher asked for (chess next).
- Three tables a floor (the Hall, the Crypt, a Warden's), each with a toll to win in 8 hands; bets
  from your purse; a bonus for each toll won. Hit, stand, double, split; blackjack pays 3 to 2; the
  dealer peeks and stands on 17.
- Dread from Gloomwick: rises with every table, busts and missed tolls, falls with blackjacks and
  tolls won early. Fearful hides one of your cards, Haunted the dealer's too; full, the descent ends.
- Seven Wardens with blackjack curses, Gloomwick's portraits.
- Gloomwick's cards, art, fonts and sounds; three pictures of its own asked for in PROMPTS.md.
- Every key (H S D P Enter), every button, saving mid-hand, questions only between hands, the board
  (deepest floor); a bot playing the usual chart tunes it (half reach floor 3, one in ten floor 6).

## Rattletrap, phase 2: snow and marsh (2026-12-14). The game is finished: the teacher chose no phase 3 (awards).

The teacher liked the plan: 24 more levels in two places, five parts, their pictures 10-20.
- **Frostbite Dump** (13-24): ice (ordinary wheels slide; snow tires' spikes grip), snowmen, snowballs and
  ice blocks, springs (a wheel hung from one gives, and they make the whole car hold together better),
  umbrellas (open by themselves in a fall), a fan level, gaps, and Avalanche.
- **Soggy Bottom** (25-36): ponds. Float drums hold a car up, paddle wheels push it, fans work too;
  Bandit's head under water for too long ends the run. Buoys, logs and fishing crates float.
- The title has a postcard for each place; a place opens with 15 / 36 stars, or by finishing the
  place before (a class stuck on one level still gets the rest).
- Cars now level themselves in the air (Bandit leans), so drives off ledges don't end on the nose.
  Levels 8 and 11 got easier: the far side of a gap used to be a wall.
- The workshop says when a car will sink, tip over in the water, or have nothing to push it there.
- Tested the way phase 1's retuning taught: 220 ordinary cars driven with Right held. Nearly every
  sensible car finishes every level; an ORDINARY list for every level holds it.
- Engine: physics_join's new kind "shock" (a wheel on a spring), in the docs.

## Duskbell: nobody can get stuck (2026-12-14)

The teacher and several students were stuck, "just an endless circle". Two causes:
- Asking Odile about the bell and then for a bed (not "Someone should go down into that
  crypt") meant the cellar was never mentioned again, so the hill to the bell tower never
  opened. She can now be asked any time, and the square says why the hill is closed.
- One-time checks that failed were gone for good (the tower, the vestry, the rope, the house
  in the vale, the founder's workbench). Now they come back after a long rest, and the
  failed roll says so.

Both mend the heroes already stuck, once the game is updated. The build now walks every state a
hero can be in (about 10,400) and refuses the story unless each can still reach an ending
with every roll failed. It found the inn's circle and no other. 3 new or longer tests,
6 sabotage cases.

## Rattletrap, phase 1: the junkyard (2026-12-14, waiting for review)

The teacher asked for "a game like bad piggies. you build a car and try to make it to the
finish line before falling apart." An original game in that genre: Bandit the raccoon and a
junkyard crew build cars from scrap. The teacher's choices: raccoons in a junkyard, the board
is total stars, and each level gives a budget.
- **The workshop:** put parts in a grid by clicking, dragging or the keys (so it works on a
  Chromebook's trackpad), each with its price. Nine parts: Bandit, crate, cart wheel, motor,
  truck tire, steel frame, fan, soda rocket, balloon. Parts not joined to Bandit show red.
- **The road:** real physics. Every joint has a strength and gives way when something pulls
  harder, so a bad landing shakes a car apart. Drive, back up, rockets, fans, let a balloon go.
- **12 levels**, each opening when the one before is finished. Three stars each: cross the
  line, nothing falls off, and a time or spending goal. Each level's car is remembered.
- **Every level is known to be winnable with all three stars:** `cars.py` holds a car that does
  it, and the test drives it through the keys. Random cars were tried too: on the last level
  about 1 in 8 finish and 1 in 16 win all three (before the retuning below).
- The teacher's 9 Gemini pictures are cut in by `cut_sheets.py`, and are an art library pack.
  The level cards moved to the left so the title's car shows. Bandit cheers, or goes dizzy.
- Fixed: parts that fell off after the line were counted in the result window.

After the teacher's first try ("the ground moving and I'm not going anywhere"):
- The ground's pictures were animating, so it slid along. They're held still, with a test.
- Level 1 walks you through a car part by part (green square, faint picture) until it's won.
- Level 2: a good car sat still because nothing on the road said to hold Right. A car that's
  slow and not being driven now says which key to press, and level 2's bumps are gentler.
- **Every level was too hard.** The teacher lost a motor on level 3 with a good car, holding
  Right. Driving 26 ordinary cars that way showed 0 of 7 finishing level 3, 1 of 15 level 5 and
  0 of 3 level 6: only the one winning car per level had ever been tested. Joints are half as
  strong again, and the bumps, drops, gaps and fridge are gentler; now 7 of 7, 14 of 15, 3 of 3.
  Levels 4, 8 and 11 still need their part (tires, a rocket, balloons). A test holds it.
- "Stuck!" says the real reason: the motor broke off, the wheels are slipping, it tipped over.
- The workshop says what will stop a car (no wheels, dragging, one wheel, nothing to push it),
  Go! lights up once it will go, and a stuck car says why.

New in GameIDE, for any game:
- `physics_join(..., strength=10)` makes a joint that can break; `physics_broken()` says which did.
- `physics_ground(points)` is sloping ground.
- **Fixed:** joints made in a room's Create events vanished with no error, because the physics
  world was emptied after them.

### Tests
rattletrap.test.ts (39 tests), a board test, a download budget, 3 new physics tests for joints
and 3 for ground, 27 sabotage cases, all caught.

## Duskbell, phase 3: Mourning Vale, three endings, awards (2026-12-11, waiting for review)

The teacher played chapter two ("looks good, lets continue"). Chapter three
(`scenes/08_vale.txt`, 131 scenes now) opens from the square once chapter two's last
note is read:
- **The empty village:** a specter at dusk. Fight it, slip past (Stealth), or a
  class's own way: a cleric's holy symbol (Religion), a wizard's chalk circle (Arcana).
  The founder's house holds Mira's letter (Investigation).
- **The foundry:** two suits of animated armour. Fight, scratch out their runes
  (Arcana), or climb the back wall (Athletics). In the casting hall is the watchman, a
  wight with an archer. Fight it or talk it to rest (Persuasion 15). The founder's
  workbook holds the true note.
- **The bell pit:** Aldric Thorne, the bellfounder, who casts bells to call back the
  people he lost to a fever twenty years ago. Every bell is a little flat, so it calls
  the restless instead.
- **Three endings**, each a deed of 15 renown:
  - *mercy*: talk him down; Mira's letter makes it DC 12 rather than 17;
  - *the true note*: beat him, then ring the great bell true, if you found the note;
  - *the broken mould*: beat him and break it.
  Each ending finishes the quest (30, and the class bonus) and leads home, so a hero can
  go on finding what they missed.
- New rules: creatures that strike twice (`multi`: the armour, the wight, the
  founder). The founder's **toll** is a burst around him: a Constitution save for half,
  ready again on a 5 or 6, shown as a ring on the grid with a struck bell's sound. At
  half health he calls one suit of armour.
- **Awards** (`AWARDS`, 15 of them) are worked out from the deeds every time, never
  stored, so an older save already has what it earned. Each is told once as it's earned
  ("Award: Light Feet!"); the title has an Awards list.
- Tuned with the bot (10 runs a class): every fighter, rogue and cleric reaches an
  ending; 8 of 10 wizards do (the other two lose the first cellar fight, and did before).
  The founder was eased (60 HP, AC 14), and the village has one specter, not two: a
  wizard's fire and cold are resisted by specters, and two of them beat wizards 625
  times in 632 tries.
- The teacher's Gemini pictures 19–23 (`PROMPTS.md`) are cut in: three scene pairs, four
  creature cards (taller than chapter two's, so their face squares were measured afresh),
  four ground tiles in one row.

### Tests
adventure.test.ts has 41 tests (new: the toll and multiattack, awards from deeds, the
title's awards list, the endings and the vale's gates, and the bot playing the whole
story to an ending as every class). 74 sabotage cases.

## Duskbell, phase 2: chapter two, levels 4 and 5, gear (2026-12-10, waiting for review)

The teacher played phase 1 ("the game looks great keep going") and asked for two changes:
- **Fixed: a TypeError after beating the last rat.** "Onward" ended the fight, and the Battle
  screen still drew once more that frame, reading the fight that was gone. Battle's draw
  events now stop when there's no fight. A test wins on the screen and presses Onward (it
  hit the same error first), with a sabotage case.
- **Gentler words for high school.** The risen are "the restless" everywhere (story, rules,
  title, battle hints); no bodies, faces, burial clothes, skull walls or "the walking dead".
  The zombie is a "Fen Shambler" on screen. "Turn Undead" keeps its SRD name.

**Chapter two** (`scenes/05_village_two.txt`, `06_weir.txt`, `07_wood.txt`; 100 scenes now):
after the bell, a notice board in the square offers two quests in either order.
- **Sallow Weir:** a miller's boy followed lights onto the marsh. The miller gives a
  magic blade or a wand; giant frogs in the reeds (or creep past); a will-o'-wisp over the
  sleeping boy on an island of standing stones (or wake him first).
- **The high folds:** wolves driven out of Blackthorn Wood. Fight them, or drive or calm
  them with a check. Then a giant spider in the old charcoal kilns, which can be burned out
  first, and its den, where a Cloak of Protection lies. Then the great wolf: calm it, or fight.
- Both point up the valley to Mourning Vale, which is phase 3. The last note on the board
  closes the chapter.
- **Tolley's forge** sells Studded Leather (rogue, AC 12 + Dex) and Splint Armour (fighter and
  cleric, AC 19).

**Rules** (SRD 5.1): level 4 raises the best ability by 2; level 5 gives proficiency +3, Extra
Attack (fighter), Uncanny Dodge (rogue), Fireball (wizard), Spirit Guardians and Destroy Undead
(cleric), and cantrips a second die. New creatures: giant frog, will-o'-wisp (AC 19, resists
ordinary steel), wolf and dire wolf (knock you prone), giant spider (a web that holds you until
an Athletics check; poison halved by a save). Gear (`GEAR`): one of each kind worn; magic
weapons overcome steel resistance. A Fireball's burst is shown on the grid before you cast it,
since it catches the wizard too.

Tuned with the bot over chapters one and two (10 runs a class): every class finishes and
reaches level 5 at the chapter's end. The wisp was unbeatable for a wizard at first (fire and
cold resisted) and the den too hard for all; both eased.

The teacher's Gemini pictures 13–18 (`PROMPTS.md`) are cut in by `cut_sheets.py`: four
scene pairs, five creature cards (tokens cropped about each face), five ground tiles. All 69
pictures go out as WebP: the game is 2.4 MB.

### Tests
adventure.test.ts has 37 tests (11 new: levels 4–5, Extra Attack, Uncanny Dodge, Destroy
Undead, gear and the forge, prone, webs and poison, Fireball and Spirit Guardians, gliding,
the notice board, and the bot finishing chapter two as every class at level 5). 60 sabotage
cases.

## Duskbell, phase 1: a dice adventure, chapter one (2026-12-10, waiting for review)

`showcase/adventure/` (`python3 showcase/adventure/build.py` → `out/Duskbell.zip`). A dark
storybook adventure with grid fights, the teacher's choices: one hero of four classes
(Fighter, Rogue, Wizard, Cleric), a spooky original world, renown on the board. The
rules are the SRD 5.1's (CC-BY-4.0, credited on the title and in the zip's README). The
world, names and story are Duskbell's own.

- **Making a hero**: a class, the standard scores or 4d6 rolled once (asking again shows
  the same roll), a name. A hero alone gets twice the hit die at first level
  (`SOLO_FIRST_HP`), since the SRD expects a party.
- **The story** is 61 scenes in `scenes/*.txt`, a small text format: paragraphs shown
  by flags, choices limited by flag, class, thing or gold, d20 checks against a DC with
  the roll shown landing, effects (gold, XP, things, rests, deeds). `check_scenes.py`
  runs in the build and refuses a scene nothing leads to, one with no way on for
  everyone, a misspelt flag or skill, or a missing scene or fight.
- **Fights** on a 16 × 10 grid: initiative, 6 squares a turn (rough ground costs 2),
  attacks against AC with crits and natural 1s, advantage, damage types (the dead are
  weak to radiant or bludgeoning, a shadow shrugs off weapons), opportunity attacks,
  Disengage, Dodge, Dash, Hide and Sneak Attack, spells with slots, Turn Undead, Second
  Wind, Action Surge, potions and holy water, and fleeing from a way out. Monsters:
  giant rats (pack tactics), zombies (Undead Fortitude), skeletons, skeleton archers,
  a shadow, and the Hollow Sexton, who calls the dead at half health. You can calm him
  instead of fighting.
- **Dice come from the hero's seed and a count**, never the clock, so a reload rolls the
  same number. Fights save after every move.
- Levels 1 to 3 in chapter one (XP 300, 900). Short rests spend hit dice; the Dawn House
  wakes a fallen hero for half their gold.
- **Renown**: every deed (a first monster of a kind, a secret found, a quest) pays once,
  ever, whichever hero did it. A quest pays 10 more the first time as each class, so
  playing every class pays.
- Questions only on a story page with no die rolling, or on your turn in a fight.
- Tuned with a bot playing 30 stories per class (`adventure.bot.py`, also run in the
  test): every class finishes. The Fighter and Cleric fall rarely; the Rogue and Wizard
  need care (the bot is clumsy with them, so people will do better).

**The teacher's 12 Gemini pictures are in** (`raw/`, prompts in `PROMPTS.md`), cut by
`cut_sheets.py` into `art/`: 14 scenes, the title, four portraits, round tokens cut about
each face (gold rims for heroes, red for monsters), floors and walls. The standing heroes
(picture 11) and whole monsters are kept as `extra_*`: at 48 pixels a whole body didn't
read, so tokens are faces. The download is 1.7 MB.

### Tests
`src/showcase/adventure.test.ts` (26 tests: hero, checks, the seed, story rules, the
scene checker, levels, rests, every battle rule, clicks and keys, reloading mid-fight,
renown, and the bot finishing chapter one as each class), its board in `scores.test.ts`,
its download budget in `download.test.ts`. 39 sabotage cases (`duskbell:`, runner `ADV`).

### Next (phases 2 and 3, once reviewed)
2: more quests from the village, gear to buy and find, levels to 5, more spells. 3: the
curse's source in the Mourning Vale, endings, awards.

## Draw Your Own: four lessons on drawing sprites and using them (2026-11-13, waiting for review)
- A new shelf on the Learn page, after Art and Tiles (your 2026-10-30 order keeps Art and Tiles third):
  1. **Draw a Sprite**: Draw your own (named **hero**, 32 × 32), the pencil, colours, Fill, the eraser and Undo; a Hero object, in the room, moved with the arrow keys; change the drawing and Play again.
  2. **Animate It** (starts with lesson 1's hero): Copy frame, legs moved, Show last frame, Play and speed in the editor; then walking only while moving, facing the way it goes (`image_speed`, `image_index`, `image_xscale`).
  3. **Shapes and Flips**: a 16 × 16 coin from two circles (Filled, Shift), coins to collect; an enemy made by pasting the hero into a new sprite, Flip ↔ and Fill; it walks at you and `room_restart()`.
  4. **Pictures from a Sheet**: downloads `snow-climbers.jpg` (Snowcap Scramble's climber sheet as Gemini drew it, half size, with `License-gemini.txt`), cuts it with Find the pictures (Leave out all, then three poses), puts it on the Hero, and **credits Gemini in the game**: a Credits object drawing "Art made with Google Gemini".
- Two quiz questions in each; every step's checks state only what that step asks.
- New for them: two checks that read the pictures, `sprite hero has a drawing on every frame` and `sprite hero's frames are all different` (the lesson pane, the notes' tests and the teacher's Check all hand in the game's pictures); `Hero has sprite climber` names which sprite; a **Name** box on Draw your own; **Leave out all** / **Keep all** in the importer; starters `draw-1` and `draw-2`.
- Your rule against "copy" in tutorials (no copying code) now lets through only the sprite editor's buttons named in bold, **Copy** and **Copy frame**: a drawing lesson has to say which to press. Everything else was reworded (lesson 3 is "Shapes and Flips", not "Shapes, Copy and Flip").
- Tests: `e2e/draw.editor.spec.ts` does all four lessons as a student would, drawing with the mouse, and every step's checks must pass; 4 unit tests for the new checks; 5 sabotage cases.

## Fix: drawn frames didn't animate when Play was pressed (2026-11-13, waiting for review)
- The sprite editor's Play (under the frames) did nothing while a drawing tool was chosen, and a drawn sprite opens with the pencil, so a student's own animation never played there. It plays now with any tool; a click on the picture while it plays stops it on that frame (rather than drawing on a moving one). The game itself always animated them.
- Tests: 1 browser test; 1 sabotage case.

## The showcase games' Gemini art in the free art library (2026-11-13, waiting for review)
- **Eight new packs** in Add a sprite → Free art library, one per game whose pictures are here: Snowcap Scramble, Order Up!, Snowfort Flags, Zoomtown Cup, Squeeze, The Lanterns of Hollowmere, Tabletop Siege, Undertow. About 1,000 pictures, 15 MB, made by `scripts/make_gemini_library.py` from each game's cut pictures (`showcase/<game>/art/`).
- Sorted into sheets students already know how to use: **Characters** (each character's poses together on a row: click them in order, shift-click for a run, and they're one animated sprite), Big characters, Things, Small things, Big things, **Ground tiles** (offered as a tileset), Backgrounds. Shrunk to game size (Order Up! and Squeeze keep theirs at twice); a sheet shrinks all its pictures alike, so characters stay one size beside each other. Game titles are left out.
- **Gemini gets the credit** (the teacher's ask): "Made with Google Gemini" on every one of their cards, the library's opening words say so, each pack's page has a box asking students to credit it in their game ("Art made with Google Gemini"), every pack has a License.txt saying the same, and the sprites it makes are named `gemini-<game>-…`. A test fails on a Gemini pack without its credit.
- Not here: football, baseball, mystery, Greymire and Ridgeline Rally, whose pictures are only in zips (see the showcase notes). The script takes any game with an `art/` folder; add one to `GAMES` to include it.
- Tests: the library checks (every sheet a whole number of cells; Gemini packs credit Gemini in the pack and its License.txt), every pack opens with its credit shown or not, a Gemini climber's six poses become a sprite; 1 sabotage case.

## Find the pictures: cutting up a sheet that isn't a grid (2026-11-13, waiting for review)
- A fourth way to cut a picture in Import, beside Whole picture, Equal frames and Grid: **Find the pictures**, for a page of drawings scattered on a background, as Gemini draws them.
- The background is found from the corners (see-through corners mean it's already clear) and made see-through, with a soft edge and the background colour taken out of it, so outlines have no pink rim. **Background match** says how close counts as background.
- Each drawing is found and numbered in reading order (rows from the top, left to right; a tall pose beside short ones stays in its row). Pieces closer than **Join pieces closer than** (a first guess from the picture's size) are one drawing: sparks, a sword, a shadow. Specks are noise and go.
- Every frame is the size of the biggest drawing, each drawing in the middle across and **standing on the bottom** (or in the middle), so an animation doesn't jump; the origin is set to the feet. Big generated pictures are shrunk to about 96 px tall to start (**Size %**, every frame by the same amount, smoothly).
- Click a drawing to leave it out; **drag across drawings to make them one**; Undo joins. Adding frames to a sprite makes them that sprite's size.
- Tried on the showcase games' raw Gemini sheets (climber, cooking, flags, lemon, undertow): every drawing found on every sprite sheet tried, in 50 to 120 ms for a 2752 × 1536 picture. The first guess for joining (1% of the picture) joined two close poses on one sheet; it is now a 300th, which found them all.
- Tests: 8 unit tests (background, soft edge, islands, joining, reading order, placing), 1 browser test (a pink sheet: sizes, the spark joined, a drag join and Undo joins, leaving one out, the frame standing on the bottom with the pink gone); 8 sabotage cases.

## Drawing sprites, part 2: select, copy and paste, flip and turn, shapes, onion skin, strips (2026-11-13, waiting for review)
- **Shapes**: Line, Box and Circle, dragged; Shift makes a square or a circle; Filled for boxes and circles; lines and box edges take the brush size; the right mouse button draws them clear. Each shape is one undo step.
- **Select**: drag a box (marching ants); drag inside it to move what's in it, or nudge it with the arrow keys; Enter puts it down, Escape puts it down and lets go, Delete clears it, Ctrl+A selects everything. A moved piece's clear pixels don't cut holes in what's under it.
- **Copy, Cut, Paste** (buttons and Ctrl+C / X / V): nothing selected copies the whole frame. What's copied can be pasted into another frame or another sprite; it comes back where it was copied from, ready to drag. **A picture pasted from another program** while a drawing tool is chosen goes into the drawing (with any other tool, or none open, it still makes a new sprite, as before).
- **Flip ↔, Flip ↕, Turn ⟲, Turn ⟳**: the selection; with nothing selected, the frame; with **Every frame** ticked, all of them (a walk turned round). Quarter turns only (other angles smudge pixel art; `image_angle` turns sprites in a game). A frame that isn't square keeps its size when turned, centred, and loses what turns off its edges; the editor says so beside the buttons.
- **Show last frame** (onion skin): the frame before, faintly under the one being drawn.
- **Save as strip**: the frames side by side as one PNG (`<name>_strip<n>.png`), which Import's Equal frames cuts back into the same frames.
- Fixed on the way: a frame button (Copy frame, Move, Delete) pressed while a stroke was still saving used the list from before the stroke, and the stroke was lost. Frame changes now wait for saves and work from the newest list.
- Tests: 8 more unit tests, 3 more browser tests (shapes, select/move/copy/paste, flips, every frame, onion, strip; a pasted picture; a frame button pressed mid-save), 13 more sabotage cases. Three of them were MISSes at first and found real holes in the tests: a test read the canvas before the frame had loaded (the canvas now says `data-loaded`), and a unit test's clear pixel landed on a clear one.

## Drawing sprites, part 1: draw one and play it (2026-11-13, waiting for review)
- **Draw your own** is the first choice in Add a sprite: a clear picture of any size up to 256 × 256 (16, 32 and 64 are one click; 32 × 32 to start). It opens with the pencil, named `drawing` (then `drawing2`…), origin in the middle.
- **The sprite editor draws**, on any sprite (imported pictures and the free library's too): **Pencil** (brush 1 to 4 pixels; the right mouse button erases), **Eraser**, **Fill** (stops at lines, never leaks through a corner), **Pick colour** (takes a pixel's colour and goes back to the pencil). Colours: any colour from the colour box, 32 starting swatches of GameIDE's own, and the picture's own colours ("In this picture"), for touching up art someone else drew. Zoom − / +, a pixel grid (6× and up), and a checkerboard of one square a pixel while drawing. Origin and Mask are the same as before, in the same row.
- **Frames to animate**: New frame (clear) and Copy frame (this one, to change a little), after the frame shown.
- **Saved stroke by stroke**: each stroke becomes a new picture for that frame (a stored picture never changes), the automatic mask refits to it, and **Undo takes back one stroke** (the top bar's or Ctrl+Z). The game uses the drawing the next time Play is pressed; nothing else to do.
- Each saved stroke is a new small file in the game's 40 MB (a 32 × 32 drawing is well under 1 KB a stroke), the price of Undo working stroke by stroke. Worth watching if students make big pictures.
- Not yet (part 2, if wanted): lines, boxes and circles; mirror drawing; flip and turn; resizing the picture; seeing the last frame faintly under this one (onion skin); select and move.
- Tests: 8 unit tests (pencil, line gaps, fill, colours), 2 browser tests (a drawn sprite collides by its exact pixels in a running game; undo, fill, picker, eraser, copy frame); 8 sabotage cases.

## Tabletop Siege: the cards to buy's own pictures (2026-11-10, waiting for review)
- The teacher's Gemini pictures 14-17 (`raw/snow/`) replace the stand-ins: a kangaroo (crouched, mid-hop, punching), a fire salamander (breathing fire), a moose (charging), a hedgehog (curling into a spiky ball), a squirrel with its sack; campfires with each side's flag (blazing up now and then, and while melting something), beaver dams, a firework burst (each Fireworks burst, tinted), and eight card pictures. The salamander's flames and the firework are many pieces, so those rows are cut by columns.

## Tabletop Siege: coins, upgrades, and eight cards to buy (2026-11-10, waiting for review)
- **Coins** (the teacher's numbers): every match pays once as it ends: 30 for beating a player, 10 for beating the computer, 3 for a loss or a draw. Shown on the end panel and the title; kept in the save.
- **Upgrades**: every card from level 1 to 5, +10% health and damage a level (spells hit or heal harder, ice and dams last longer), for 20, 40, 80 and 160 coins. The level shows on each card in the hand and on the deck screen. An Ice Golem's chunks keep its level.
- **The computer plays at your deck's average level** (a fair fight). **In a room** your levels go to the host with your deck, and the host plays your cards at them; made-up levels (not 1 to 5) are level 1. The save is the browser's, so a student with browser tools could give themselves coins or levels: like any game that keeps its own score, it touches no grade.
- **Eight cards to buy** (the teacher's picks; all 16 earlier cards stay free): Kangaroo (hops the creek anywhere, 80), Fire Salamander (triple damage to snow things, 60), Moose (each hit knocks troops back, 100), Hedgehog (hurts what hits it, 60), Beaver Dam (dropped on a bridge, their troops go round by the other lane, 80), Campfire (warms yours, melts their snow things, 80), Fireworks (bursts all over a circle, 100), Squirrel Thieves (two; a tower hit steals an energy, 60). The deck screen shows all 24 in three rows: a card still in the shop is dimmed with its price, and the button under the cards buys or upgrades the one last clicked. A deck saved with a card never bought isn't played.
- **Stand-in pictures** (other troops' pictures, tinted; a campfire, dam and fireworks drawn by the game) until the teacher's Gemini pictures: prompts 14-17 in `showcase/siege/PROMPTS.md`.
- Also: the drop zone now lights the whole field for spells (it showed only your half, though they could already go anywhere).
- Tests: 17 more; 40 sabotage cases, and four older cases pointed at their lines again.

## Tabletop Siege: the eight new cards' own pictures (2026-11-10, waiting for review)
- The teacher's Gemini pictures 10-13 (`raw/snow/`) replace the stand-ins: sled riders sliding and crashing in a spray of snow, a polar bear, an arctic fox, a frost fairy (her shots a frosty spark), an ice golem that breaks up in a burst of ice into two little ice chunks, a snow cannon that fires with a puff, an avalanche wave rolling in and crashing down, hot cocoa with a warm glow of hearts, and eight card pictures. Sheet 12's rows are cut by columns (hearts and broken ice are many pieces).
- Also: an older sabotage case had lost its line when dropping past the creek came in; pointed at it again.

## Tabletop Siege: eight more cards, and your own deck (2026-11-10, waiting for review)
- **Eight new cards** (the teacher's picks): Sled Riders (fast; the first hit after a run-up does double), Polar Bear (each swipe hits everything around), Arctic Foxes (a pack of four), Frost Fairy (flies; her shots slow what they hit), Snow Cannon (a building: shoots far at troops on foot, melts), Avalanche (snow crashes down on a circle; towers a little), Hot Cocoa (heals your troops in a circle), Ice Golem (breaks into two ice chunks that keep fighting). Every number in `_1rules.py`.
- **Pick your deck** (the teacher's choice): "Your deck" on the title (in a room too, while you wait) shows all 16; click to take one in or leave it out, Done at 8; kept for next time. A match deals from it. In a room your deck goes with you and the host's game deals from it, if it's 8 different real cards (else the starting deck). The computer uses the starting deck.
- **Stand-in pictures** for the new ones (other troops' pictures, resized and tinted; a cannon drawn by the game; framed stand-in cards) until the teacher's Gemini pictures come: prompts 10-13 in `showcase/siege/PROMPTS.md`.
- Tests: 10 more (each card's rule, the deck screen by clicking, the other player's deck in a room); 16 sabotage cases.

## Tabletop Siege: past the creek, and facing the enemy (2026-11-10, waiting for review)
- **Knock a tower down and you may drop troops just past the creek** in that lane (the teacher's ask; 90 pixels over, near the lane), the drop zone showing it; the same for the other side, mirrored, and checked by the host's game.
- **Troops turn to face what they're fighting** (even behind them), and face the way they walk; the other player's game shows them turned the same way, mirrored.
- Tests: 3 more; 4 sabotage cases.

## Tabletop Siege becomes a snowball fort war (2026-11-10, waiting for review)
- **The teacher's new setting**, from 9 new Gemini pictures (`showcase/siege/raw/snow/`, cut by `cut_sheets.py`): a snowy field, a frozen creek with a log bridge in each lane, snow-brick fort towers that crack and crumble, ice castles for keeps, pine trees and winter things about the field, swirling snowflakes as troops arrive, snowballs and icicles in flight. The game plays exactly as before.
- **The cards:** Snow Kids (3), Snowman (slows as it melts), Snowy Owl (flies; towers only), Penguin (a slingshot; hits owls), Yeti (huge; buildings only), Snow Wall, Big Snowball (rolls down a lane), Ice Patch (slows the other side). The code's objects are named the same way (SnowKid, Snowman, Owl, Penguin, Yeti, SnowWall, Snowball, IcePatch), since students read it; the battle's room is Field.
- Gemini drew three kid cards and put the wall, snowball and ice on one: the first kid is Snow Kids, and those three cards are framed from the winter-things sheet. The cutter now cuts a sheet row by row (a pair of mittens is two pieces), and the effects by columns (a swirl of snowflakes is many).
- Every troop faces right this time (checked at full size).

## Tabletop Siege: what the teacher found playing it (2026-11-10, waiting for review)
- **Golems walked backwards**: they face right like the others after all (seen small, I'd read the drawing wrong and turned them round).
- **Legs jittered**: Gemini's two walking frames are nearly one pose, so the second is now a legs-together step (as in Undertow), and the frame changes on a steady beat rather than every few pixels, standing only after a moment still.
- **A cup shot troops at the other lane's cup**: each lane's cup now shoots only troops in its own lane (crowding had pushed them toward the middle, in reach); the keep covers both. Archers' reach is shorter, so they stand where a cup can answer.
- **After the first cup fell, troops went across to the other lane's** instead of the keep; now a troop goes for its own lane's cup, then the keep. **The keep "never attacked"**: nothing came near it, for that reason; it does now (tested).
- **A troop dropped in the bottom lane went after one in the top**: troops fight only what's in their own lane.
- **The block wall** is bigger.
- Tests: 2 more; 3 sabotage cases, and an older one pointed at the rewritten line.

## Undertow: in the dark, and the role kept secret (2026-11-10, waiting for review)
- **Nobody shows outside your light** (the teacher's ask): the station stays dimly lit, but other players, their numbers, and anyone frozen appear only inside your own lamp's circle (70% of it, where it's bright enough to make them out). A Mimic's eyes see further, as before; ghosts see everyone. Frozen crew no longer glow: they're found by walking into them.
- **Your role flashes for five seconds** at the start of a round (big, in the middle: "You are a Mimic", who the other Mimics are, "Freeze the crew with F"), then it's off the screen, so a classmate glancing over can't read it. The Mimic's freeze timer is gone too; "F: freeze #3" still shows when someone is in reach and it's ready.
- Tests: 2 more in `undertow.test.ts`; 4 sabotage cases (and one older case pointed at the rewritten line), all caught.

## Tabletop Siege, phase 3: the teacher's pictures and the school's board (2026-11-10, waiting for review)
- **All 8 Gemini pictures are in**, cut by `showcase/siege/cut_sheets.py` into `art/` (67 pictures; `raw/` and `art/` committed): both teams' five troops walking and attacking (a plane flying and diving), pencil-cup towers that crack at half and fall over into a heap, lunchbox keeps (broken when they fall), the desk's wood, rulers laid side by side across the gap, desk things in the corners, glue, marbles, a wall of toy blocks, wind-up keys turning as troops arrive, puffs of dust, hit sparks, rubber bands and pencil shavings in flight, the eight card portraits, the title picture, and sparkles when you win. The other player's game draws all of it the same (the pictures come from where things are, not from steps).
- Gemini drew the golem facing left and every other troop facing right; the red side's are turned round, so the golem is turned the other way. Its blue marble caught a sliver of the red one; the cutter keeps only a drawing's largest piece there.
- **The school's board: wins against other players**, all told (kept with `save_set`). Wins against the computer don't count, since anyone could pile them up.
- Found on the way: shots were also called `speed`, so the engine pushed every shot to the right as well.
- Tests: the art (every troop of both teams in its three poses, cups, lunchboxes, cards); the board (`scores.test.ts`: in a room only, wins only, added up). 4 sabotage cases, all caught.
- **Next:** play it! Publish with the Python check box ticked; Find me a match pairs students.

## Tabletop Siege, phase 2: two players (2026-11-09, waiting for review)
- **Find me a match** (the teacher's ask, beside room codes): a new button in the lobby of a one-against-one game. The server puts you in with someone already waiting, or makes a room for you to wait in; a room whose waiter left isn't handed out. Rooms of a two-player game hold two (`netPlayers` 2, as Undertow's hold 25).
- **In a room:** each waits on the title for the other (named when they arrive), then both go to the desk. The room's host runs the battle; the other player's game shows it mirrored, so each sees themselves blue on the left. The other player's cards go privately to the host, which plays them only if they may be played (energy, the right half), as it does its own. The computer stays out of rooms; it's Play the computer, or Play alone in the lobby, for the odd one out.
- **Rematch** when both press Play again ("They want a rematch!"); if the other has left, "Find someone new".
- **Away for a Python question:** the match holds still for both ("Your opponent is away… The match is held."), and carries on when they're back; gone two and a half minutes, the one still here wins.
- Tests: 9 more in `siege.test.ts`, two real games in a room side by side (waiting and going to the desk together, the mirrored desk, the other player's cards, refused plays, crowns and winner both ways round, rematch, held while away and the forfeit, a big battle still fitting what a game may send); 7 server checks for matching (and an old database gaining the column); a browser test with two signed-in players pressing Find me a match and playing a card each. 14 sabotage cases, all caught.
- **Next (phase 3):** the teacher's Gemini pictures (prompts in `showcase/siege/PROMPTS.md`), sound and polish, wins on the school board, publishing.

## Tabletop Siege, phase 1: a match against the computer (2026-11-09, waiting for review)
- **The next multiplayer showcase** (the teacher's pick, an original lane battle): two desks pushed together, a ruler across the gap in each lane, two pencil-cup towers and a lunchbox keep a side. Drag a card onto your half (or click it, or press 1 to 4, then click); after a moment's wind-up the troops are there and march on their own.
- **The same 8 cards for everyone** (the teacher's choice): Toy Soldiers (3 at once), Wind-up Knight (tough; slows as it unwinds), Paper Plane (flies; towers only), Band Archer (shoots, even planes), Eraser Golem (huge, slow, buildings only), Block Wall (draws attackers, crumbles), Marble (rolls down the desk, bowling each troop over once), Glue Puddle (slows the other side's troops). Energy fills to 10; a hand of 4 and the next card shown.
- **Winning:** three minutes; a fallen tower is a crown, the keep is all three and the match. Level at the end: a minute of overtime at double energy, then the stronger towers. The keep sleeps until it's hit or a tower falls.
- **The computer** (`Cpu`) defends what crosses the gap (archers for planes, a marble down a crowd, a knight or soldiers in front) and saves up to push down a lane, with a little hesitation.
- Python questions wait for the end of a match.
- **Built from objects**: Unit and its five kinds, Building/Tower/Keep/Wall, Shot, Marble, Glue, Deploy, Arena, Hand, Hud, Cpu, Title; every number in `game/_1rules.py`.
- Stand-in pictures drawn by the game; the Gemini prompts are in `showcase/siege/PROMPTS.md` (8 pictures).
- Found on the way: a troop's `self.speed` is the engine's own movement, so troops kept walking while they fought (now `pace`; CLAUDE.md warns of the engine's names).
- Tests: 16 in `siege.test.ts` (cards and energy, where cards may go, the ruler crossing, towers, planes, golems, marbles, glue, walls, the keep, overtime, questions, the computer defending, and the computer against itself for a whole match). 17 sabotage cases (runner `SIEGE`), all caught.
- **Next (phase 2):** two players: a room code or "Find me a match", the host's game runs the battle, the other's cards go to it privately; the computer for the odd one out; rematches.

## Undertow, phase 4: the teacher's pictures (2026-11-09, waiting for review)
- **All 12 Gemini pictures are in the game**, cut by `showcase/undertow/cut_sheets.py` into `art/` (107 pictures; `raw/` and `art/` both committed). The crew in all 8 suits and 6 poses (standing, two steps, working, frozen in ice, ghost), their faces on the title and in meetings, the station's floors (glowing guide lights in the corridors) and walls (portholes, lamps and pipes along them, glass where Observation looks out), each job at a real machine (the control desk, the reef tank, the pump, the lab table) with its panel picture behind the job, props in every room (the little sub in the dock, lockers and crates in Storage, plants, benches), sea creatures swimming past outside (the jellyfish and the anglerfish glow), the ocean, the title, and the meeting room behind every meeting. The Mimic shows in the result when one is sent up and at the end; a freeze bursts into ice. The slow, deep music plays from the title on.
- Gemini's crew and Mimic sheets have a line under each row; the cutter takes out thin lines only (drawings side by side can fill a row too). The ocean and title had a beige and a grey band; taken off.
- Tests: the built game has every suit's six poses and face, every machine and prop, and every wall tile solid; the old phase-2 sabotage cases were pointed at the code phase 3 rewrote. All 47 of Undertow's sabotage cases caught.
- **Next:** play it with the class. Publish it from My Games with the Python check box ticked (a showcase game); rooms hold 25.

## Undertow: rooms of 25 (2026-11-09, waiting for review)
- **Undertow's rooms hold 25; every other game's still hold 20** (the teacher's choice). A game asks in its settings (`netPlayers`); the server reads it from the published game, never from the page, and allows 2 to 25. Undertow's seats round the table widen past 16, and its meeting screen fits a fifth row of faces.
- CPU players: not wanted (the teacher's decision).
- Tests: 3 server checks (20 by default and the 21st refused, 25 for a game that asks and the 26th refused, never more than 25 or nonsense), the browser test sees 25 reach the server, and Undertow's tests fit 25 at the table and on the meeting screen. 6 sabotage cases.

## Undertow, phase 3: the round in a room (2026-11-09, waiting for review)
- **A round, from 3 players:** everyone walks the station while the class joins; the room's host (its maker) presses Enter. Each player is told **privately** whether they're crew or a **Mimic** (1 Mimic, 2 from 7 players, 3 from 13) and given five jobs; Mimics are told who the others are (red numbers). Everyone starts round the hub's table.
- **Mimics freeze crew** with F when close (every 25 s, not in the first 12). The frozen crew member becomes a **ghost**: drifts through walls, sees other ghosts (the living don't), can still do jobs, can't speak, vote, report or call. An ice block stays where they were.
- **Meetings:** E beside an ice block reports it; the beacon in the middle of the hub's table calls one (once a round each). Everyone goes to the table; the meeting screen shows everyone's face and number, **preset phrases** ("I saw #4 in Reef Lab", "#2 is suspicious"…: click a player and a room, then a phrase) and the vote. A minute to talk and vote; not voting is skipping; a tie or more skips sends nobody up. Whoever has the most votes is "sent up to the surface", and everyone learns whether they were a Mimic.
- **Who wins:** the crew, when every Mimic is sent up or every crew job is done (ghosts' jobs count, a Mimic's pretend jobs don't); the Mimics, when there are as many of them as crew. Then the Mimics are revealed and the room goes back to waiting.
- **Nobody can cheat from the traffic:** freezes, reports, calls, votes and job counts go privately to the host's game, which checks each against where everyone really is (distance, cooldown, role, once each). The public state never names a role until the end. A student could still read the host's own game with browser tools, so the teacher can host.
- **The host can leave** (or be answering a question): the next player's game carries on from its copy of the round, and every player re-tells it their role. A player who reloads is told their role again; one gone 90 s has left the round.
- Questions wait during jobs, meetings and results (`question_ok`).
- Tests: 25 in `undertow.test.ts`, 13 of them a room of real games side by side, passed each other's messages as the server does; and one browser test with three players through the real server. 25 more sabotage cases, all caught.
- **The teacher's Gemini pictures are in** `showcase/undertow/raw/` (01–12, one per prompt, all matching); they go in in phase 4.

## Undertow, phase 2: the station, alone (2026-11-09, waiting for review)
- **The station** (`showcase/undertow/game/_1station.py`, built by `showcase/undertow/build.py`): eight rooms (Meeting Hub, Control, Reef Lab, Pump Room, Observation, Med Bay, Sub Dock, Storage) joined by corridors, 60 × 40 tiles of 32 pixels. One file says where everything is; the build paints it and the tests walk it.
- **Dark, with your lamp:** the station is nearly black but for a dim light in each room and the lamp you carry, so you see only what's near you (the point of an impostor game). Walls stop your feet, so your helmet can pass in front of a wall above you.
- **Pick a suit** on the title (8, kept for next time), then dive. **Five jobs a game**, listed with their rooms; your panels glow until done, then go green.
- **Four mini-games**, each a few seconds, by mouse, touch or keys: Fix the wires (join each to its colour), Sort the crystals (into trays by colour), Set the pressure (hold the valve in the green; too far blows it off), Take a body scan (hold still). A wrong pick buzzes. Esc walks away and keeps nothing. While a job's open you stand still and Python questions wait (`question_ok`).
- **Stand-in pictures** drawn by the build; the Gemini ones (PROMPTS.md) replace them in phase 4.
- Tests: 12 in `undertow.test.ts` (the map's reachability, walls, the lamp, the suit, each job solved with the keys as a player would, wrong picks, Esc, all five done). 14 sabotage cases (runner `UND`), all caught.
- **Next (phase 3):** the room game: the host deals roles privately (`net_tell`), Mimics freeze crew, a frozen player reports or the beacon calls a meeting, votes with preset phrases, ghosts, and who wins.

## Undertow, phase 1: private messages and a host, for an impostor game (2026-11-09, waiting for review)
- **The next multiplayer showcase** (the teacher's idea, an original hidden-impostor game): **Undertow**, a research station on the sea floor; the impostors are Mimics, who freeze crew (never anything violent); meetings use preset phrases; jobs are quick mini-games. The teacher's decisions and my plan are in memory; Gemini prompts in `showcase/undertow/PROMPTS.md` (12 pictures, the teacher's to make).
- **Two engine pieces any multiplayer game can use:** `net_tell(number, message)`, a message only that player receives (the server keeps who it's for and hands it to them alone, so a secret role can't be read from anyone else's traffic, browser tools or not); and `net_host()`, the number of the game in charge (the lowest number in the room and not away: the maker, while they're there; if they leave or are answering a question, the next), so every game agrees who deals roles and counts votes. Both in the docs, blocks and sheets. Received messages have `.private`.
- **Honest limit:** the host's own game knows the roles, so a student hosting could peek with browser tools; the teacher can host.
- Tests: 16 server checks (private delivery, nobody else, not back to the sender, its shape, the host and how it passes on, both ways of syncing), 3 in `net.test.ts`, and the browser test sends private messages both ways between a WebSocket player and a polling one. 7 sabotage cases.
- **Next (phase 2):** the station itself, one player: the map, moving about in the dark with a light, and the mini-game jobs, with stand-in pictures until the Gemini ones come.

## Multiplayer for every game: smoothing in the engine, and WebSockets that come back (2026-11-09, waiting for review)
- **Smoothing is now the engine's**, not Snowcap Scramble's: every player from `net_players()` has `draw_x` and `draw_y`, where to draw them, carried on at the speed they send (`vx`, `vy`, and `ay` for gravity) between words for up to a fifth of a second and gliding onto each new one. A new multiplayer game, a student's included, is fluid by drawing others there. Snowcap's Ghost now uses it (its own copy is gone), and sends its gravity in the air.
- **A dropped WebSocket comes back by itself**: a Render restart or a network blip used to leave a room polling (choppier) until a reload. The page polls at once, then tries a new WebSocket after 5 s, then 10, 20, up to 30 s between tries, and stops polling when one opens.
- Tests: two in `net.test.ts` (draw_x/draw_y carry on, stop, glide, gravity; None without a position), the browser test drops a WebSocket and sees the page poll, come back by itself, stop polling and still see the other player. 6 sabotage cases; the Ghost's 3 moved to the engine. Snowcap Scramble needs importing and publishing again (its Ghost changed).

## Multiplayer, step 2: live rooms over WebSockets, inside GameIDE's own server (2026-11-08, waiting for review)
- **Others still looked a little choppy, and the teacher was worried about 20 kids.** Instead of a second Render service (the teacher's choice), GameIDE's own server now runs as one process with many threads, keeps rooms in memory, and each page holds a WebSocket: an update goes up at most every 50 ms, and the others' come the moment they change. No database work per update; the database gets each player's state every 3 s, for joining and reloads.
- **Measured locally with the real Start Command** (`tools/rooms_load.py`, 20 pretend players each sending 20 updates a second): about 30 ms for one player's move to reach the others (56 ms at worst), about 18 updates a second each, and 3–5% of one core; two rooms of 20 at once, the same, peaking at 15% while everyone joins. Making each player's part of the message once per change, and capping sends at 20 a second, cut the first try's 12% to that.
- **Polling stays** as the fallback, for a network that blocks WebSockets (or `?nows`): a polling player and a WebSocket player share one room. Until the Start Command is changed, everything works exactly as before (rooms in the database, pages polling).
- **The teacher's one step:** in Render, GameIDE's service, Settings → Start Command: `cd backend && GAMEIDE_ONE_PROCESS=1 gunicorn app:app --workers 1 --threads 64 --timeout 120` (also in render.yaml).
- Tests: 20 "live rooms" server checks (everything rooms do, from memory, after a restart too), the browser tests now run the server as one process with WebSockets, and a new one has a WebSocket player and a polling player in one room. 7 sabotage cases, and all 13 earlier page cases still caught over WebSockets.

## Multiplayer, step 1: smoother other players, and a ping readout (2026-11-08, waiting for review)
- **Others moved in jerks, a step behind.** Each game now also sends its speed and a step count; between words, a Ghost carries on as its player was going (their speed, gravity in the air) for up to a fifth of a second, then waits, and glides onto each new word. Most online games do this; it hides much of the delay without anything new on the server.
- **The room bar shows the ping**: how long a word to the room takes, there and back, smoothed. On Render, with a class, it will say how slow the room really is.
- Snowcap Scramble needs importing and publishing again. The server's load per player is unchanged: step 2 (a room server of its own, over WebSockets) is what takes that off the database, and is waiting on the teacher.

## Snowcap Scramble: snowballs really knock the other player now (2026-11-08, waiting for review)
- **The teacher saw snowballs hit, but the other player never moved.** The thrower's game showed the hit; the other player's game, which decides hits on them, heard of the throw a moment late (a quarter of a second, say) and jumped the snowball forward to where it would be by now, without looking at what it passed. Anyone 50 to 150 pixels away, which is most of the time, was skipped. It now flies the late part a step at a time through the same code as any snowball (`fly` in the room script), so a ball that would have hit them does.
- **X threw over people's heads**: it arced up, so it missed anyone between about 50 and 200 pixels away. It's nearly level now and hits from close up to about 220 pixels. The target is the whole climber, boots to hat.
- **You can see a hit land**: stars on the ghost you hit, and the player hit has stars in everyone's game. The shove is a little firmer (still "slightly").
- Tests: three more in `climber.test.ts` (a ball arriving 0.1, 0.25 and 0.4 s late still hits; X hits at 30 to 200 px with stars on the ghost; a hit's stars reach everyone). 4 new sabotage cases, 3 moved with the code. The game needs importing and publishing again.

## Only playing counts toward the next question (2026-11-08, waiting for review)
- **The teacher's choice:** a question no longer comes just because time has passed, which brought questions to someone waiting on a menu. The clock now counts only time spent playing: the game running and on show, and a key, click, touch or gamepad used in the last 30 seconds (pressing Play and answering a question count). Idle on a menu, paused, or walked away, the clock stops, and carries on from where it was. It works for every game, with no change inside them.
- **The server still decides:** the page sends its playing seconds every few seconds (`/check/tick`), and the server never credits more than has really passed or half a minute at once. A page changed with the browser's tools could stop sending them and put questions off, as it could already unfreeze itself; the report shows who plays without answering. The teacher's setting is now "Minutes of play between questions". Databases gain two columns (`play_left`, `ticked_at`) by themselves.
- Tests: 7 new server checks (time alone moves nothing, playing does, capped by real time and half a minute, a number, played out it's due, an old database gains the columns), the browser test now leaves the game alone and gets no question, then presses keys and gets one. 6 sabotage cases. Updating the older ones found eight whose code had moved (some since yesterday's guest change) and one flaky one: a partly-right-counts bug could derail the random questions before its check ran; the check now comes first.

## Rooms are anyone's, not a class's (2026-11-08, waiting for review)
- **The teacher's decision:** they use GameIDE for formative assessment across all their classes, not only GameIDE ones, so a multiplayer room isn't tied to a class any more. Anyone signed in, with any email, can make a room in a game, and anyone signed in can join any room of that game with its code. The lobby has no class picker. Signing in is still needed (the room shows names, which come from accounts); a guest can still play alone. Found when the teacher's second account, not on that class's roster, was told the room didn't exist.
- What that means: anyone who has a code can join, and sees the players' first names (teachers' last names).
- Tests: server checks for anyone making and joining (another class, a PyIDE class, no class), a wrong code refused; the browser test's other-class student now tries a wrong code. Two sabotage cases for the new rule; two old class ones retired. Rerunning all twenty room cases found one that had gone weak since leaving began to change the token; it now points at the check that still sees it.

## Guests play showcase games; Publish waits for every picture (2026-11-07, waiting for review)
- **Anyone can play a showcase game without signing in** (the teacher's choice), and still gets the Python questions. A guest's timing, strikes and lockout are kept in their session cookie, which the server signs, so it can't be edited, only cleared (which starts their clock again: the price of no account). Their questions come from the bank of the teacher who published the game. No XP, and they're not on the report. Signed-in students are as before. Class-only games still need signing in, and making a multiplayer room still needs a class (a guest can play Snowcap Scramble alone).
- **Publish now refuses a game whose pictures, sounds or fonts haven't all reached the server**, saying how many, instead of quietly publishing it without them. That's the likeliest way a published game ends up missing graphics.
- Tests: 12 new server checks (guests: the questions, no early question, the same question after a reload, a lockout that a reload doesn't undo, another guest unaffected, no report rows, no XP; Publish refusing a half-uploaded game), the browser test now plays a showcase game as a guest and gets a question. 5 sabotage cases, all caught; two old ones retired with the sign-in rule.

## Fair moments in the other showcase games; Snowcap Scramble's icon (2026-11-07, waiting for review)
- **The teacher's ask: players get frustrated when a question lands at a bad time.** Eight showcase games now say when a question is fair (`question_ok`), and say one's coming:
  - Zoomtown Cup: never mid-race (the countdown, after the finish and every screen between are fine). "Python question after this race".
  - Ridgeline Rally: never while driving, unless the car is standing still on all its wheels (a stage can be long). "Python question when you stop".
  - Greenside: never mid-swing or while the ball rolls. Under the Lights: never during a live play. Moonshot: never from the windup to the end of the play. Jelly Jailbreak: never while a shot flies or the sling's pulled back. Fort Bramble: between waves. Thornwood: standing on the ground, not attacking or knocked back.
  - Hollowmere, the mystery and Greymire are turn-based or slow: any moment is fine, unchanged.
- **The longest a question waits is now 2 minutes** (was 15 s), long enough for a race to finish, and the server says it (`pycheck.FAIR_WAIT`, sent at start). The tests set 15 s.
- **Snowcap Scramble has an icon** for My Games and Explore: the red-jacket climber's face.
- **New zips to import and publish again (Showcase box ticked):** Zoomtown Cup `kart/out/Kart-patched.zip`, Under the Lights `football/out/Football-export-patched.zip`, Moonshot `baseball/out/Moonshot-export-patched.zip`, Thornwood `out/Thornwood-patched.zip` (all patched into zips that have the art), Greenside `golf/out/Golf.zip`, Fort Bramble `towers/out/Towers.zip`, Jelly Jailbreak `smash/out/Smash.zip`, Snowcap Scramble `climber/out/Climber.zip`. Ridgeline Rally: `hillclimb/out/export/Ridgeline-Rally-patched.zip`, the teacher's export with the new code. (It turned out never to have had Gemini pictures: the export's 25 pictures are the build's own drawings, byte for byte, so it can be rebuilt here any time.)
- **Zoomtown Cup's art is no longer in ~/Downloads either.** `Kart.zip` (with it) is backed up as `Kart-gemini-backup.zip`; don't run Zoomtown's sabotage runner (`KT`), which rebuilds it with stand-ins.
- Tests: `src/showcase/questions.test.ts` (8, one per game). Sabotage cases for the four that can be rebuilt; the four that can't (Zoomtown Cup, Under the Lights, Moonshot, Thornwood) watched by hand, patching a broken copy into their zip: all caught.
- **Fixed an old flaky check**: "no answer in it" failed now and then. The question is random, and a matching question's options (which it shows, rightly) contain the test's word "secret". It now looks for the answer itself. Watched to fail.

## Questions wait for a fair moment (2026-11-07, waiting for review)
- **The teacher's ask: a showcase game's Python question shouldn't land mid-jump.** Two new functions any game can use: `question_ok(yes)`, called every step to say whether stopping now is fair, and `question_waiting()`, so the game can say one's coming. When a question is due, the page fetches it, waits for the game to say yes, then freezes the game. **At most 15 seconds**, then it's asked anyway, so no game can put questions off for ever (the tech director's requirement stands). A game that never calls it is asked at once, as before. The questions are the same: the server's, from the teacher's Python Check list, with the same timing, strikes and XP.
- **Snowcap Scramble** says yes only while you're standing on something and not knocked dizzy, and shows "Question coming: land somewhere safe!" while one waits.
- Tests: `python/question.test.ts`, one more in `climber.test.ts`, and a browser test against the real server: a showcase game saying "not now" gets no question though one's due, gets it the moment it says yes, and gets one anyway after 15 seconds of "not now". 7 sabotage cases, all caught.
- **The other showcase games don't use it yet**; each needs its own fair moment (Greenside between shots, Zoomtown Cup between races, and so on).

## Snowcap Scramble, phase 3: climbing with your class (2026-11-06, waiting for review)
- **Published, the game asks for a room first** (phase 1's lobby): make one for your class, or type its code. In the editor there's never a room, and it plays alone as before.
- **The others are see-through Ghosts**, in the picture each picked, posed and facing as they are, gliding to where their game last said they were. **Everyone has a number over their head**, you included, each number its own colour, since pictures can repeat.
- **Snowballs fly in every game**: a throw is shouted to the room, and each game flies it from where it was thrown, caught up for how long ago that was. **Only your own game decides whether you were hit**, so no two computers argue: a hit is a shove the way it was going, a little hop and stars round your head, "only slightly" as asked. Your own snowballs never hit you; they burst on the others.
- **The room's board**, top right: the code, how many are here, and everyone's best since joining, highest first, you in yellow. It stays as long as the room does: no end, no winner. Everyone is on the height bar in their colour, and someone out of sight has an arrow at the screen's edge with their number.
- **Away**: paused (P), answering a Python check question, or the tab hidden, you vanish from everyone's game and nothing reaches you.
- **Also, from the teacher's play:** cracked ledges and floating ice blocks are a little slippery (between rock and ice); the wind now really pushes, fully in the air and less the better your footing.
- Tests: 9 more in `climber.test.ts` (31 in all), a browser test where two students in two browsers climb the published game together, see each other, one knocks the other with a clicked snowball and a question hides him. 14 sabotage cases for this phase, all caught.
- **Not tried yet:** a real class of 20 on Render, and phones. Publish it with the Showcase box ticked for the questions.

## Snowcap Scramble, phase 2: the climb, one player, with the teacher's Gemini art (2026-11-06, waiting for review)
- **The twelfth showcase game** (`showcase/climber/`, built by `build.py` into `out/Climber.zip`; Import it from the front page). Pick one of eight climbers on the title, then climb an icy mountain from base camp as high as you can. Arrows run, Up or Space jumps (hold for higher), X throws a snowball (a click throws at the pointer), P pauses. Your best height is kept, and it goes to the school's board in metres.
- **The mountain is made from a seed**, so it's the same for everyone, every time; only the part near the camera exists. It gets harder in bands, each named as you reach it: Base Camp, Pine Slopes, The Icefall (10 m+, cracked ledges), Windy Ridge (150 m+, gusts and swinging planks), Aurora Heights (300 m+, floating ice blocks, night sky) and The Endless Peaks (500 m+). Ice is slippery; cracked ledges break under you and come back; planks carry you. A fall goes until it lands on something, all the way to base camp if nothing's below, as asked. The sky goes from morning to sunset to the northern lights as you climb, with more snow higher up.
- **Every ledge on the way up can be reached**: the generator checks each against the jump's own numbers, with some to spare, and a bot climbs 150 m in the tests using only the keys. Run with `FAR=1`, it gets to 300 m; above that it misses the swinging planks' timing, which a person manages.
- **Built on objects**: Ledge and its five kinds, Climber and Player, Mountain (makes and removes ledges near the camera, draws the sky), Walls, Decor, Bird, Snowball, Splat, Hud, Title. One-way landing is in Player's own code, readable.
- **The art**: the 12 Gemini pictures came back in prompt order, on a darker pink than asked, which `cut_sheets.py` keys out. It also removes the shadow line Gemini drew under each climber, and makes the cliff wall repeat top to bottom, which Gemini's didn't. The originals are in `raw/` and the cut pictures in `art/`, to be committed so they can't be lost. Type is Ubuntu Bold (its licence is in `fonts/`).
- Tests: `src/showcase/climber.test.ts` (15, plus the opt-in bot run), and the board in `scores.test.ts`. 21 sabotage cases with a new `CLIMB` runner. Two missed at first, because the tests were weak: a snowball hit the wall before any ledge, and "no wind at the bottom" was checked between gusts. Both fixed and caught. Looked at in Chromium; not tried on a phone yet.
- **After the teacher's first play (2026-11-06):** each part of the mountain is named once, the first time your best gets there, so a fall and the climb back no longer repeat them; Pine Slopes now starts at 25 m and The Icefall at 75 m. The mountain is five screens wide (3200 px), with the camera at the same zoom following you sideways, and four routes up side by side, each checked climbable, so players can be out of each other's sight. It's harder, as asked: bigger steps and longer gaps from the start, narrower ledges sooner, cracked ledges from about 15 m, swinging planks from about 200 m, blocks from about 135 m, fewer spare ledges, and the hardest from 300 m. The bot climbs it to 150 m in the tests (in stages), and to about 177 m in the opt-in run, where planks in the wind beat its timing.
- **Fixed, everywhere:** leaving the editor (or a play page) left the game's music playing until a reload, because sound plays on the page and only the game's worker was stopped. `GameHost.dispose` now silences it and lets the audio go. A browser test and a sabotage case hold it.
- **After the teacher's second play (2026-11-06):** the snow now goes the whole way across the foot of the mountain (a strip that repeats, with the camp fading into it), not just under the camp. Running now alternates two strides: Gemini's two running frames were nearly the same picture, so the build makes the second by flipping the first one's legs. Ledges never sit on top of each other any more: two that overlap across are at least 90 px apart up and down, room for a climber between, checked against every ledge near it; three in 1500 m are squeezed in where a route had no room, and the tests hold that number down. Cracked ledges are no longer slippery as well: breaking was enough. The mountain is the same every game, on purpose (a seed), so a room climbs one mountain. The bot climbs it to 300 m with the keys.
- Hollowmere's "causeway" test fails now and then when run on its own or among all the suites: a random battle starts on the walk. Not this work; noted to look at.
- **Not in yet (phase 3):** other players. Next are the room lobby on the play page, the others as see-through climbers with their number over their head, snowball hits that knock them a little, everyone's height on the side bar, and away during a question.

## Multiplayer rooms, phase 1 of the climber: the server and the plumbing (2026-11-06, waiting for review)
- **A published game can have a room for a class**: a student presses Make a room and gets a 4-letter code (no vowels, so no code spells a word), and classmates type it to join. Only people in the class the room is for can join: its students and its teacher. A code from another class gets the same answer as a wrong code. Up to 20 players, each with a number from 1 to 20 for the game to show over their head; leaving frees the number. Play alone is always there. A game whose code never uses `net_` has its ordinary Play button.
- **Seven new functions in a Multiplayer category** (docs, blocks, sheets): `net_room()`, `net_me()`, `net_players()`, `net_send(dict)`, `net_shout(message)`, `net_messages()`, `net_away()`. Outside a room, which includes the editor, they quietly do nothing, so a game can be built and tested alone.
- **Away**, as the teacher asked: during a Python check question, with the tab hidden, or after the game calls `net_away()`, a player is invisible to everyone and nothing reaches them. Messages sent meanwhile are dropped, not saved for later.
- **No websockets.** Each page sends its state and gets everyone else's about 5 times a second; the server keeps it in three new `gameide_net_` tables, because gunicorn's two workers share no memory. A sync costs about 0.7 ms of server time, measured with 20 players, so a full room is about 100 small requests a second. The server sets the rate, so it can be slowed for everyone without a new build. Syncing doesn't count as XP working time.
- **Rejoining:** the room keeps each player's last state, so after a reload `net_me()` has it back (a best height, say). A second tab takes over from the first. Idle rooms are deleted after half an hour, and unpublishing deletes a game's rooms.
- Tests: 39 server checks (leak checks: no emails, last names or tokens in what goes out), 9 in `python/net.test.ts`, 2 browser tests with three real players (one in another class), held for a question and let go. 31 sabotage cases.
- **Limits:** like high scores, what a game sends comes from the student's browser and can be faked with browser tools; nothing touches a grade. Not tried on a phone yet. Not tried on Render's real Postgres yet.
- **Next (phase 2):** the climber itself, one player, on a tower made from a seed. Then phase 3: snowballs, numbers over heads and the room's board, with the teacher's Gemini art.

## Camera orders in Create work; 13. Cutscenes (2026-11-04, waiting for review)
- **Fixed: `camera_follow`, `camera_set`, `camera_zoom` and `camera_shake` in a Create event did nothing.** The engine sets up a new room's camera after Python's frame, and that wiped them with no error. While a room starts they now wait and go with the frame's commands, like effects. This also makes the Scrolling Camera lesson's glide and zoom actually happen, which no check had noticed. No showcase game gave a camera order in Create.
- **13. Cutscenes**, on the cave game from where Strike and Interact leaves it: talking, walking, walking together, showing what's ahead, a fade and a shake, `scene_do`, and playing only the first time, because a room restart runs Create again. Walked step by step in `series.test.ts`, which also plays the finished scene through, skips it, and restarts the room.

## Alarms: a lesson, and a proper docs entry (2026-11-04, waiting for review)
- The teacher couldn't find how alarms work in the docs: they had one line. **Alarms**, on Getting Started right after Collect the Coins: something that happens once, something that repeats, the mistake of setting one in Step, each instance's own timers, and reading and cancelling one. Three questions. `alarm` in the docs now says all of that too. Walked step by step in `alarms.test.ts`, which also pins what the lesson claims against the engine.

## Cutscenes (2026-11-04, waiting for review)
- **`scene_` calls line up steps that play in order while the game holds still**: `scene_move` (animates as it goes; `wait=False` for two at once), `scene_wait`, `scene_say`, `scene_ask`, `scene_camera`, `scene_zoom`, `scene_fade`, `scene_shake`, `scene_sound`, `scene_do` (your own function), `scene_room`, plus `scene_playing()` and `scene_skip()`. A new Cutscenes category in the docs, blocks and sheets. Esc or a Skip button in the corner skips, by mouse or by a tap on a phone, and a skipped scene ends exactly where a watched one would.
- Tests: `python/scene.test.ts` and a browser test.

## 7. School Leaderboard: a lesson on high_score (2026-11-04, waiting for review)
- Right after 6. End Screen, on the Game Elements 2 shelf, from where that lesson leaves the game: send the final score, say what it counts, publish and find yourself on the board, then lowest-wins and times. Two questions. Walked step by step in `series.test.ts`, which also plays the finished game to the end and reads what reached the board. The publishing step has no check: a check can't publish.

## High score boards on every showcase game (2026-11-04, waiting for review)
- **Every game now reports:** Fort Bramble (lives and gold, each level's best added up), Ridgeline Rally (best distance on each stage added up), Moonshot (most Derby home runs), Under the Lights (points in a season, the final too), Greenside (strokes in a one-player round, lowest wins), Zoomtown Cup (all four tracks' best times added up, once there are four, lowest wins), Thornwood (coins when you finish), Greymire (endings found), the mystery (time to finish, lowest wins, a new clock that only runs while playing and saves with the game).
- **Boards can rank lowest first and show a clock**: `settings.scoreboard`, set in Game settings. The server reads it from the published game, never the page.
- **Mistake on 2026-11-04:** rebuilding to see what still builds overwrote `out/` for the mystery, football and baseball with stand-in pictures, because the teacher's art is no longer in `~/Downloads`. Those zips aren't in git and couldn't be restored. The site and the games in accounts weren't touched. Until the art turns up or those games are exported from GameIDE, those three can't be made with real pictures here.
- `showcase/patch_zip.py` puts new code into a zip that holds the pictures, without touching them. Greymire and Thornwood have `-patched` zips this way.
- Tests: `src/showcase/scores.test.ts` (15), server checks and a browser test for lowest-first and the clock. Sabotage cases for each; Greymire's and Thornwood's were watched by hand, patching a broken source, as their runners need the art.
- **Each game must be imported and published again** to get a board, Showcase box ticked.

## School high scores on the play page (2026-11-03, waiting for review)
- **A published game can have a board of its school's best** either side of it: the top ten on the left, your best and the next ten on the right, gone in full screen. A new catalog function, `high_score(n)`, puts a score on it from any game, typed, blocks or sheet; a game that never calls it has no boards, and it does nothing in the editor or an export.
- **Who sees what:** students at the same email domain see each other, first names only, never an email. Signed out sees no names. A personal address (Gmail and the like) has no school and sees no scores. Teachers and admins are on their school's board too, by last name, at the teacher's request (2026-11-04).
- Only Jelly Jailbreak calls it so far: your best on each level, added up. The other showcase games need a decision each, and Greenside and Zoomtown Cup score lowest-is-best, which this doesn't do.
- Tests: 21 server checks in `test_server.py`, 2 browser tests with students from two schools, 16 sabotage cases. One first missed: the teacher in the students-only check was at another school, so the domain rule hid them anyway. Fixed.
- **Limits:** a score comes from the student's browser, so someone with browser tools could fake one; nothing touches a grade. A score earned in the last 2 seconds before closing the tab may not arrive. Published games need publishing again to get a new version of their code.

## Jelly Jailbreak: nine more levels (2026-11-03, waiting for review)
- The teacher found the first nine easy, so 10 to 18 are harder, in two new lands (snow and dusk): stone bunkers, a row of dominoes, heavy balls to knock off shelves onto jars, metal walls to lob over, and a crate chain with a gap in it. The title now holds 18 cards.
- **Difficulty was measured**, by a bot with sloppy aim playing each level 120 times: First Fling is won 100% of the time, Handle With Care 87%, the new ones about 10 to 45%. Each par comes from those runs.
- The plain bot can't win these, so each has a recorded winning run at par in `smash.test.ts`, which pins that three stars are possible. Physics is deterministic, so a run replays exactly, but changing a level or a rule can break one.

## Jelly Jailbreak: the tenth showcase game, a crate smasher (2026-11-03, waiting for review)
- **Fling things at wobbly towers to free jellies from jars** (`showcase/smash/`, built by `build.py` into `out/Smash.zip`; Import it from the front page). Nine levels on one screen each, in three lands, opening one at a time, with up to three stars for using few shots. Press anywhere, pull back and let go, with dots showing the start of the flight. Four shots: Rock, Cannonball (heavy, keeps going through what it breaks), Bomb (click in the air to set off, or it goes off after landing) and Trio (click in the air to split into three). Wood, glass, stone and metal break at different strengths and show their cracks; crates go bang and set each other off; shelves never move; a jar breaks when it's hit hard or falls far, and its jelly hops home to the sling.
- **The first showcase game on the engine's physics, and built on objects three levels deep**: `Thing` > `Block` > `Wood` > `WoodLong`, where a shape object has no code at all, only a picture and a parent. `Shot` and `Ground` are `Thing`s too. Each level is a real room of placed instances. How hard a bump is comes from how fast two things were closing the step before they touched, shared by weight, so the ground and a heavy block do more harm.
- Levels are numbers (`game/_1levels.py`). A block inside another, one with nothing holding it up, no jars, an unknown shot or an impossible par stops the build. That check caught jars too wide for the huts in the first draft. It only checks each block's own middle, so a stack can pass and still topple; the "stands still" test catches those.
- All art is Kenney's Physics Assets (CC0, from OpenGameArt), in `art/` with his licence; the sling is drawn by the build. No music yet.
- Tests: `src/showcase/smash.test.ts` (42): every level stands still for 15 seconds untouched, a bot wins every level with three stars using real drags, then each rule. 70 sabotage cases with a new `SM` runner. Four first missed: two cancelled each other out, one test's shot never landed, and one was refused by the build so the test ran on the old game; all fixed and rerun. Playing found two real bugs: a shot lobbed over the top of the screen vanished, and a shot pulled into the ground lit a bomb's fuse on the sling. Played with a real mouse in Chromium; not tried on a phone.
- **Balance was set against the bot**, not a person: each par is what the bot managed. Costs 0.18 ms of a step on the biggest level, measured headless.

## The Python check on showcase games (2026-11-03, waiting for review)
- **Asked for because the tech director won't allow unrestricted play without an educational part.** A teacher ticks **Showcase game** when publishing: that game is signed-in only and play only, and every few minutes it freezes and asks a question. Right pays XP and goes on. Wrong shows the answer (and an `explain:` line if written) and asks another. Too many wrong in a row and they're out for a while, reload or not. Tutorials and students' own games are unchanged.
- **The Python Check page** (#/python-check, teachers): upload a markdown file or edit in the box, in every self-marked question kind including `python predict` blocks and `type: predict`. Long answers and html predict blocks are refused in words; one problem refuses the whole file. Minutes between questions, wrong answers before they're out and minutes out are each teacher's to set (defaults 5, 3, 2). A report shows each student's answers.
- `python predict` blocks run in the teacher's own browser at upload. My first version ran them on the server; that was blocked as a way of running code on the server, and rightly.
- Tests: `test_server.py` (leak checks for every kind, the clock, strikes, lockouts, settings, whose bank), `src/pycheck/bank.test.ts`, `e2e/pycheck.spec.ts` (a real game held and released, with sound stopped). 53 sabotage cases. Misses along the way were weak tests or a sabotage with no effect, all fixed. The full browser suite, under load, found a real bug: a slow page wiped what had been typed into the box. Fixed and pinned.
- **Limits:** a student with browser tools could unfreeze their own page (the report shows play without answers); exported games have no server, so no check. Games already published stay open until published again with the tick.

## Gem Guard: a "Now You Can Make" tower defense tutorial (2026-11-03, waiting for review)
- `public/tutorials/make-gem-guard.md`, placed right after 8. Button Click and Tap (`after: el3-button`), the last lesson it needs: spawning, shots, explosions, parents and clickable objects all come before it. Eleven steps from an empty game: a road from a list of corners (a script, so changing it moves the road and the enemies), a walking Enemy, a Gate, a Tower and its Shot, the gem, gold and lives, Spots you click to build on, two new enemies as children in a few lines each, upgrades, and winning and losing. A simpler cousin of Fort Bramble.
- Walked step by step in `makes.test.ts`, which also plays the finished game with the mouse: built towers and upgrades hold the gem, one lone tower doesn't, and R starts over. 12 sabotage cases, all caught. A look at the finished game found what no check had: the starter sprites' origins are their middles, so the first draft's offsets drew the road off its enemies and built towers on a spot's corner. Fixed, with checks for both.

## Fort Bramble: the ninth showcase game, a tower defense (2026-11-03, waiting for review)
- **Stop a toy army reaching your fort** (`showcase/towers/`, built by `build.py` into `out/Towers.zip`; Import it from the front page). Three levels (Clover Meadow, Dusty Pass, Stonewall Ridge), opening one at a time, with up to three stars kept for each. Four towers, each upgradable twice or sold for 70% of what went in: the Gunner, the Cannon (bursts, ground only), the Rocket (chases, long reach) and the Freezer (slows, ground only). Six enemies: Scout, Soldier, Tank, Heavy, Plane (flies straight to the fort) and Boss. Waves are sent when you say, and sending one early pays extra. Played by mouse or touch.
- **Built object-first, on the engine's own features**: `Tower`, `Enemy`, `Shot`, `Decor` and `Button` are parents, and a new tower or enemy is a child with its numbers. Each level is a real room: the road is an autotiled tile layer, and the Gate, Fort, decorations and buttons are placed instances. Buttons use real Mouse events. All art is Kenney's Tower Defense pack (CC0), in the repo; the build composes the tanks and paints the road pieces, Fort, Gate and panels.
- Levels are numbers (`game/_1levels.py`): the build places everything from them, enemies walk them, and a road that bends, crosses itself or leaves the field, decoration on the road, or a wave naming an unknown enemy stops the build.
- Tests: `src/showcase/towers.test.ts` (16): a bot plays each level with the mouse and wins, no towers loses, then each rule. 52 sabotage cases with a new `TD` runner, one first missed (nothing checked a freeze wears off), fixed and rerun. Writing the refusal test found the crossing check could never fire; fixed. Real clicks and touch taps tried in Chromium.
- **Balance was set against the bot**, not a person: it finishes level 1 with 19 of 20 lives, level 2 with 2 of 15 and level 3 with 4 of 10, so level 2 may need easing.

## Zoomtown Cup: the eighth showcase game, a kart racer; draw_floor (2026-11-02, first stage waiting for review)
- **A kart racer seen from just behind the kart** (`showcase/kart/`, built by `build.py` into `out/Kart.zip`; Import it from the front page). One track so far, Sunny Meadow: three laps against seven computer drivers, a countdown, drifting (hold Z through a corner, let go for a boost), grass that slows you, hedges that stop you, a map, a place and a lap clock, a best time kept, and the race driving itself behind the title. Touch buttons are set up but not yet tried on a phone.
- **`draw_floor` and `floor_point`**, new in the catalog: a picture laid flat and seen from just above it, drawn by a shader (`FloorMesh`, feel.ts), and where a point on it lands on screen. Any student's game can use them.
- **The art is the teacher's Gemini art** (`~/Downloads/kart/`, out of the repository), cut from three sheets by `cut_sheets.py`; every picture has a stand-in drawn by the build, so the game builds without it. The other seven racers are the red kart repainted. Gemini's sheet has no 22.5° view: views 1 and 2 are both about 45°, so a kart looks turned hard as soon as it turns at all.
- **Tracks are numbers** (`game/_1tracks.py`): the build paints the road, kerbs, grass, hedge and map from them, and `check_paint.py` reads the picture back against them. A track too near the edge, passing itself or with too sharp a bend stops the build.
- Tests: `src/showcase/kart.test.ts` (a bot drives a whole race through the keys; laps can't be cheated; grass and hedges; drifting; computer drivers; the views; the paint; the build's refusals), `drawing.test.ts`, and "the floor is drawn where floor_point says" reading pixels back in a browser. 38 sabotage cases with a new `KT` runner. Four first missed: a boost had no speed limit at all (a real bug, fixed), the bend rule had no test of its own, and two refusals were tested too loosely.
- **Then rebuilt on objects (2026-11-03), at the teacher's request**, because students read these games: `Kart` (how every kart moves) with children `PlayerKart` and `ComputerKart` (who presses its keys, in Begin Step), `Hedge` and `Tree` under `Scenery`, and `Game`, the referee and the view. The room is the track, in the track's own pixels: karts stop against hedges with `move_and_collide`, bump each other in a Collision event, and sort by `depth`. The scripts keep the track numbers and what's shared. Python costs 0.71 ms a step with about 200 hedges, the same as Ridgeline Rally. "The hedges hold all the way round" found real gaps on tight bends' outsides (hedges were laid at whole road steps, further apart than they are long); fixed. 39 sabotage cases.
- **The "Now you can make…" tutorials were checked for the same thing** and needed no change: all nine use real objects, Collision events and the engine's properties, with no hand-written classes. Crypt of Keys, Ledge Runner and Moonwell build their levels from typed maps in a `Level` object's loop rather than in the room editor; they make real instances, so that's left for the teacher to decide.
- **The whole cup (2026-11-03):** four tracks (Sunny Meadow, Cactus Canyon, Frostbite Pass where the ice slides, Starlight Speedway), item boxes with a turbo, an oil slick, a bolt and a shield (`ItemBox`, `OilSlick`, `Bolt` objects; what you get depends on your place), painted boost pads with a `BoostPad` object on each, eight racers who drive differently, a menu, a four-race cup with points and a kept result, and a time trial with three turbos and a ghost of your best run (`Ghost`). 29 playtest checks, including every track raced and every track's hedges tested, and 74 sabotage cases. Four first missed: one sabotage had no effect, and three were weak tests, all fixed and rerun.
- Tried at phone size in Chromium and in WebKit with a saved profile: imports, plays, touch buttons work. **Creating or importing a game fails silently in a private (throwaway) WebKit session**, because saving a picture to IndexedDB fails there; a normal profile is fine. Real Safari private windows weren't tried. Other tracks' hedges, trees and skies are stand-ins or the meadow's recoloured; new Gemini art is optional (PROMPTS.md).

## Ridgeline Rally: the sixth showcase game, a side-view hill-climb (2026-10-31, waiting for review)
- **Drive as far as you can up a long bumpy road** (`showcase/hillclimb/`, built by `build.py` into `out/HillClimb.zip`; Import it from the front page). A cartoon jeep on two sprung wheels, with a driver whose head ends the run if it touches the road. Right arrow (or G) is the gas and left (or B) the brake; in the air they tip the car back and forward. Fuel burns only on the gas, and runs out: fuel cans on the road fill the tank, each a little further on than the last. Coins in rows of five, signs every 100 m, a finish flag, a best distance per stage (a gold flag on the road where it was) and **a ghost of that best run** driving beside you. Flips and long air time pay coins. On a phone, G, B and Space buttons beside the arrows.
- **Three stages**: Countryside (free), Desert (sand: less grip, 600 coins) and the Moon (a third of Earth's gravity, long jumps, dust that spins the wheels, 1500 coins).
- **A garage between runs**: pick a stage and a vehicle, and spend coins on five levels each of engine, suspension, tyres and fuel tank (per vehicle), or on the Monster Truck (2500: bigger wheels, heavier, stronger). Coins, stages, vehicles, upgrades, bests and ghosts are all kept with `save_set`.
- **The road is plain data** (`game/_1stages.py`): each stage is a list of pieces in metres — `("hills", 200, 5, 50)`, `("ramp", 18, 5)`, `("bridge", 40)`, `("climb", 120, 22)`, `("dip", …)`, `("bumps", …)` — plus a little rough ground from a seeded noise, faded out at bridges, ramp edges and the start. The game draws the road from those heights every frame (dirt, a darker band, grass on top, a ravine under each bridge); nothing about it is a picture.
- **The physics is the game's own Python** (`game/_2car.py`), readable top to bottom: a rigid body, two wheels on springs (soft along the body's "down", firm along its length, bump stops at the end of the travel), wheels as circles against the road's line, the engine pushing a wheel along the road only as hard as the tyres grip (grip × gravity × the slope's cosine, so the moon's dust spins the wheels and better tyres matter there), the body's corners bouncing off the road with friction, and the head. Four small steps a frame; a frame of Python takes under 1 ms in the editor (60 fps).
- **The build checks the stages** like Greenside checks its holes: a road that leaves the room, a stage longer than the room, an unknown piece, or a hill the jeep with no upgrades can't hold itself on (steeper than asin(power ÷ gravity), measured over 8 m), and it refuses.
- **All its art is made in build.py** with Pillow, painted 4× and shrunk: the jeep and truck drawn from VEHICLES' own numbers (wheel arches where the springs hold the wheels, the driver's head exactly where the game checks it), wheels with spokes so they're seen to turn, spinning coins, the fuel can, signs, the finish arch, little things on the grass per stage (flowers, cacti and bones, moon rocks and crystals), and per stage a sky and two repeating hill layers behind the road (parallax). Sounds too: four engine loops a whole number of turns long (the game switches to a higher one as the car speeds up), coins, fuel, flips, landing, the crash, the finish. `PROMPTS.md` is for Gemini pictures later: any saved as `~/Downloads/hillclimb/<name>.png` replaces the drawn one at the next build.
- **Found by its tests**: a wheel resting on the road sits exactly on it, and a small step of gravity lifted it off and back every other small step, so the engine pushed half the time and the car climbed like it had half its power. Touching now allows a 0.6-pixel gap (`TOUCH`), and a sabotage case puts the old line back. Braking while rolling backwards had pushed the car backwards harder (it was the reverse gear); now it brakes, and reverses only from a crawl.
- Tests: `src/showcase/hillclimb.test.ts` (11): **a bot drives the whole Countryside** from the title through the garage's keys to the finish flag, holding the keys a player would (gas; off it when the nose is too high; gas or brake in the air to land level), and is paid, its best and ghost kept; one drives with every fuel can taken away and runs dry; a maxed jeep floored on the moon goes over onto the driver's head. Then the rules: fuel only on the gas and nothing without it, cans, coins worth the stage's value once each and banked at the end, the finish bonus, every upgrade bought through the garage and changing the car (the engine climbs a 26° hill the stock one can't; on the moon tyres pull away harder and a bigger engine alone doesn't; stiffer springs sag less; the bigger tank starts full), the moon's gravity, tipping in the air and the flip bonus, the head (and not the wheels or the body), saving between visits, and the build refusing bad stages. 33 sabotage cases with a new `HC` runner, all caught. Two first missed, both because a sabotage made the build refuse (the moon at Earth's gravity, an engine too weak for the hills): the old `project.json` stayed and the test passed on it. The sabotage harness doesn't notice a build that refuses; those two now break the game without breaking the build.
- Looked at in Chromium (a private Vite on its own port, stopped after): the title over the jeep driving itself, the garage, the race on all three stages, a bridge, a jump on the moon, the crash with stars round the driver's head, the end of a run, the finish, the touch buttons, and the ghost.
- Not done: the truck is a stretched jeep in green, not its own shape; one car standing on its tail with the gas held can balance there instead of going over (let go and it falls forward).

## Moonshot: the seventh showcase game, baseball (2026-10-31, waiting for review)
- **Baseball at dusk, seen from behind home plate** (`showcase/baseball/`, built by `build.py` into `out/Baseball.zip`; Import it from the front page). Three ways to play from the title: a **Home Run Derby** (batting practice pitches; every swing that isn't a home run is an out, a pitch let go costs nothing; ten outs a round; the most home runs and the longest one are kept), a **three-inning game against the computer** (you're the Bluebirds: you bat in the top of each inning and pitch in the bottom), and **two players on one keyboard** (one bats while the other pitches, swapping every half inning). A demo plays itself when the title is left alone, and a phone gets touch buttons (arrows, Z and X) for one player.
- **Batting** is timing and height: up and down move a bar across the strike zone, where the bat will swing, and Z swings; the bat meets the ball 8 steps later. On time and a little under the ball's middle is a long fly; early pulls it to left, late pushes it to right, over the ball chops it into the ground, and too early, too late, too high or too low misses. **Pitching** is a fastball (93 mph), curveball (76, starts high and drops), changeup (81) or slider (85), each with its own speed and bend, changed with X and aimed with the arrows; Z throws, landing a little off the target (more for the harder pitches). The pitch and its speed come up on the board as it's thrown, and a ring shows where it crossed.
- **A hit is followed onto a map of the field from above**: the ball's flight with its shadow and height, the distance in feet, fielders running to it, runners going round the bases. Where it goes is worked out at the moment of contact (`_3flight.py`: air drag, bounces, the roll, the wall), and then who gets there first: a ball caught in the air is a fly out, line out or pop out; a grounder picked up in the infield is thrown to first (out if the throw beats the batter, else an infield single); one that gets past the infield is a hit, and the batter takes every base he can reach before it's thrown back in. Over the fence (330 down the lines, 400 to centre, 10 feet high) is a home run, with confetti. A game keeps balls, strikes and outs, runners, the score and a line score; a foul is a strike but never the third; four balls walk the batter and push along only the runners he forces; a ground out moves runners up, but no run scores on the third out; the home team doesn't bat in the last inning if it's ahead, wins at once if it goes ahead there, and a tie goes to extra innings (a tie after nine).
- **The game is plain data a student can change**: `_1rules.py` has every number (the zone, each pitch, the swing, the air, the fence, where the fielders stand and how fast they run, the camera), `_6cpu.py` how good the computer is. `_2pitch.py` is a pitch and a swing, `_4derby.py` and `_5innings.py` the rules of each mode, `_8flow.py` the steps from pitch to pitch, `_9screen.py` the drawing. One object, Game.
- **All its art is made in the repository.** The ballpark is painted pixel by pixel from the rules' own numbers: the view from behind the plate through the game's camera, and the map at the rules' scale — so the painted plate, bases and fence are exactly where the rules have them. The players are drawn by the build from stick-figure poses filled out with jerseys, helmets, caps, gloves and bats: the batter in five frames of a swing, the pitcher in four of his delivery, and fielders. On the map they're Kenney's Sports Pack players from above (CC0). `PROMPTS.md` has Gemini prompts for nicer players and a crowd; the build uses any it finds in `~/Downloads/baseball/` (cut from magenta and lined up by the feet, checked with a sheet made from the game's own figures) and draws the rest. The ballpark organ plays the "Charge!" call on the title.
- **Balanced by playing it**: the computer against itself scores about three runs a side in three innings, with strikeouts, walks, ground outs, fly outs, singles, doubles and a home run or two. A batter a few steps off and a few inches off hits about four Derby home runs in ten; a sharp one, most. Two things playing it found are now pinned: every bounce of a grounder took 30% of its speed, so none ever got through the infield (only the first landing does now); and the timing was so strict that an average swing was a long fly out, never a home run.
- Tests: `src/showcase/baseball.test.ts` (18): a bot plays a **whole Home Run Derby** through the keys (it reads where the pitch will cross, holds up or down until its swing is there, and swings in time, with a person's error of a few steps and inches) and must hit at least five home runs, end at ten outs, and keep the records (a worse round keeps them); a bot plays a **whole game against the computer** through the keys, batting and pitching all four pitches with the arrows and X; the computer plays itself through three whole games; and each rule: the strike zone, the count, walks, runners and runs (a grand slam), outs, how innings and the game end (no bottom of the last when ahead, walk-offs, extra innings, a tie), a pitch's path, speed and bend, the swing's timing and height, the flight and the fence, fielding, a person pitching, two players' keys and changing sides, the Derby's counting, the touch buttons, and the painted ballpark matching the rules. 38 sabotage cases with a new `BB` runner, all caught. One first missed, and it was the code's fault, not the test's: a rule stopping infielders from chasing grounders into the outfield, added before the bounce fix, no longer changed a single play (checked across every speed, angle and direction), so it was taken out and the case now breaks the bounce fix instead.

## Under the Lights, season two: a bigger playbook, moves, kickoffs, the try and a season (2026-10-31, waiting for review)
- **A bigger playbook, all data in `_1rules.py`**: eleven plays (Dive, Sweep, **QB Sneak**, **Option**, **Screen**, Slants, **Play-Action**, Deep, **Reverse**, Punt, Field Goal) and six defenses (Run Stop, Blitz, Cover, **Zone**, **Prevent**, **Goal Line**). A play's keys say what's special: `pitch` (the option: the QB keeps it until a tackler closes in, then pitches; yours with Z), `reverse` (the back hands it on to a receiver coming the other way), `fake` (play-action: the linebackers and safety bite for half a second), `targets` and `look` (the screen's back is receiver 1, and the computer's QB looks to him first). The chalkboard scrolls five at a time and draws every play from that data, the carriers lit and each target's number at the end of his route.
- **The computer coaches by the situation**: each play has a `base` and a `use` table (inch, short, medium, long, goal, hurry, clock), and the coach picks by liking. On fourth down it punts, kicks or goes for it by distance and field position, and late in a game behind it never punts; ahead late it runs; it goes for two by a chart (`GO_FOR_TWO`) in the second half, and kicks onside late when a score or two behind. Its defense calls Goal Line at the goal line and Prevent when the other team is hurrying.
- **Game feel**: the ball carrier has a **spin (Z), juke (X) and stiff-arm (C)**, each once a play and each with its own chance to break a tackle (`MOVES`); the computer's runners use them too. A receiver can **dive** for a ball just out of reach (Z while it's in the air; the computer's dive by themselves) and catch it on the grass. A touchdown gets a **slow-motion replay** (the last 2.5 seconds kept, played back at 0.4), confetti, the team dancing, the mascot and the crowd roaring. An **announcer** captions big moments (`CALLS`). The crowd murmurs under every game, made in the build as Thornwood's sounds are, with a roar, a coin, a horn, a swish for the juke and a thud for the stiff-arm.
- **Kickoffs and the try**: a **coin toss** (the one person playing calls it; the winner receives or kicks), **real kickoffs** with a returner you steer under the ball and run back, **touchbacks**, **onside kicks** (X at the kickoff; the kicking team gets it back 30% of the time), safeties free-kicked from the 20, and the second half kicked to whoever kicked first. After a touchdown, six points and **the try**: kick for one (the default: a press picks it, and its green is wide) or go for two with a play from the 3.
- **Season mode**: six teams (Comets, Badgers, Gators, Storm, Rockets, Pirates), each with speed, tackling and arm strengths that change how fast its players run, how surely they tackle and how true its quarterback throws. Pick one, play the other five once (a round robin), the rest of the league's games worked out from the strengths, a standings table, and the top two play for the championship (sudden-death overtime if tied). Kept with `save_set("season", …)`, so it waits for you. The quick game (1 Player, 2 Players) is still Comets against Badgers.
- **Art**: the teacher's Gemini pictures as before; the other four teams are the Comets repainted by the build (`repaint`), and the juke, stiff-arm and diving-catch poses are made from existing frames (`moves`: a carrying stride leaned back, the arm-out throw pose, the catching pose laid flat). End zones and the midfield badge are drawn per team over the field. No new pictures.
- **Phones**: the title now shows the touch buttons (it didn't, so a phone couldn't start a game). Every screen is arrows and Z X C; two players use C V B and I O P as before. The title's tips page through all the controls.
- Tests: `football.test.ts` 31 (was 14): **a bot plays a whole 1-Player game and a whole season through the keyboard** (Python in the test reading the game; the season with 30-second quarters, reloaded from its save after week 1), two whole computer games with kickoffs and replays, every new play doing what its chalkboard says, the chalkboard counted line by line against the data, the moves, the diving catch, kickoffs, onside kicks, the toss, the try, overtime, the coaching, the strengths, the schedule, the title's tips, and every sound and sprite present. Rules that changed on purpose changed their tests: a touchdown is six then the try, and the 2-player and keyboard tests now go through the coin toss. 56 new sabotage cases (and two existing ones replaced, since a touchdown is `TOUCHDOWN` in the rules now and halftime is a kickoff), with the other 16 football cases still finding their lines: all 74 caught. Three first missed, all the tests' or the case's fault: a dive pressed early closed the gap by itself, so a shorter reach still caught it (the test now dives late); "juke" was also on the 2-player tips page (the title test now checks each menu's pages); and the too-wide hint case was 62 letters, which fits.
- Looked at in Chromium from the built zip (title, toss, kickoff and return, touchback, chalkboard scrolling, a juke with its caption, the touchdown, the replay, the try, the team picker, the standings): the team picker's players overlapped the heading, now smaller and spaced.

## Robot's Garden: the "Now you can make…" game after Art and Tiles (2026-10-30)
- **A whole game from an empty one**, right after 4. A Town from Tiles. Students download and cut the garden tileset with its path autotile set, and paint a garden bigger than the screen: grass, autotiled paths, hedges and ponds marked solid. Then they import the robot's walking sheet, shrink it to a quarter to suit 16-pixel tiles, and walk it top-down. `tile_at(self.x, self.y, "Paths")` makes it quicker on the paths. After that come a camera, ten seeds to collect, and a sixty-second clock that stops with the last seed.
- Tests: `makes.test.ts` walks it step by step. Its steps can now add tilesets and painted layers by hand (`also`), since `Edit` has neither. It plays what the checks can't see: quicker on a path than on grass, a bush stopping the robot, and the clock stopping with the last seed. `tutorials.editor.spec.ts` checks its place on the Learn page. 3 sabotage cases, all caught. The XP test's token count failed once in a full run (read 0 for 1); it passed three times alone and in the next full run, and nothing here touches XP.

## Art and Tiles: a new shelf on using art, Kenney's included (2026-10-30, waiting for review)
- **A new shelf after Getting Started**, four lessons on making art work, where the library lessons let the library do the cutting:
  1. **Your Own Sprite Sheet**: download Kenney's robot walking (8 frames, 96 × 128, 2 pixels apart) from the lesson, import it with the **Grid** cut (frame size and spacing), and make it walk the way you press, flipped with `image_xscale`, animated only while it moves.
  2. **Slicing a Tileset**: download Kenney's Roguelike/RPG sheet as he ships it (1,767 tiles of 16 with 1-pixel gaps), make a tileset from it, set **16 × 16 with spacing 1** until the grid lines up, and mark trees, bushes and water solid.
  3. **Autotiling**: a garden path drawn in autotile order (16 pieces, joins up 1 + right 2 + down 4 + left 8), an autotile set made with **Take 16 in order**, and paths painted on their own layer that pick their own pieces.
  4. **A Town from Tiles**: grass, a road and a pond on a Ground layer, trees on a Things layer, solid tiles that stop a top-down player, and a bigger room with a camera.
- **The lessons' pictures** are in `public/tutorials/art/`, made by `frontend/scripts/make_tutorial_art.py` from Kenney's CC0 packs (his licence beside them). Links to them **download** the file (`NotesPane.tsx`); a plain link opened a tab to save it from by hand.
- **Three new checks**: `tileset town is cut 16 × 16 with spacing 1`, `tileset garden has an autotile set` (all 16 slots filled), `sprite robot is 96 × 128`; on the help page.
- **A painting bug found by the lesson's own screenshot**: a fast drag painted only where the pointer landed, a dotted line, each dot an island to an autotile set (and gaps in any brush stroke). Strokes now fill every cell they cross (`cellsBetween` in tileOps.ts), stepping across or down, never diagonally, so autotiled paths stay joined.
- **And a lesson flaw found by its test**: lesson 1 sent students into the importer on one step and explained the cut on the next, but the importer covers the screen. Every instruction for it is on one step now, read before opening it.
- Spotlight targets for the import button, a tileset's picture and its tile cut (`import-picture`, `tileset-picture`, `tileset-cut`).
- Tests: `e2e/art.editor.spec.ts` does all four lessons through the real editor, each step's checks pressed. It checks that the download links really download the lesson's file and that the robot's cut frames are whole (nothing of the next frame at an edge). For the paths it plays the game and reads the pieces (ends, straights, the T where the paths meet). Also `notes.test.ts` (the new checks and their words), `tileOps.test.ts` (a stroke's cells), `levels.test.ts` (the shelf's place). 7 sabotage cases, all caught. The level lessons' test found its card by "contains A Tileset", which "2. Slicing a Tileset" matched too, so cards are found by their exact title now.
- **Not done yet**: the "Now you can make…" game after this shelf.

## The art library: eleven more Kenney packs (2026-10-30, waiting for review)
- **16 packs now**, all Kenney's and all CC0 (each pack's own licence file beside its pictures): Racing, Topdown Shooter, Tower Defense, Platformer Pack Redux, Space Shooter Redux, Roguelike/RPG, Puzzle Pack 2, UI Pack, Tiny Farm, 1-Bit Pack and Toon Characters join Pixel Platformer, Tiny Dungeon, Tiny Town, Pixel Shmup and Sports.
- **Made by `frontend/scripts/make_kenney_library.py`** from Kenney's downloads (from OpenGameArt, where he posts them; kenney.nl itself was unreachable from here), one table saying how each sheet is cut. Separate pictures go each in the middle of an equal cell, trimmed only when they're sprites of mixed sizes: tiles keep their squares and animation frames keep their feet in place. Sheets that are clean grids are used as they are, and the Roguelike sheet's gaps are closed up. Kenney's big pictures are shrunk to suit a 640 × 480 room: 128-pixel tiles to 64, Puzzle's blocks to about 60. 5.4 MB in all, and a pack's pictures load only when it's opened.
- Tests: `library.test.ts` (every file there and a whole number of cells, every licence CC0, now also accepting the CC0 deed's address, which older packs like Space Shooter Redux use instead of the words), and `sprites.spec.ts`: every pack opens with a real preview and every sheet in it draws. 2 sabotage cases, both caught.

## Greenside: the fifth showcase game, golf; Kenney's Sports pack in the art library; football's 2 Players (2026-10-30, waiting for review)
- **Greenside** (`showcase/golf/`, built into `out/Golf.zip`): nine holes of golf seen from above, for one to four players taking turns on one computer, whoever is furthest from the pin playing next. Aim with left and right, pick a club with up and down (the caddie picks one first, and it's always the putter on the green), Space to start the swing and Space again at the power you want. Wind pushes the ball while it flies. It rolls far on the fairway, short in the rough, stops dead in sand and stays a while on the green. Water costs a stroke and you play again from where you were, trees knock it back, and a putt too hard lips out. A pick-up at par + 5, a scorecard after every hole, and a best round kept. Every hole has a mini-map.
- **The holes are plain data** (`game/_1course.py`): tee, cup, par, fairways as paths, a green, sand, water and trees. The build paints each hole from that same data (mown stripes, fringe, sand, ripples, trees with shadows) and **checks it before building**: a cup off its green, a tee in sand or water, a tree over the green, or a length its par doesn't fit, and it refuses.
- **All its art is in the repository**: Kenney's golfers, arms, ball and club come from the art library's new Sports sheets (CC0); the course is painted.
- **The art library has Kenney's Sports pack**, packed into grids by `scripts/make_sports_library.py` from the CC0 download: players from above in five team colours (ten looks and an arm each), every ball, flags, a golf club, rackets, bats, helmets, cards; and Kenney's 64-pixel pitch, court, tarmac and goals-and-nets sheets as tilesets.
- **Football's title couldn't pick 2 Players** (the teacher found it): with one keyboard, the menu read each press for both controllers, so down moved twice and landed back on 1 Player. Outside a two-player match the keyboard is controller 0's alone now. My tests had started two-player matches directly and never pressed the menu.
- Tests: `golf.test.ts` (9): **a bot plays the whole course** through the game's keys, planning each shot by flying a stand-in ball with the game's own physics, and finishes every hole within par + 1; also sand (dead on landing, and a ball rolling into it stops), water, the cup and its lip, trees, turn order, the score names, and the build refusing bad holes. `football.test.ts`: 2 Players picked with one press. `sprites.spec.ts`: the golf ball as a sprite and the pitch as a tileset. 14 sabotage cases (a new `GF` runner), all caught. Four first missed, all the tests' fault. In sand, the grip alone stopped the ball, so landing dead wasn't tested on its own. Weak putts, a tiny island green and a 0.5-pixel cup are all still beaten by a bot with perfect physics, because a shot aimed exactly at the pin goes through the cup's exact centre. So the bot test now guards the round as a whole, and its case is clubs too short for the course.
- A browser test ("game feel is drawn") failed once in a full run: its game didn't start within 60 seconds under load. It passed alone three times and in the next full run; it touches nothing changed here.

## Now you can make…: spaced through the lessons, and the other five (2026-10-30, waiting for review)
- **Spaced through the lessons, not bunched at shelves' ends** (the teacher's ask: placed only after whole shelves, the first came 17 lessons down and the rest piled up after the last shelf). `after:` names the lesson a game builds on, and the Learn page splits that shelf there, putting the band right after the lesson. A shelf's name still works, for a game that needs all of it. Now: Coin Rush after Collect the Coins; Busy Road after 6. Time Limit; Bomb Dodge after 4. Increasing Difficulty (spawning on an alarm is taught there); Paddle Duel after 5. Multiplayer; Ledge Runner after 11. Scrolling Camera; Crypt of Keys and Alley Brawl after 12. Strike and Interact; Moonwell at the end of Starter Projects.
- **Five more whole games from an empty one**, each its own game in its genre:
  - **Paddle Duel** (two players): Paddle2 made from Paddle with its own keys, a ball that bounces off the walls with `abs`, aims by where it hits a paddle and speeds up 5% a hit, a `serve()` function in a script, a dashed centre line drawn with a loop, first to five.
  - **Ledge Runner** (platformer): a 40-column level as text, Platformer Tools' running and variable jump, a pit that restarts, the room's camera, coins, crawlers that turn at walls and ledges and can be stomped, a flag, a Hud.
  - **Crypt of Keys** (top-down adventure): three rooms and a hall from a map, four-way walking that slides along walls, keys that open the nearest locked door, slimes that creep after you, a sword slash turned the way you face, three hearts with a moment's safety after a hit, the gem to escape.
  - **Alley Brawl** (beat 'em up): a street three screens long, walking along and up and down it, depth by `-y`, thugs that close in to stand beside you on either side, punches that knock them back and take one of their three hp, their punches on a cooldown, a health bar, knocked out or cleared.
  - **Moonwell** (metroidvania): two rooms built from a dictionary of maps by `room_name()`, gaps that lead from room to room (`RIGHT`, `LEFT`, arriving at `L` or `R`), an orb that grants a double jump and stays taken, and a gem on a ledge only a double jump reaches.
- **Seven more ready-made sprites** (paddle, flag, key, door, slash, orb, gem).
- **Tests**: `makes.test.ts` walks all eight step by step (and now reads scripts as well as events), and plays what checks can't see: the ball bounces off the right-hand paddle (a Paddle only through its parent), a door won't open without a key and does with one, and Moonwell's gem ledge, found in the running game, is out of reach of one jump and in reach of two. The levels' maps were checked for jumps a player can make (2 squares up at most; the gem ledge 4). `tutorials.editor.spec.ts` checks every band's place. 21 sabotage cases in all, all caught (two first missed, both the tests' fault: a case still named a renamed test, and Moonwell's play-check measured against a ledge height typed into the test instead of the one in the map).

## Now you can make…: whole-game tutorials on the Learn page, the first three (2026-10-30, waiting for review)
- **The Learn page has a "Now you can make…" band after a shelf** (`TutorialPages.tsx`, `.make-band`): a whole game built from an empty one with what that shelf taught. A tutorial is one by its header: `level: Now You Can Make` and `after: <the shelf>` (`MAKE_LEVEL`, `TutorialMeta.after`); it's never a shelf of its own, and one whose shelf isn't on the page goes at the end.
- **The first three** (`public/tutorials/make-*.md`):
  - **Coin Rush**, after Getting Started: a coin that jumps away when grabbed, a score, a 30-second alarm clock, Time's up and Enter to play again.
  - **Bomb Dodge**, after Game Elements 1: a player at the bottom, a Spawner whose alarm drops bombs, points for dodges, lives and a flash for hits, game over, and bombs that come faster and fall faster as you score.
  - **Busy Road**, after Game Elements 1: hopping one 32-pixel square a press, cars that wrap round, each lane its own direction and speed from `y // 32` and `%`, squashed back to the start, a point for each crossing, and rush hour.
  Each has a question every 3–4 steps, and checks that name only what their own step asks for.
- **Two new ready-made sprites, car and bomb** (`starterArt.ts`), at the end of the + Sprites list: nothing there was a car or a bomb, and these tutorials start from nothing.
- **Tested step by step** (`src/tutorials/makes.test.ts`): each step's edits made with the code from the step's own ```python blocks, put where its words say. Every block shown ends up in the game, every step's checks pass after it in the real Pyodide, and they don't all pass before it. `tutorials.editor.spec.ts`: the bands sit right after their shelves, not as a shelf, and a capstone starts from an empty game whose car picture is really drawn. 10 sabotage cases, all caught (one first missed, the sabotage's own fault: it left a name unused and the build refused it).
- **Next**: the other five from the plan, each an original game in its genre: a two-player paddle game (after Game Elements 2), a platformer, a top-down dungeon adventure and a beat 'em up (after Game Elements 3), and a metroidvania (after Starter Projects).

## Under the Lights: the fourth showcase game, arcade football (2026-10-30, waiting for review)
- **7 on 7 American football at night**, the Comets against the Badgers (`showcase/football/`, built by `build.py` into `out/Football.zip`; Import it from the front page). Each coach picks a play on a chalkboard that draws it in X's and O's from the playbook's own data. You run the play: hike, hand off or throw to receiver 1, 2 or 3, spin out of a tackle; on defense, dive at the runner and switch to the player nearest the ball. You have four downs to make ten yards, plus touchdowns (the extra point is automatic), field goals on a swinging meter, punts, safeties, interceptions, turnovers on downs, four 2-minute quarters, and the Badgers get the ball at halftime. One player against the computer (with touch buttons on a phone), two on one keyboard (WASD + C V B, arrows + I O P) or two gamepads, and a demo when the title is left alone.
- **The game is plain data a student can change**: `_1rules.py` holds the field, the teams, every speed, and every route and defensive job. `_2play.py` runs one play (routes, blocks, pursuit, leading a pass along the receiver's route, broken tackles), `_3match.py` the downs, score and clock and the computer's coach. The objects are Game, Player (all fourteen, one object), Ball and Referee.
- **Balanced by playing it**: whole computer-vs-computer games end like football (7–17, 21–10, 14–7, 0–3…). Four bugs the play-by-play found are now pinned: the running back left his route to block before the handoff; every pass was led as if the receiver would run straight, so slants were picked off or landed behind him; blockers held defenders chasing from *behind* the runner, so nobody was ever caught; and a turnover's first-down marker was set before the ball was spotted.
- **All 16 of the teacher's Gemini pictures are in** (`~/Downloads/football/`, copied from Gemini's unnamed files by looking at each: two were duplicates, one ball came out as faded players and was made again). Pose sheets are cut by connected shape, not empty columns (their figures overlap side to side), and scaled by the standing pose. The Badgers' sheet came with 6 of 8 poses and no more could be made: the missing two (arm forward after a throw, lying down) are the Comets' own, repainted navy → red and gold → white by the build (`REPAINT`, `badgers()`). The field is always drawn by the build, so its lines and numbers are exact.
- The pixel font gained `&` (at the end, so other games' frames keep their numbers). The room's own camera follows the Ball: `camera_follow` in the Game's Create was undone by the room starting.
- Tests: `src/showcase/football.test.ts` (13: two whole computer games, a play called and thrown from the keyboard, the camera, each of the four bugs above, broken tackles, touchdown, downs, goal to go, safety, touchbacks, the kick meter, halftime and the end). 17 sabotage cases with a new `FB` runner, all caught (two first missed, both my tests' fault: crossing the buttons as `2 - i` left button 2 where it was, and the lead-pass test threw after the receiver's last cut, where a straight lead lands near him anyway).

## The tutorial library, in GameIDE (2026-10-29, waiting for review)
- **#/library**: every tutorial, the built-ins included (marked), with where each is used; New, Upload (same title replaces, links kept), Link to…, Edit, who can follow it, Duplicate, Download, Delete. The server is library.py, the same file as the three other editors'.
- **The only place tutorials change**: the assignment page's notes editor is a read-only Tutorial box (which tutorial, from a built-in or not, how many other assignments share it, the students' view, and its unreadable checks and spotlights flagged); the old tutorial editor and the notes route are gone.
- **Built-ins**: using one makes the teacher's own row for it, and assignments from it link there; old assignments whose notes are a built-in word for word are linked to it; editing changes the teacher's, never the built-in.
- **Teachers' old tutorials** moved into the library with their slugs, so students' progress still finds them.
- **Its editor is PresMaker on the web**, with GameIDE's ```check blocks and highlight: lines drawn in words, the header as a title card, and + Tests writing ```check lines.
- Tests: test_server.py (built-in rows, the import by built-in, editing never touching the built-in, the move of old tutorials, the redirect and the editor page), tutorials.spec.ts (the library page, assigning a built-in, upload, PresMaker drawing checks, a copy edited and saved in PresMaker, questions counted when assigned), notes.spec.ts through the library. 6 sabotage cases, all caught (one first missed: removing a line broke the build instead).

## Questions in tutorials; a teacher's own copy; the markdown as a file (2026-10-29, waiting for review)
- **Questions in tutorials**: a ```quiz block in a step shows and is answered there, as in notes (and ```cards too). It never holds Next: a step's checks do. Assigned, it is marked against the key kept from the assignment's notes, one try, counted in the grade and paid XP. Played on its own (a built-in tutorial, or a teacher's not assigned), it's practice: marked by the new `/api/quiz/practice` from the question itself, any number of tries, kept nowhere. The marking is shared with `/api/quiz/answer` (`notes._clean_response`).
- **An assigned tutorial follows the assignment's notes.** A student's game still named the tutorial it was made from, and the editor read that one, so nothing a teacher changed on the assignment's page reached the class (and the student got a copy with the answers in). The assignment comes first now.
- **Make my copy** on every tutorial a teacher didn't write (the built-in ones above all): the editor opens with its markdown, titled "(my copy)", to change, add questions to, save and assign.
- **⤓ Markdown** on every tutorial for teachers: the file, to plan a lesson from.
- Tests: `test_server.py` (practice: right, wrong, part marks, signed out, nothing kept, a non-question refused), `e2e/tutorials.spec.ts` (a built-in downloaded and copied, a question added and tried as practice, assigned with a second question added on the assignment's page, the student seeing both and no answers, one try counted). 6 sabotage cases, all caught (one first missed: the sabotage itself crashed on its second answer).

## Reading the tutorials; phones on Explore (2026-10-29, waiting for review)
- **Python to type is a card** in notes and tutorials: tinted, an accent edge, marked TYPE THIS, coloured the way the editor colours it (`NotesPane.tsx` colourCode, CodeMirror's own Python parser), and a little bigger. Names in a sentence (`vx`) are chips. It was black text in a black box.
- **Next opens the next step at its top** (and a notes slide too). It opened scrolled as far down as the last one, at its checks.
- **Tab takes the hint that's showing** in the code editor, as in PyIDE, WebIDE and FlaskIDE; with none showing it indents as before.
- **Games on a phone fill the screen** (`PlayerApp.tsx`, a touch screen whose short side is under 600 px): Play hides the page around the game, goes full screen and turns sideways where the phone allows (Android's Chrome), and on an iPhone, which allows neither, fills Safari's window and asks to be turned sideways while held upright. ✕ goes back to the page. Pixel games there scale by fractions when whole numbers would waste over a fifth of the screen (`gameHost.ts` fitScale): Mystery Meat was 1× in a phone held sideways.
- Tests: `tutorials.editor.spec.ts` (the card, its colours, scrolling), `editor.spec.ts` (Tab, both ways), `published.spec.ts` (a phone: filled, full screen, the turn-it prompt, sideways filled, ✕; a desktop unchanged), `fitScale.test.ts`. Played in WebKit as an iPhone both ways round. 7 sabotage cases, all caught (one first missed: removing Tab's line broke the build instead).

## Starter Projects: a top-down game, a point-and-click and a visual novel to start from (2026-10-28, waiting for review)
- **The Platformers shelf is now Starter Projects**, with Simple Platformer still on it and three new tutorials, each opening on a small game that **already works**, to change and grow (`store/starterProjects.ts`, `public/tutorials/top-down.md`, `point-and-click.md`, `visual-novel.md`):
  - **Village Quest** (top-down): a 40 × 30 village painted with Kenney's Tiny Town, a hero, a wizard to talk to, gold and slimes from Tiny Dungeon. Steps: walking speed, more gold, the wizard's lines, faster slimes, a scenery tile layer.
  - **The Newsroom** (point-and-click): Mystery Meat's newsroom and hallway, Robin, click to walk, Spots set up by their creation code (name, text, item, goto, needs), a panel of your things, Tab to see the Spots. Steps: a Spot's words, a new Spot, a key to find (their own sprite), a locked door, and the Cafeteria room built from its shipped picture.
  - **The Ferryman** (visual novel): six Greymire scenes and two portraits, the story as a `SCENES` dictionary played with `say()` and `ask()`. Steps: words, a choice, a scene of their own, and remembering a choice with a variable.
- **The teacher's Gemini art ships in `public/starters/`** for these two (their call, 2026-10-28): 0.87 MB in all, made by `frontend/scripts/make_starters.py` from the showcase builds. Exports don't carry it.
- **A bug the tests caught**: the hero's `self.speed` is the engine's own motion, so he walked off by himself. It's `walk_speed`, and the tutorial says why.
- Tests: `src/store/starters.test.ts` plays each starter headless (walls, coins, slimes, talk; walking, picking up, persistent rooms, the camera-locked door; every choice going somewhere and both endings coming round), and **does each tutorial step by step**: every step's checks fail before it and pass after. 8 sabotage cases, all caught (one first missed: the locked door's test didn't look at what was said).

## Mystery Meat from Outer Space, part 3: the teacher's pictures (2026-10-28, in progress)
- **All 18 Gemini pictures are in** (`~/Downloads/mystery/`, not the repository). Every room's spots, stand points, floor and doors re-measured on the real art; the story follows what Gemini drew: the roof stairs on the hallway's left with the chain, the way back to the newsroom off the hallway's right edge, a real keypad beside the freezer (the Python puzzle's), a newsroom bookshelf and the saucer's airlock. The newspaper's headline and photo sit in its empty boxes.
- **The build's cutting, made to cope with Gemini**: two figures touching are split at their thinnest column; only a figure's largest piece is kept (a stray extra head floated between Robin's poses); a walk cycle drawn at uneven sizes is evened out frame by frame; the item grid's rows are found by their magenta bands, close pieces kept together (the two batteries), and the 11 icons picked from the 16 Gemini drew (`ITEM_CELLS`).
- **A check that every spot is stood at, and every door comes out, on the floor** (2 sabotage cases). Played in WebKit with an iPhone's screen.
- **A Greymire test that failed three runs in four**: pressing Enter to finish the words picked "Hold back" whenever a short duel round had already typed out. It presses Enter only while words are typing now; eight runs in a row pass.

## Mystery Meat from Outer Space, part 2: Python puzzles (2026-10-28, in progress)
- **Five puzzles you need Python to solve**, each a program on a terminal-style screen over the room with three answers to pick (`game/_5code.py`): the principal's intercom (`staff[0]`, counting from 0), the freezer keypad's code on Ms. Glorbin's sticky note (`range(1, 5)` in a loop), Gus's crashing Analyzer (`input()` gives a string; `int()`), the antenna's beam sector (a variable changing line by line), and the Sleepy Sauce recipe (`append`, against an IndexError and a TypeError). A wrong answer says why and asks again; the right one says why too, so a guess still teaches. Solved stays solved.
- **The build runs every answer in real Python** before it builds: the right one must be the only one that works, a shown error must be the one Python raises, and every line must fit the screen in the pixel font. It refuses to build otherwise. The font gained `[`, `]` and `*` (at the end, so Thornwood's frames keep their numbers).
- **A bug every conversation had**: in a browser the mouse is at fractions of a pixel, so the line clicked was a float and picking it crashed the game. The headless tests clicked whole pixels; one now doesn't.
- Tests: `mystery.test.ts` solves all five in the walkthrough and tries every wrong answer, Never mind and a fractional click. 6 more sabotage cases, all caught; the build's check was broken by hand five ways and refused each.

## Mystery Meat from Outer Space, part 1: the adventure, with stand-in art (2026-10-28, in progress)
- The third showcase game: a point-and-click adventure after LucasArts' Zak McKracken, in 320 x 200 pixel art. The school paper's reporter, Robin, finds out the new lunch lady's Sleepy Joes come from a spaceship: eight rooms, five people, eleven things to carry, conversations, and a front page at the end. The teacher is making the pictures with Gemini from `showcase/mystery/PROMPTS.md`.
- `showcase/mystery/`: `game/_1world.py` (rooms, clickable spots, walkable floors, people, items), `_2engine.py` (nine verbs, Use/Give with two things, walking with depth, the action queue that plays out each click), `_3story.py` (what every verb does to every thing, as `@on("use", "ice", "boiler")` handlers, and the notepad that always says what to try next), `_4screen.py` (drawing; Thornwood's pixel font, tinted per speaker).
- Until the pictures exist the build draws stand-ins from the world data itself, each room with its spots boxed and named. Gemini's "pixel art" will be shrunk to the game's real pixels and a small palette, and its sprites cut off flat magenta, feet aligned.
- Tests: `src/showcase/mystery.test.ts` plays the whole adventure headless, keeps the doors shut that should be, walks to the foot of a clicked wall, finishes talk one line a click, and tries every verb on every spot in every room. 7 sabotage cases, all caught (a new `MM` runner).

## The Lantern of Greymire: the second showcase game ✅ (2026-10-28, waiting for review)
- **An illustrated gamebook** in the style of inkle's Sorcery!: 60 pages, a painted map you travel by tapping places (the lantern walks the dotted paths), choices that remember (a horse found in the reeds, Marrow's whistle, Gallow's feather, Pip), a riddle, a door of three faces, Sorcery's duel (how much strength into each blow, against a foe whose face may lie), Rewind to before any choice, a save, and four endings, counted on the title. `showcase/greymire/`: the story in `game/_1story.py` as plain data a student can read and change, the book's rules in `_2book.py`, the drawing in `_3screens.py`, and one object, Book.
- **The teacher's Gemini pictures, as they came**: 14 scenes, the map, the paper, and five portraits drawn two to a picture (cut apart by the build, faded at the edges). Gemini gave Pip a body of willow leaves in every scene after the willow, so the story does too. The pictures live in `~/Downloads/greymire/`, not the repository; fonts are IM Fell (OFL), in `fonts/`.
- **The build checks the story** before building (like Thornwood's route checker): every choice leads to a page, every page can be reached, and every page fits its sheet, measured with the real font. It refuses to build otherwise.
- **Engine fixes it found**: Draw-event drawing at one depth now stacks in the order it was called (all of a depth's shapes were one Graphics, so the game's words vanished under its own paper), and a game without crisp pixel scaling is drawn smoothly in the editor too (the pane drew everything pixelated).
- Tests: `src/showcase/greymire.test.ts` (every page drawn whole with book quotes, the best ending played by keys, a duel's arithmetic and its full-strength choices fitting, Rewind, the dark ending), `feel.editor.spec.ts` (draw order read back pixel by pixel; smooth scaling). Played in WebKit with an iPhone's screen. 13 sabotage cases, all caught (a new `GM` runner rebuilds the game around each); the first runs missed two, both fixed: holding back's extra strength hidden by the cap, and an over-long page that still fit.

## The Lantern of Greymire, part 1: ask(), wrapped text, the prompts (2026-10-28, in progress)
- The next featured game: an illustrated gamebook like inkle's Sorcery!, in a haunted marsh. The teacher is making its pictures with Gemini from `showcase/greymire/PROMPTS.md` (one locked ink-and-watercolour style, a reference picture attached to every prompt).
- **`ask(question, choices, name=None, then=None)`**: a question in the dialogue box, after any `say()` lines waiting, with its choices under it once it's typed out. Click or tap one, arrow keys and Enter, or its number. `answer()` is the choice (None while asking); `then` is called with it. A click that shows the question whole picks nothing, and a tap that misses the choices does nothing.
- **`draw_text(x, y, text, width=None)`** breaks lines between words to fit the width, measured in the font set now; **`string_wrap(text, width)`** does it alone, so a page can be typed out (`string_wrap(t, w)[:n]`) without words jumping lines.
- Tests: `feel.test.ts` (order after say, keys, numbers, a click on a choice and one off it, then, the errors, wrapping and its cache per font size) and `feel.editor.spec.ts` (a real click on the game's canvas picks the choice under it). 10 sabotage cases, all caught (one first missed: the wrap cache was never asked the same text at two sizes).

## Docs as a page; Thornwood on an iPhone ✅ (2026-10-28, waiting for review)
- **Docs is in the top bar** (`#/docs`, `editor/DocsPage.tsx`): the editor's Docs tab as a page, every function and `self.` property, searchable, in columns. There's no code there to type into, so a click copies the entry. On a phone the bar's links take a row of their own under the name; in one row, Docs and the light/dark button ran off the edge.
- **Published games were a black screen on every iPhone** (Safari's engine is the only one there). Pixi, starting its renderer, imported its worker extensions, which the bundler had put in the worker's own file — so the import was of the worker's script, and Safari ran it a second time: "Extension type texture-source already has a handler". The touch buttons showed (the game's Python had started) but nothing drew and nothing moved. The worker now imports them itself (`gameWorker.ts`). Found by playing the published Thornwood in WebKit with the phone's screen size.
- **The player said nothing** when the engine failed: it ignored a crash with no Python error. It shows the message now.
- Tests: `e2e/build.editor.spec.ts` (no chunk imports the worker), `published.spec.ts` plays a published game in WebKit until a frame is drawn and shows an engine failure, `e2e/docs.editor.spec.ts` (the page, search, copy, the phone bar, and the editor's tab still typing). 10 sabotage cases, all caught (the WebKit test first missed one: it checked the game's Python, which starts before the renderer fails, so it now waits for a drawn frame).

## Building Levels: five lessons on the editor itself; Python Basics first ✅ (2026-10-27, waiting for review)
- **The shelves start with Python Basics**, then Getting Started: every game lesson is written in Python (the teacher's call). A tutorial that names no shelf still goes on Getting Started.
- **Five new Getting Started lessons** (`public/tutorials/lv-*.md`), each opening with the ones before it done (`levelsStart` in store/templates.ts, built from the library's Kenney art as a student builds it):
  1. **Art from the Library**: two frames of a Pixel Platformer character as a sprite, renamed hero, on a Player.
  2. **A Tileset**: the whole Tiles sheet, renamed ground, its grass and dirt marked solid.
  3. **Painting a Room**: a tile layer, the palette, Rectangle, a floor and a platform, and a Decor layer of plants.
  4. **Walking on Tiles**: gravity, `move_and_collide` against the solid tiles, running, jumping.
  5. **A Bigger World**: a 1920-wide room, more ground, a gap that restarts the room, a camera that follows the Player.
- **New checks** for what the editor makes: `sprite hero has at least 2 frames`, `tileset ground has at least 4 solid tiles`, `room Room1 has at least 30 tiles`, `… has a tile layer using ground`, `… has at least 2 tile layers`, `… is at least 1600 wide`, `room Room1 camera follows Player`. On the help page.
- **Spotlight names** for the library button, a tileset's Solid tiles, the room's tools, + Tile layer, its Size and its tabs (`room-tab-*`).
- `e2e/levels.editor.spec.ts` does all five lessons the way a student does — library clicks, renames, solid tiles, painting by dragging, the camera — pressing Check my work at every step. It found two things a student would have hit: Next can't be pressed while the library window is open (the two steps either side of it are one step now), and a spotlight on something not yet on screen never shows.
- `cutCells` moved from LibraryBrowser.tsx to library.ts, for the starters.

## Fixes: `uses +`, events for the whole class, photos everywhere ✅ (2026-10-27, waiting for review)
- **`uses +` failed on `print(3+4)`** (a Python Basics lesson): a check's word had to have no letter or digit beside it, which is right for `for` but meant the 3 beside the + hid it. The edge rule now applies only where the word itself starts or ends with a letter or digit (`checks.ts`, `wordIn`). PyIDE's and FlaskIDE's `uses` couldn't see an operator at all; they read it from the code's tree now.
- **A random event reaches the whole class**: `/api/me/xp/news` sends the class's events (`events_after`) to every student, hit or not, and the popup names who it hit — "⭐ Glowing code review · Ana +10 XP", "You" for themselves. First names only, there and on the class page's banner, which now lists them. The popup is filled green, as in the other editors; red for a student it took XP from.
- **Approved photos**: GameIDE already served one from any editor; PyIDE, WebIDE and FlaskIDE served only their own, so a photo approved in GameIDE was a broken picture on their class pages. Fixed there.

## Notes that play a part at a time ✅ (2026-10-27, waiting for review)
Asked for across all four editors. `animate: words` (or `animate: type`, a typewriter) as the notes' first line; a line of `...` divides a slide into parts.
- In the Notes tab, ▶ Play plays the next part (`reveal.ts`, `animateIn`: word by word or letter by letter; code, questions, cards and tests come in whole). Play waits while a part plays; the next slide's arrow waits until the slide has been played. Slides already played show whole, and how far a student got is kept in the browser (`gameide-reveal:<slug>`), so the notes reopen there. Reduced motion gets each part at once.
- **Speed**: `animate: words slow` / `animate: type fast`, or just `animate: slow`; none is normal. The first speed (70 ms a word) was too quick to read along with — normal is now 250 ms a word, slow 450 (`SPEEDS` in reveal.ts, the same numbers as notes.js).
- **Pause**: `^` on its own waits about a second mid-section (`^^` twice), then carries on by itself; hidden wherever notes show whole, never read in code.
- **↺ Replay** for the teacher: a slide once played showed whole for good, so a change to it could never be watched play.
- **Nothing pops by itself**: what the teacher wraps in `:::pop` … `:::` is a highlighted box, arriving with a little pop (`popMarks`/`popBoxes` in quiz.ts).
- The teacher opening the assignment gets the same, kept apart (`author:`), with ⏭ Skip: it finishes the part playing, or between parts shows the whole slide. Students have no Skip.
- The assignment page's preview shows the notes whole, without the `animate:` line, and now draws a cards block as cards (it was drawn as tests).
- Help page section; Vitest for the header, sections and pops; `e2e/notes.spec.ts` plays a slide through as a student and skips as the teacher. 11 sabotage cases, all caught.

## More in notes: four question kinds, checklists, flip cards ✅ (2026-10-27, waiting for review)
Asked for across all four editors (code that runs in the notes and a notes column were for PyIDE, WebIDE and FlaskIDE only — GameIDE's three columns stay as they are).
- **`type: order`** (put the lines in order), **`type: bug`** (click the wrong line) and **`type: sort`** (sort items into groups) — `backend/quiz.py`, the same file as PyIDE's, now with the three kinds. Order and sort give part marks (order by the longest run of lines kept in order, so one line out of place costs one line); bug is right or wrong. Shuffled lines and items come out in the same order everywhere, by an FNV-1a hash both quiz.py and quiz.ts work out (`scramble`), because that order is part of the question and what an answer is marked against. Redacted like the rest: the order, the groups and the `bug:` line never reach a student.
- In the Notes tab (`NotesPane.tsx`): ▲ ▼ to move a line; a button per line of the bug's code; a tray and a box per group — click an item, then a group (or an item already in that group: a click aimed at a crowded box landed on an item and only changed which was picked, found by the e2e test).
- **`type: predict`**: what does the code in its `~~~` fence print? `answer:` is the output, marked like a short answer (line breaks don't count). GameIDE's notes have no Python to run the code in, as the other editors' do, so once a student has answered, the reply carries the key as `output` and the Notes tab shows "It prints:" — never before an answer.
- **Checklists**: `- [ ] item` is a box to tick, kept in the browser per assignment (`- [x]` starts ticked). **Flip cards**: a ```` ```cards ```` block, `front -> back` a line.
- The help page has them all; `notes.py` refuses an order that isn't the question's lines, a sort with an item left out, and a bug answer that isn't a line number.
- Tests: the shared parse cases (`parse-cases.json`) gain the three kinds, read the same by quiz.ts and quiz.py; Vitest for the shuffle, cards and the cards block; server checks for the keys staying home and the marking; `e2e/notes.spec.ts` ticks a box and reloads, flips a card and solves all three. 11 sabotage cases, all caught.

## Game Elements on Learn ✅ (2026-10-27, waiting for review)
Asked for: the concepts of the video series further down microStudio's tutorials page (mrLman's *Game Elements*, 24 videos in three levels), as our own step-by-step tutorials — no videos. Their code is only in pictures, so the lessons are written fresh for GameIDE, an element each.
- **Lessons that build one game** (`src/tutorials/series.ts`): each lesson starts from the game as the lesson before left it (starter `<series>-<n>`), so a class can start at any lesson. One list says what each step types and makes; the starters are built from it, and the walkthrough test holds every lesson's markdown to it.
- **Game Elements 1: The Basics** — a dodging game: **1. Player** (arrows and WASD, `clamp` to the screen), **2. Gamepad** (`gamepad_axis`, the D-pad, a run button), **3. Enemy** (`hspeed`, coming back round at a random height and speed), **4. Collisions** (lives, `other`, `room_restart`, a flash), **5. Score** (a point a dodge, a Hud, a best score kept across restarts), **6. Time Limit** (an alarm a second, `game_pause`, `ignore_pause` and Space to play again).
- **Game Elements 2: Adding to the Fun** — the same game, carried on (a series can start where another ended, `continues`): **1. Title Screen** (a room made first, `room_goto`), **2. Collecting** (coins, then a `places` script with a function both events use), **3. Projectile** (held fire with a cooldown, Outside Room, bullets hitting enemies), **4. Increasing Difficulty** (faster each pass, capped with `max`, a new enemy every 5 seconds), **5. Multiplayer** (keys in variables, a **Player2** child with `super().on_create()`), **6. End Screen** (a GameOver room, tidying the old pause code away, `save_set`/`save_get` for a best score that lasts). From lesson 1 on the game opens on its title, so the checks that play it hold Space, and firing is a held key, not a press, for the same reason.
- **Game Elements 3: Advanced Techniques** — two new games. A space shooter: **1. Angled Movement** (`image_angle`, `direction`/`speed`, the hspeed and vspeed they make, wrapping with `%`), **2. Top-Down Physics** (pushing with `cos`/`sin`, friction, a top speed, brakes), **3. Spawning and Destroying** (drifting rocks, a Spawner on an alarm, bullets made where the ship points, `b = instance_create(...)`), **4. Delay Timer** (a rate of fire and a safe time, with alarms), **5. Health Bars** (`draw_rect` from a number, colours that warn, a bar over the ship in a Draw event, healing with `min`), **6. Explosions** (`effect`, `camera_shake`, rocks breaking into two smaller ones in a loop, sparks, `hit_pause`), **7. Pause Menu** (`ignore_pause`, choices in a list drawn with a loop, picked with the arrows and Enter), **8. Button Click and Tap** (a Left Pressed event, hover with `collision_point`). Then a cave platformer: **9. Level Maps** (the level as rows of text, built by two loops), **10. Platformer Tools** (`move_and_collide`, gravity, jumping from the ground with `place_free`, short hops, a falling cap), **11. Scrolling Camera** (a room three screens wide, the room's camera following the player, `camera_follow` smoothing, `camera_zoom`), **12. Strike and Interact** (slimes that turn at walls, a short-lived Slash in front of the player, talking to a friend nearby with `instance_nearest`, `point_distance` and `say`).
- Found while testing Level 3: the walkthrough's runner ran ten steps every time a check asked how far the game had got — including the first time, which only reads where it starts — so "after 0.1 seconds" was really 20 steps, and the slash (15 steps long) was gone before it was looked at. It now runs one step at a time for the first 30. A browser test plays the cave game with its painted sprites and finds the player standing exactly where lesson 10's check expects.
- New: **`room_name()`**, the room the game is in now (catalog: Rooms).
- Found while writing them: a check like "after 8 seconds, the score is at least 1" could fail by chance, when three enemies happened to hit the player and the room restarted; checks now ask for the best score, which a restart keeps, and the walkthrough seeds Python's random numbers so it never passes by luck.
- Tests: `src/tutorials/series.test.ts` works every lesson from its own starter — each step's code is in the game after it, and each check passes in the real Pyodide; `e2e/tutorials.editor.spec.ts` opens lesson 3 and finds lessons 1 and 2 done in it, and plays the cave game. 15 sabotage cases, all caught.

## Python Basics on Learn ✅ (2026-10-27, waiting for review)
Asked for: "basic python for kids who don't have a lot of programming experience", shelved like microStudio's tutorials page (its Programming course: short numbered lessons in a series), in our own look.
- A new **Python Basics** shelf on Learn, second after Getting Started, of nine lessons: **1. Hello, Python** (print, strings, comments, reading an error), **2. Variables**, **3. Numbers and Maths** (`//`, `%`, `**`, brackets), **4. Working with Text** (`len`, `.upper()`, `str`, f-strings), **5. Making Decisions** (comparisons, `if`/`elif`/`else`, `and`/`or`), **6. Loops** (`for`, `range`, adding up, `while`), **7. Lists** (index, `append`, `in`, `max`/`min`/`sum`, `random.choice`), **8. Functions** (`def`, parameters, `return`) and **9. Python in a Game** (a Draw event, a loop that draws, `self.` variables, keys). Each ends with a "Your turn", and says which lesson is next.
- They start from a new starter, **python-start**: one object, **Main**, in the room, with a Create event to type in. No sprite: the Console is the point.
- A new check, **`prints <text>`**: plays the game a second and looks for the text in what it printed, ignoring capitals and spacing; failing, it says what *was* printed ("It printed "Helo, world!", not …"). The runtime keeps the first and last 10 000 characters printed (`_printed()`, by wrapping `sys.stdout`), so a print in a Step event doesn't push the Create event's out.
- **The Console under the step**: a lesson with `prints` checks shows the Console's last 8 lines in the lesson pane. The Console is a tab beside Notes, so otherwise a beginner had to leave the lesson after every Play to see their output.
- Tests: `src/tutorials/pythonBasics.test.ts` works through every lesson as a student would — each step's code typed into the event, the "Your turn"s answered — and runs each step's checks in the real Pyodide, so no lesson can lock a student on a step they did right. `e2e/tutorials.editor.spec.ts` does lesson 1's print step in the browser, typo first, and reads the output under the step. 8 sabotage cases, all caught.
- Found on the way: the server had no route for the free art library's pictures (`/library/`), so on the real site it showed none; fixed and pushed on its own (`de1ae8e`), with a server check.

## Phase 13 — Physics ✅ (2026-10-27, waiting for review)
Asked for "not the way microStudio does it — it gets very complicated". So there's no body, fixture or world to make: **code only, no object setting**. Built on planck.js 1.5.1 (Box2D's port, MIT), in `engine/physics.ts`.
- **`self.physics = True`** and it falls, bounces, stacks, tips over and rolls, its sprite's mask its shape (a circle mask a circle, anything else its box). Its `x`, `y`, `image_angle`, `hspeed` and `vspeed` are still the student's: the engine writes them back every step and notices when the game's code changed them since, which is how a throw (`self.vspeed = -6`) or a teleport reaches planck. Gravity, friction-as-slowing and the ordinary speeds are skipped for it.
- Beside it: **`bounce`** (0–1), **`weight`** (its mass whatever its size, 1 to start), **`fixed`** (never moves; things land on it and hang from it), **`spin`** (degrees a step, anticlockwise), and **`friction`**, which for a physics instance is its grip (0.3 when physics is turned on with none). **`other.push(dx, dy)`** changes its speed by (dx, dy) ÷ weight.
- **`physics_gravity(x, y)`** in pixels per step², (0, 0.3) to start, kept across rooms.
- **Joints**: **`physics_join(a, b=None, kind="hinge", x=None, y=None)`** — `"hinge"` (pinned, free to turn), `"weld"`, `"rope"` (never further than now; goes slack) and `"spring"` — to another physics instance or, with b None, the room itself. Gives back a joint for **`physics_unjoin`**. A joint ends with either instance, and with the room.
- **Mixing with the rest**: solid tiles are one static body of rectangles merged as big as they go (separate 16 px boxes snag a sliding crate on every seam); one-way tiles hold a body only from above, and `drop_through` drops it through. **Solid instances without physics are kinematic**: immovable, and a moving one (a lift) carries what rests on it. Physics instances count as solid for `place_free`, `move_and_collide`, `collision_line` and `path_find`, so a player walks up to a crate and pushes it with `for c in move_and_collide(dx, 0): c.push(...)`. Touching pairs fire collision events (resting things only share an edge, which the overlap test doesn't count), once a step; GameMaker's put-back-on-solid-collision doesn't happen to a physics body. Paused (`game_pause`), nothing moves.
- A **Physics** category in the docs, the blocks palette (set physics / bounce / weight / friction / spin / fixed, and the three functions) and the event-sheet pickers.
- Found while testing: planck rests boxes skin to skin, so a crate floated a third of a pixel over the floor and a stack of three was a pixel off; boxes are made smaller by the skin less the slop and now rest within 0.07 px. Telling whether a body is above a one-way tile from planck's own AABB let a falling crate through (it's padded and swept over the step), so it's worked out from the body's transform. A crate resting on a platform had gone to sleep, so `drop_through` did nothing until it is woken.
- Tests: `src/python/physics.test.ts` (21, real Pyodide); `e2e/physics.editor.spec.ts` drops a coin onto the coins game's walls and hangs another on a rope, in the worker. 30 sabotage cases, all caught (the first run missed one: a crate both overlapping and touching a button — only then could its event come twice — had no test). Throwing the world away at a room change isn't one of them: leaving a room already ends its instances' bodies and joints, so nothing a game can see depends on it.
- Not done: a joint can't be drawn for you (draw a rope with `draw_line` between its ends), and nothing slows a swing (a pendulum swings for ever).

## Phase 12 — What GameMaker and GDevelop have that GameIDE didn't ✅ (2026-10-26, waiting for review)
Asked for after Thornwood's level 1 needed workarounds for most of these.
### 12a — Drawing and small maths ✅
- **`draw_sprite_ext(sprite, frame, x, y, xscale, yscale, angle, color, alpha)`**: scaled, flipped, turned, tinted and faded, as GameMaker's. Its alpha multiplies with `draw_set_alpha`'s.
- **Shapes**: `draw_line` (with a width), `draw_circle`, `draw_ellipse` and `draw_triangle` (filled, or outline=True), and `draw_rect_gradient` (top to bottom, or left to right).
- **Text**: `draw_set_halign` ("left", "center", "right") and `draw_set_valign` ("top", "middle", "bottom"), reset at the start of each Draw event like the colour. `string_width` and `string_height` measure text in the font set now: on a canvas in the game, and as monospace's 0.6 em a character in the headless tests.
- **Small maths**, in the Motion docs: `clamp`, `lerp`, `approach`, `sign` and `choose(list)`.
- Each one is in the catalog, so it has docs, autocomplete, a block and an event-sheet entry.
- Tests: `src/python/drawing.test.ts` (6, real Pyodide); `e2e/drawing.editor.spec.ts` reads the game's own pixels for every shape, the scaled and tinted sprite, the gradient and centred text. 12 sabotage cases, all caught. Two existing tests compared whole text commands and now allow for the two alignment fields.

### 12b — Line of sight, one-way platforms, pathfinding ✅
- **`collision_line(x1, y1, x2, y2, obj=None)`**: the first instance (or tile layer's name) a straight line touches, nearest its start; with no object named, anything solid. None is a clear line. Instances are tested by their boxes, tiles every 2 px along the line. The instance asking is never the answer, and one-way platforms don't block a line.
- **One-way platforms**: a tileset's tiles can be marked **One-way** instead of Solid (the tileset editor's new Solid / One-way choice; blue, with a bar along the top). They stop something coming down onto them from above, and nothing else: jumped up through, walked along, and stood on, so `place_free(x, y + 1)` is False on one. **`self.drop_through = 12`** falls through them for 12 steps; it counts down by itself. A tile is never both (marking one takes the other off). Stored as `oneWay` on the tileset, optional, so older projects need no change.
- **`path_find(x1, y1, x2, y2, cell=16)`**: the points of a way round every solid tile and solid instance on a grid of `cell` px, by A* with diagonal steps that never cut a corner. [] when there is no way, or either end is in a wall. For games seen from above. The instance asking isn't an obstacle; a room over 250 000 cells is refused rather than frozen.
- Tests: `src/python/paths.test.ts` (8, real Pyodide); `e2e/tiles.spec.ts` marks tiles one-way and back; the codegen test sends `oneWay`. 12 sabotage cases, all caught.

### 12c — Pausing, camera zoom, parallax down, rooms that remember ✅
- **`game_pause(paused=True)`** and **`game_paused()`**: nothing moves, animates, counts down (alarms, flashes, `drop_through`), collides or gets mouse clicks, particles and weather hang where they are, and tweens wait. Step, Begin/End Step and key events run only for instances with **`self.ignore_pause = True`** (a pause menu), which also keep moving. Everything is still drawn. `game_restart()` starts unpaused.
- **`camera_zoom(zoom=1, steps=0)`**: 2 shows half as much, twice as big, about the middle of the view (a followed instance stays in the middle), at once or eased over `steps`. `view_width`/`view_height`, the mouse, following and the room's edges all use the zoomed view; the window and Draw GUI don't change. Lights scale with it. A new room starts at 1.
- **Parallax down**: a background layer's **Parallax down** (`parallaxY`; absent = the same as across, as before) and two new fills, **Repeat across only** / **down only**, and an **Offset x / y**. A strip of hills now slides sideways and stays at one height on the screen — what Thornwood had to draw by hand.
- **Rooms that remember** (the room's **Remember how it was left**): leaving one parks its instances — the same Python objects, so references between them still work — with their state, and its tile layers as they are; coming back puts them in again with no Create event, and Room Start runs. A reference kept to a parked instance reads where it was (it's a ghost while parked). `room_restart()` and `game_restart()` start it afresh. Found while testing: parked instances stayed on the event lists (`_reap` tidies only when something was destroyed), so coming back listed them twice; `_prune` now runs after parking.
- Tests: `src/python/rooms12.test.ts` (8, real Pyodide); `e2e/rooms.spec.ts` reads a strip repeated across only, at its offset, and the room drawn bigger by zoom; the checkbox; codegen sends the new fields. 22 sabotage cases, all caught.

### 12d — Touch controls, a debugger, flipped and animated tiles ✅
- **`touch_controls(show=True, buttons=('space', 'x'), always=False)`**: arrows bottom-left and up to 4 buttons bottom-right, over the game, each holding its key while a finger is on it — a keyboard game plays on a touchscreen unchanged, several fingers at once. Shown only on a touchscreen unless `always=True`; `touch_controls(False)` hides them. In the editor, published games and exports alike (the host draws them; Python asks with the frame's commands).
- **The debugger** (with **Debug** ticked): **❚❚ Freeze** stops the game's steps where it is (still drawn), **Step** takes one, **▶ Go on** carries on; and **click an instance** to see inside it — its own variables, its built-in properties and `global_vars`, kept up to date three times a second. Separate from `game_pause`, which is the game's own.
- **Flipped and turned tiles**: the tile palette's **⇋ Flip**, **⇵ Flip** and **↻ Turn** change the brush (a block of tiles turns as a whole). A painted cell keeps them in bits above its tile number (`game.ts` `TILE_FLIP_X`…); only the picture changes — collisions, `tile_at` and paths go by the tile. Flips and turns compose as the renderer draws them (scaled, then turned), so the brush shows what the game draws.
- **Animated tiles**: the tileset's **Animated tiles** (+ New animation, click its frames, fps). Paint the first frame; the game shows each in turn, all in step. Kept with the tiles when a tileset's picture is replaced.
- Tests: `e2e/feel.editor.spec.ts` (touch moves the coins Player and stops when let go; the debugger shows the Player's variables updating, and freezing/stepping moves it exactly once); `e2e/tiles.spec.ts` reads a tile painted upside down and its animation cycling; unit tests for brush transforms, flagged tiles colliding, remapping flags and frames. 17 sabotage cases, all caught.

### 12e — A free art library ✅
- **Add a sprite → Free art library…**: Kenney's **Pixel Platformer**, **Tiny Dungeon**, **Tiny Town** and **Pixel Shmup** (kenney.nl), all CC0 — public domain, free for any game, published or sold, credit optional. 100 KB in all, in `frontend/public/library/kenney/`, each pack with its own `License.txt`.
- Choose a pack, then click cells of a sheet — in the order they should play, shift-click for a run — and **Add as a sprite** (its box fitted, 8 frames a second); or **Add the sheet as a tileset**, cut at its own tile size. Either opens at once.
- Tests: `src/library/library.test.ts` (every listed picture there, a whole number of cells, every licence CC0); `e2e/sprites.spec.ts` makes a 4-frame sprite from a run and a 132-tile tileset. 3 sabotage cases, all caught (one showed the run test was too short to tell a run from two clicks).

## Phase 9½ — Game feel ✅ (2026-10-26, waiting for review)

The phase planned in October "so student games can look and feel like GameMaker's showcase", built before the showcase platformer that will use it. Everything is in a new **Effects** category of the catalog, so it's in the docs, the blocks palette, event sheets and autocomplete.

### Done

- **Particles** (`engine/effects.ts`, drawn by Pixi ParticleContainers):
  - `particles(x, y, count, color, speed, size, life, gravity, spread, direction, shape, depth)`; a list of colours picks one per particle.
  - `effect("explosion" / "sparkle" / "dust" / "smoke" / "confetti" / "hit", x, y, color, scale)`: ready-made bursts.
  - `weather("rain" / "snow", amount)` across the screen.
  - `particles_clear()`.
  - At most 4000 particles, so a game never slows to a crawl.
- **Hits**:
  - `hit_pause(steps)` freezes the whole game, still drawn; keys pressed meanwhile aren't lost.
  - `self.flash("white", 6)` draws the sprite as one colour.
  - Both go with the existing `camera_shake`.
- **How a sprite looks**: `self.image_blend` (tint), `self.blend_mode` ("add" for fire and magic), `self.outline` and `self.glow` (a colour, or None).
- **Lighting**: `lighting(darkness, color)` darkens the room, and `light(x, y, radius, color)` each step cuts light out of it with a soft coloured glow. The score in Draw GUI never goes dark.
- **The screen**:
  - `screen_effect("crt" / "vignette" / "grayscale" / "sepia" / "pixelate")`.
  - `screen_flash(color, steps)`.
  - `screen_fade(to, steps, color)`, which lasts across rooms for fade-out / change room / fade-in.
  - `draw_set_alpha(alpha)` for see-through drawing.
- **Tweens**: `tween(self, "y", 100, 30, "out_bounce")` on anything with a number (global_vars too), `tween_stop`, and `ease(name, t)`. There are 16 easings: quad, cubic, sine, back, bounce, elastic.
- **Dialogue**: `say("text", name="Owl")` types a line out in a box at the bottom. Space, Enter or a click goes on, and the key that starts a line never skips it. Also `dialogue_open()` and `dialogue_clear()`.
- `game_restart()` starts all of it over. A new room starts in daylight with no weather or particles; a screen effect, being the game's whole look, stays.
- Five more colour names: cyan, magenta, pink, gold, brown.

### Found and fixed along the way

- **A room's Create events lost their effects**: the room change was applied after them and wiped them (a torch lit in the first step went out at once). Found by the drawing test; now the room changes first.
- **The outline and screen shaders failed to compile** (a uniform at two precisions) and silently drew nothing. They are now high precision throughout.
- **Checks timed by the clock failed on a busy computer**: "after 1 second holding right" now means a second of the *game's* steps, however long that takes. Five browsers at once in the tests showed it; a slow Chromebook in class would have too. It's in 11a's checks, now steady.
- The old camera test waited a fixed 200 ms for the game. It now polls.

### Tests

```
cd frontend
npm test                      # Vitest: 236
npm run e2e                   # Playwright: 65 editor tests + 17 account tests (4 opt-in, skipped)
../backend/.venv/bin/python ../backend/tests/test_server.py   # 345 server checks
python3 scripts/sabotage.py   # 430 deliberate bugs
```

- **`src/python/feel.test.ts`** (22, real Pyodide): particles move and die, the cap, effects and misspellings, weather and rooms, Create events' effects surviving, lighting and per-step lights, screen effects, hit-pause (and keys during it), flash countdown, the four looks, tweens (landing exactly, global_vars, destroyed targets, errors), every easing 0→1, dialogue typing and advancing (and the same key not skipping), fades, alpha, restart.
- **`e2e/feel.editor.spec.ts`** reads the game's own pixels: flash, outline, tint, particles, lighting, a screen effect, and the dialogue box are really drawn.
- A unit test: checks wait for game time on a slow computer.
- 23 new sabotage cases, each caught.

### After review: fixes from trying it

- **Deleting an assignment was a 500 on Render.** Rows pointing at it (its game, its questions' keys…) weren't all deleted first, and Postgres refuses that. The tests' SQLite never noticed, because SQLite ignores foreign keys unless asked. Now:
  - every table that refers to an assignment is cleared first, and the same for **deleting a class** (its random events and visits would have failed the same way)
  - **the tests' database enforces foreign keys**, as Postgres does, with a server check that it does.
- **The code cursor was invisible on the dark theme.** CodeMirror draws its own cursor, near-black unless told otherwise; the event-sheet boxes had the same problem. A test now checks it's light, and was watched to fail. My first fix used the wrong class name and changed nothing; the test caught that.
- **The Add event menu had no way out** but picking an event: it now closes with ×, Escape, or a click away.
- **Spotlights in an assignment's notes**: a `highlight: <name>` line on a slide rings that part of the editor while the slide is open, as in tutorials. The notes editor warns about a name it can't point at, and `#/help/checks#spotlights` lists the names. Found on the way: a `highlight:` line inside a code block was taken out too (in tutorials as well); it's code, so it's now left alone.
- The assignment's page has a **✎ Notes** button that goes to its notes editor.
- Tests now: Vitest 237, Playwright 81 (+4), server 348, sabotage 436.

### Known issues and gaps

- Lights and glows draw in the room; a light on a moving camera follows it, but lights aren't blocked by walls (no shadows).
- Effects are WebGL shaders: every Chromebook has WebGL, but a browser with it turned off draws the game without them.

---

## Phase 11b — Tutorials ✅ (2026-10-26, reviewed)

Built on 11a, as agreed: the tutorial panel **is** the Notes tab, steps are **strict**, a tutorial assigned to a class **is an assignment** whose notes are the tutorial, and **tutorial code can't be copied** (no Copy button; code can't be selected).

### Done

- **The format** (`src/tutorials/tutorial.ts`):
  - A header (`title`, `level`, `time`, `starter`, `description`, and `locked: no` to let students skip), then one step per `---`, exactly as notes are cut into slides.
  - A step has ` ```check ` blocks in the check language, and a `highlight:` line naming part of the editor.
- **In the editor**, the Notes tab shows a tutorial one step at a time: "Step 3 of 8", a progress strip, the step's words and code, its checks with **✔ Check my work** (game checks play in the game pane), and Back / Next.
  - **Next stays locked** until the step's checks pass, or the student passed them before.
  - A step's **spotlight** is a pulsing ring round the part of the editor it's about. It never blocks a click and goes at the first one.
- **Progress lives in the game** (`Project.tutorial`), so it saves offline and signed out like any change. A reload carries on, and the library reads it from the games.
- **The library** (`#/tutorials`, **Learn** in the top bar):
  - Shelved by level (the spec's five).
  - Each tutorial shows not started / step k of n / finished ✓, with Start or Resume. Start builds its starting game.
  - Teachers get **Write a tutorial**, Edit on their own, and **Assign to…** a class.
- **Writing one** (`#/tutorials/edit/…`): the markdown with a step-by-step preview, warnings for any check GameIDE can't read or spotlight on nothing, who can see it (only me / my classes / everyone, admins only), Try it, and Delete.
- **Assigning** makes an assignment from the tutorial's starting game with the tutorial as its notes. Its checks are what Check all checks and count toward the grade. The results page shows each student's step.
- **XP**: 2 for each step with checks passed (once ever), 20 for finishing (once). Only for tutorials the student can open.
- **The four starters**, each from a starting game made for it:
  - **Your First Game** (8 steps): sprite, object, room, arrow keys.
  - **Collect the Coins** (6): collisions, score, a HUD, sound. It starts from the maze with no scoring.
  - **Simple Platformer** (7): speed, `move_and_collide`, gravity, jumping, coins. It starts from the level with a still Player.
  - **Blocks to Python** (7): an event in blocks, its Python, then turned into Python.
- New check: `Player.step is written in blocks` (or python, or an event sheet).

### Tests

```
cd frontend
npm test                      # Vitest: 213
npm run e2e                   # Playwright: 64 editor tests + 17 account tests (4 opt-in, skipped)
../backend/.venv/bin/python ../backend/tests/test_server.py   # 345 server checks
python3 scripts/sabotage.py   # 407 deliberate bugs
```

- Unit tests:
  - the format
  - the problems it reports
  - **every built-in tutorial**: it reads cleanly, its starter exists, all its checks are readable, all its spotlights are real, and it never says "copy"
  - **every spotlight target is still in the editor**
  - step counts match the server's (shared cases).
- **26 new server checks**: sharing (private / classes / site, admins only for site), only its author edits, step XP (once, only steps with checks, finishing, no steps that aren't there, no sneaky paths), an assigned tutorial's checks graded, progress on My Games and the results, the files served.
- **`e2e/tutorials.editor.spec.ts`**:
  - **"Your First Game" done the whole way through**, as a student would: each Next locked until its check passes, a check failing with its reason first, the spotlight on the Sprites +, step 6's checks playing the game holding the arrow keys, finished, a reload carrying on, and the library saying Finished ✓.
  - Code can't be selected.
- **`e2e/tutorials.spec.ts`**: a teacher writes one and shares it with a class; the student does it and gets the XP; the teacher assigns a built-in one and sees "step 3 of 8".
- 19 new sabotage cases, each caught. Along the way:
  - **Flask didn't serve the built-in tutorials** (found by the account test; the editor-only tests' static host hid it).
  - The library crashed on a static host with no API.
  - Three cases were fixed: one sabotage didn't compile, one was aimed at the wrong check, and one check crashed instead of failing.

### Known issues and gaps

- Only **Your First Game** is played through end to end by a test. The other three's checks are all readable and their spotlights real, and Collect the Coins' first game check is the one 11a's test runs on the same maze. Playing each through once yourself is worth it.
- Spotlights point at what's on screen. If the part isn't open (a tab not chosen), there's no ring. The step's words still say where.
- A tutorial's step XP trusts the page (the checks run in the browser), like Check my work; the most a faked claim takes is 2 per step and 20 a tutorial.
- Tutorials can't hold questions yet (they can, as an assigned tutorial's notes are notes, but the step view shows only words and checks).

---

## Phase 11a — Notes, questions and tests ✅ (2026-10-26, reviewed)

Phase 11 is split like Phase 9: **11a** builds the Notes tab, questions and the check language; **11b** builds tutorials on them (library, strict steps, spotlights, authoring, assigning, the four starters). Agreed: the Notes tab is the tutorial panel, steps are strict, a tutorial is an assignment, and **tutorial code can't be copied**.

### Done

- **The Notes tab**, beside Console and Docs, on an assignment's game. The editor's layout is unchanged; the tab appears only when there are notes, and the editor opens on it.
  - Markdown, cut into slides at `---` lines (← 3 / 7 →, remembered per assignment).
  - Sanitised with DOMPurify: no forms, no inline style, links open in a new tab.
  - Pressing Play keeps the notes open, since a step and the game are meant to be read together. An error during a check goes to the Console without hiding the results.
  - **Code in notes can't be selected**: typing it is the exercise. It's a speed bump, not a lock, like PyIDE's live pane.
- **Questions**: PyIDE's ` ```quiz ` formats exactly (choice, short answer, blanks, match, long). `quiz.py` is copied unchanged from PyIDE, and the questions use PyIDE's tables.
  - One try, marked at once, part marks for blanks and matches.
  - **The answers never leave the server**: the student's editor gets the notes redacted. That's the one exit, and a leak check opens it, along with every other route a student has.
  - Long responses are cleaned when stored and when shown, and you mark them on the assignment's page.
  - XP as in PyIDE: points × 10 per question, plus a bonus for answering them all.
- **Tests**: a ` ```tests ` block in the notes, in GameIDE's **check language**:
  - Existence: `object Player exists`, `Player has sprite`, `Player has event step`.
  - Code: `Player.step uses keyboard_check` (or `avoids`), `room Level1 has 3 Coin`.
  - Running the game: `game runs 2 seconds without errors`, `after 1 second holding right, Player.x increased`, `after 2 seconds, <any Python>`.
  - Points per line, as in PyIDE.
  - **Check my work** plays the student's game in their own game pane, holding keys as the check says, and marks each line ✓ or ✗ with why. It's feedback, and pays a little XP once per test.
  - **Check all** on the assignment's page runs every turned-in version in a game hidden in your browser. That's the result that counts, at 10 XP a point. A check older than the student's last turn-in shows ⟳.
- **Grades** are your score plus the questions plus the checked tests (`backend/grades.py`, PyIDE's rule). The total is on the results page, on the student's class page, for quests, and sent by Classroom's Sync. With no points set, earning everything in the notes is full marks.
- **The assignment's page** has a notes editor with the students' view beside it, flags any check it can't read, and offers "Start from an example". It also has Questions, Tests and Total columns, and the long answers to mark.
- **`#/help/checks`** lists every question format and check. Its examples are tested to be ones GameIDE reads.

### Tests

```
cd frontend
npm test                      # Vitest: 208
npm run e2e                   # Playwright: 62 editor tests + 16 account tests (4 opt-in, skipped)
../backend/.venv/bin/python ../backend/tests/test_server.py   # 319 server checks
python3 scripts/sabotage.py   # 388 deliberate bugs
```

- **Questions and tests are read the same in Python and TypeScript.** `src/notes/parse-cases.json` is read by both Vitest and the server checks.
- **42 new server checks**, covering:
  - the leak checks
  - one try, marking, part marks, cleaning (also as stored), practice for the teacher, XP and the all-answered bonus
  - marking a long answer
  - a student's check keeps only the notes' tests at the notes' points, pays once, and counts for nothing
  - the teacher's check counts and pays once, only for turned-in work, and goes stale after a re-turn-in
  - totals on every page, and notes-only full marks.
- **12 new unit tests**: slides, notes split into pieces, every kind of check against a project, game checks against a fake game, and the help page's examples.
- **`e2e/notes.spec.ts`**:
  1. The teacher writes notes.
  2. The student opens on the Notes tab, can't select its code, answers the question, and presses Check my work, which plays the coins game holding keys: 5 ✓ and 1 ✗ with its reason.
  3. The student turns it in, and the teacher's Check all puts 6 / 7 and the total on the page.

  While writing it, the engine was right and the test wrong: holding left *does* move the player 4 pixels to the wall.
- 24 new sabotage cases, each caught. Three found weak checks:
  - a long answer cleaned only on the way out
  - a "prefix" case the test never had
  - one sabotage that didn't compile.

### After review: a favicon, and GameIDE's own name

- **GameIDE's mark** is a pixel cartridge with one of the badge creatures on its label, the cartridges of My Games and the badges in one picture. It's drawn once as a grid in `scripts/make_logo.py`, which writes the favicon (SVG, a 32px PNG, a phone icon) and the logo's cells.
  - It's on every page and on published games' play pages.
  - It's in HTML5 exports' file list, so an exported game carries it.
- **The name in the top bar** is the mark, "Game" in bold, and "IDE" as a green chip of code. That replaces microStudio's two-tone word.
- 1 e2e test and 1 server check; 2 sabotage cases, both caught.

### Known issues and gaps

- **PyIDE, WebIDE and FlaskIDE load DOMPurify 3.2.4** from the CDN, which has published XSS advisories (fixed in 3.4.17, which GameIDE uses). Worth updating there; I haven't touched them.
- A check plays the game for 10 seconds at most, and holds keys rather than clicking.
- Long responses are a plain box (paragraphs kept), without PyIDE's small formatting toolbar.
- Slide themes (`theme: chalkboard`) aren't in GameIDE's notes yet.

---

## Phase 10b — XP ✅ (2026-10-26, reviewed)

Agreed: XP now, then a Phase 11 that brings the notes tab, questions and tests along with the tutorials.

**One total per person, across all four editors.** GameIDE joins PyIDE's XP rather than copying it.
- The rules are `xp.py`, now byte-identical in four repos. Its header says so in all four, and PyIDE's CLAUDE.md does too.
- The rows are the shared tables: `xp_awards`, `shop_items`, `shop_requests`, `student_photos` and `class_events`.
- XP earned in GameIDE counts on a PyIDE leaderboard, and the other way round. Your token shop is the same shelf in every editor.

### Done

- **What earns XP in GameIDE:**
  - A **game that ran** for 5 seconds without an error earns `RUN_XP`, at most once per half hour of working time, and only when its code changed. This is PyIDE's rule:
    - Working time is now counted in GameIDE's idle check, as in PyIDE.
    - The page sends a hash of the code, never the code.
  - **Quests:** a "Quest reward" on an assignment pays once on full marks (a score reaching its points). Setting it pays everyone who already has full marks.
  - The **teacher's XP**: give or take with a reason, from the class's new **XP and tokens** page. You tick students, pick one of the programming-themed reasons or type your own. XP never goes below 0.
  - **Random events:** shown big for the projector and on the class's page for a day. Undo takes them back.
- **Students:**
  - An XP card at the top of Classes: avatar, level and title, progress bar, badges, tokens to spend, leaderboards (top five plus their own row) and open quests.
  - Their teacher's **token shop** with Ask buttons, and their requests.
  - "Hide me from the leaderboards".
  - **#/xp** lists every award, from every editor, with why.
  - XP from elsewhere **pops up** on any page, the editor included, and so does a run that paid.
  - **Avatars**: PyIDE's pictures, unlocked by level, or **their own photo once a teacher approves it**.
- **Teachers:**
  - The **XP and tokens** page per class: roster with XP, level and tokens, Use a token, requests to approve or decline, photos to approve or reject, and the event history with Undo.
  - **Token shop** (`#/shop`): your shelf, editable, with items taken off it rather than deleted.
  - Each class's page has its **leaderboard** (and an all-classes one once you have two classes) and marks quests.
- Leaderboards show first name and last initial, never an email.

### Tests

```
cd frontend
npm test                      # Vitest: 196
npm run e2e                   # Playwright: 62 editor tests + 15 account tests (4 opt-in, skipped)
../backend/.venv/bin/python ../backend/tests/test_server.py   # 277 server checks
python3 scripts/sabotage.py   # 364 deliberate bugs
```

- **57 new server checks**, covering:
  - run XP (not before the working time, not twice inside it, not for the same code, never for a teacher, working time counted as the student works)
  - the teacher's XP (reason shown, only their own class, never below 0)
  - one total with PyIDE's XP included
  - leaderboards (names only, hidden students off, closed to outsiders)
  - quests (short of full marks pays nothing, full marks once, setting the reward pays early finishers)
  - avatars (level locks)
  - photos (no one sees one until approved)
  - the shop (no asking past your tokens, only the class's teacher approves, approving spends, off-shelf items hidden)
  - events and Undo
  - every avatar's picture present.
- **`e2e/xp.spec.ts`**:
  - The teacher gives XP and it pops up for the student. The student picks an avatar, which shows on the leaderboard, asks for a shop item, and the teacher approves it. A random event shows big and on the class's page.
  - A game that runs is claimed for XP (the server's answer is stubbed: it pays only after half an hour of work). A game stopped at once isn't claimed.
- 25 new sabotage cases, each caught. Four found weak checks that passed for the wrong reason; all four were fixed:
  - a second run was refused because two awards shared a minute, not by the time check
  - the "runs aren't news" check never had a run in range
  - two editor sabotages didn't compile.

### Known issues and gaps

- PyIDE's **editor themes** for sale in the shop aren't offered here: they change PyIDE's editor only.
- XP for questions and tests arrives with Phase 11, as agreed.
- The badges are PyIDE's, including programming titles like "List Wrangler" (they're shared, so one set for all four).

---

## Phase 10 — Classrooms ✅ (2026-10-26, reviewed)

Built the way PyIDE's classes are, on the tables PyIDE made and shares (`classes`, `enrollments`, `class_items`, `assignments`, `submissions`, `classroom_links`, `classroom_posts`), every row carrying `app = "gameide"`. So there are no join codes: a class's students come from its Google Classroom roster, or are typed in by email.

### Done

- **Classes** (`#/classes`, a Classes button in the top bar when signed in).
  - A teacher makes one class per period: from a Google Classroom class (its students come with it), or by name, adding students by the email they sign in with.
  - A student sees the classes whose roster has their email. Only GameIDE's own classes are listed; never PyIDE's, WebIDE's or FlaskIDE's.
  - Google Classroom: Connect, bring a class in, Sync roster. This is PyIDE's connection, with its own token, since each editor connects separately. The token is encrypted with `SECRET_KEY`.
- **A class's page** (`#/class/<id>`).
  - The teacher sees its assignments in their own order (↑ ↓), group headings, and Hide/Show, Link, Edit starter, Copy to another class, Archive and Delete.
  - Below that: the roster, the class's **publishing switch** (auto-approve, moved here from Approvals) with links to Approvals and the class gallery, then Rename and Delete class.
  - A student sees the same page minus hidden and archived assignments, with Start/Open, the due date, whether they turned it in, their score, and new comments.
- **Assignments.**
  - New assignment: pick one of your games, plus title, points and due date. The **starter is a copy**, so you can keep changing your own game. It's kept off My Games and opened with Edit starter.
  - The link `/a/<slug>` gives each student **their own copy** the first time and the same game every time after. It's an ordinary game of theirs, on My Games too, and a game deleted by mistake comes back.
  - Hidden and archived assignments can't be started; a game already started still opens.
  - An assignment students turned in can't be deleted, only archived. Deleting a class archives its assignments.
- **Turning in.**
  - **Turn in** is in the editor's top bar, on assignment games only. It saves first, then freezes the game as it is: a version in History called "Turned in".
  - The student carries on; "Turn in again" appears once they change it.
- **The teacher's results** (`#/assignment/<slug>`).
  - Everyone on the roster: their game, when they last changed it, what they turned in and when (and how many times), a score box, and comments.
  - **Open and play** opens a student's game, or the version they turned in, **read only in the real editor**. The teacher can look at every event and press Play. Changes they try are never saved.
  - **Copy to demo** (also **Copy to my games** in the editor) is a copy of the student's game in the teacher's own games, to show the class.
  - Work never turned in can be scored too: that freezes it, so a score always points at what it was for.
- **Comments**: the teacher comments on a student's game, from the results or the editor, and the student replies from the editor's Comments button. New ones are counted on both sides.
- **Google Classroom grades**: **Post to Classroom** creates the coursework with the `/a/` link, the points and the due date (optionally as a draft). **Sync grades** sends scores as draft grades, naming any student it can't match.

### Tests

```
cd frontend
npm test                      # Vitest: 191
npm run e2e                   # Playwright: 62 editor tests + 13 account tests (4 opt-in, skipped)
../backend/.venv/bin/python ../backend/tests/test_server.py   # 220 server checks
python3 scripts/sabotage.py   # 337 deliberate bugs
```

- **96 new server checks**, most of them **who may see what**:
  - a class's page only to its teacher and roster
  - a student's game only to them and their assignment's teacher, read only (that teacher can't save over it or add files)
  - results, scores, Sync and duplicating only for the assignment's teacher
  - another editor's classes never.
- They also cover starters as copies, the same copy every time, frozen turn-ins, hidden and archived assignments, comments, and ordering.
- Classroom runs with Google replaced, so nothing reaches the network. The checks cover connect (a forged callback refused, the token encrypted), bringing in a class, roster sync (a student who left is dropped), posting (link, points, due date) and grade sync.
- **`e2e/classes.spec.ts`** covers the whole path in two browsers:
  1. The teacher makes a class, students and an assignment.
  2. The student starts it, renames it and turns it in, and the link opens the same game again.
  3. The teacher opens it read only, plays it, comments, scores and copies it to demo.
  4. The student sees the comment and the score, and replies.

  It also checks that an outsider can't open the class or start a hidden assignment.
- 27 new sabotage cases, each run and caught. Two found checks that **crashed instead of failing**; both were fixed.

### After review: GameIDE's own look, and a licence

- You confirmed that classes stay under **Classes** in the top bar and that Approvals stays its own page.
- **My Games** is GameIDE's own design now, not microStudio's:
  - games are cartridges on a shelf: the picture on the label, the name and "changed today" under it, and Export, Clone and Delete along the bottom
  - **New game** is the first slot
  - Import is a small button beside the title.
- **Each game gets its own picture**: a game with no "icon" sprite shows a pixel badge made from its id. It's mirrored like a sprite and has its own colour, and it's the same every visit. This replaces the one gamepad every card carried. `store/gameBadge.ts`, with 3 tests and 2 sabotage cases.
- **The home page's hero** is a little level: a pixel grid behind it, ground tiles along the bottom, the editor's screenshot tilted and lit, and a row of hopping badges over the headline (still for reduced motion).
- **MIT License** (`LICENSE`, `package.json`). README says the bundled libraries keep their own licences: Pyodide MPL 2.0, Blockly Apache 2.0, the fonts OFL / Ubuntu Font Licence.
- Tests now: Vitest 194, Playwright 71 (+4 opt-in), server 220, sabotage 339.

### Known issues and gaps

- ~~Your step: add the Classroom callback to the OAuth client~~ — done by the user, 2026-10-26.
- Classroom is tested against a fake Google, not yet the real one. It is PyIDE's code, which works with real Classroom.
- **Students find their classes under Classes in the top bar**, not under their name menu as in PyIDE. Say if you'd rather have them in the menu.
- Changing a due date after posting doesn't change it in Classroom; PyIDE can't do that either.
- An assignment posts to its own class's Classroom course only. One assignment per class, so that's the only one.
- Comments are on the whole game, not on a line or an object.
- Approvals stays its own page (reached from each class page) rather than a tab on it: it lists every student's game across classes, and an admin uses it too.
- PyIDE features beyond the spec aren't here: live lessons, questions in notes, XP, tests, attendance and the view-only class link.

---

## Phase 9c — Steam build kit ✅ (2026-10-26, reviewed)

As agreed: a build kit (one command on a computer with Node), achievements later.

### Done

- **Export → Steam (desktop)** downloads a kit: the game as an Electron desktop app, the way GDevelop makes Steam builds.
  - `npm install`, then `npm run steam`, makes `steam/windows`, `steam/mac` (on a Mac: one app for Intel and Apple silicon) and `steam/linux` (Steam Deck too). Each folder is what one Steam depot uploads.
  - `npm start` plays it right away, without building.
- **The app:**
  - It's the HTML5 player and the game, fully offline, in a window titled with the game's name.
  - It starts **full screen**; F11 switches. There's no menu bar, but Cmd+Q still quits on a Mac.
  - The game **starts by itself**: no Play button, since a desktop app may make sound from the start.
  - Save files stay on the player's computer between launches.
  - The game is served on its own `app://` scheme with the cross-origin isolation headers, so a stuck loop can still be stopped at its line, as in the editor. (file:// pages can't run the game's worker.)
- **The README** walks through building, then Steamworks: depots, launch options (the executable names are in a table), uploading with the web uploader or SteamCMD, and updating.
- Electron 44.7.0 and @electron/packager 20.3.0 are pinned, so a kit builds the same way later.
- The player learned `?autostart` (for the app); the HTML5 export and the kit share one list of the game's files.

### Tests

```
cd frontend
npm test                      # Vitest: 191
npm run e2e                   # Playwright: 62 editor tests + 11 account tests (4 opt-in, skipped)
../backend/.venv/bin/python ../backend/tests/test_server.py   # 124 server checks
python3 scripts/sabotage.py   # 310 deliberate bugs
```

- `e2e/steam.editor.spec.ts`: the kit's contents (the game, `main.js`, the pinned versions, the README), on every run.
- With `RUN_STEAM_KIT=1`, the same file installs the kit's Electron and **plays the exported game in the real desktop app**: it starts with no click, is cross-origin isolated, and is titled with the game's name. With `RUN_STEAM_BUILD=1` as well, it also runs `npm run steam` and checks the folders. Run both for this phase: the kit built Windows, Linux and a universal Mac app, and the **packaged** Mac app played the game.

### Known issues and gaps

- **Steam achievements** aren't in it yet (agreed: later, once a game is on Steam).
- The apps carry Electron's icon (Steam shows your store and library art). The README says how to set your own.
- The Mac app isn't signed by Apple. It runs from Steam; a downloaded copy needs right-click → Open.
- The apps are 300–400 MB on disk per platform (about 100 MB to download: Steam compresses). That's Electron, as for every Electron game on Steam. The game itself is about 20 MB of it.

---

## Phase 9b — HTML5 export and publishing ✅ (2026-10-26, reviewed)

### Done

- **Export → HTML5 game:** a .zip that plays on its own, on itch.io (upload it as an HTML project) or in any folder of any website.
  - Inside: the player page, its files, Pyodide, and the game: `game/project.json` plus its pictures, sounds and fonts.
  - The README says how to put it online, and how to try it on your own computer (`python3 -m http.server`; double-clicking index.html can't work).
  - **Export → Project** is the old .zip, for importing into GameIDE again.
- **One small player**, used by both the export and published games. A game starts on a click: browsers only allow sound after one, and it gives the game the keyboard. The editor's build now uses relative paths, so the player works from any folder.
- **Publish**, in the editor's top bar:
  - Choose a title, a description, the name shown (your first name by default, or one you choose; never an email), up to three kinds (platformer, puzzle…), whether others may remix it, and who can play it.
  - It saves to your account first, then publishes that as a **snapshot**: you keep working, and players see the new version only when you **Publish again**.
  - **Unpublish** takes the link down.
  - **The picture:** with the game running, "use what the game shows now" makes the picture Explore shows.
- **Who can play:**
  - **Anyone with the link:** signed out too.
  - **My class:** members of the class, its teacher and admins, after signing in. It's in the class's **gallery**. Only **GameIDE's own classes** count, the ones a teacher brings into GameIDE, as each editor has its own. A student's PyIDE or WebIDE class never shows up here (fixed after review: at first every editor's classes were listed).
  - **Everyone, on Explore:** a student's game waits for a teacher's approval first; the link works meanwhile. Publishing again puts it back in the queue, so an approved game can't be swapped for something else. A teacher's or admin's goes straight up, and a class can be set to approve by itself.
- **The play page** `/play/<id>`: the game, its title and author, plays (counted once per visit), likes, **Remix** (copies it into your games, crediting the original, if its author allows), **Report**, full screen, and **Install**, which adds it as an app with its own window and icon.
- **Explore** (on the front page): approved public games, Featured / Newest / Most played, search, and a filter by kind. Plus a gallery page for each of your classes.
- **Approvals** (teachers and admins, on the front page):
  - games waiting for Explore (Approve / Not for Explore);
  - reported games with their reasons (Take down, with a note the student sees, or Nothing wrong);
  - every game your students have published (take down or restore);
  - and each of your classes' auto-approve switch.
  - Admins see every game and can **Feature** games for Explore.
- **Admins** are `ADMIN_EMAILS`, an environment variable like `TEACHER_EMAILS`, so nobody can make themselves one.

**To do on Render:** add `ADMIN_EMAILS` (your email, comma-separated for more) to the service's environment. Until then nobody is an admin; teachers still approve their own students' games. The new tables are made on first start.

### Tests

```
cd frontend
npm test                      # Vitest: 191
npm run e2e                   # Playwright: 55 editor tests + 11 account tests
../backend/.venv/bin/python ../backend/tests/test_server.py   # 118 server checks
python3 scripts/sabotage.py   # 301 deliberate bugs
```

New:
- **Server checks (56 new)** for every publishing rule:
  - who may play unlisted, class and public games;
  - the gallery, the approval queue and who may approve;
  - republishing going back into the queue, auto-approve, and teachers skipping the queue;
  - snapshots, plays, likes, remixes with credit, and remixing refused;
  - reports, take-downs and restoring, featuring, unpublishing;
  - and no email anywhere on a play page.
- `e2e/publish.spec.ts`: the HTML5 export downloaded, unzipped and played from **another site, in a folder of its own**, with all of its own files loaded.
- `e2e/published.spec.ts`, against the real server:
  - a link played signed out, with its title and play count and no email;
  - a public game approved by an admin, then on Explore with its picture, then remixed;
  - a report, a take-down, and the note the student sees;
  - the install manifest.

### After review: the home page and My Games

The editor's layout stays exactly as it is. The pages around it changed:
- **The home page** (`#/`) is laid out like gdevelop.io, in GameIDE's fonts and colours: a big "Make your own game. Code it in real Python." with **Start your game now** and **Explore games**, a screenshot of the editor, games made with GameIDE (once there are some on Explore), the three ways to write a game (Python, blocks, event sheets, each with a screenshot), what GameIDE gives a game, how sharing works, and a last call to start. Everything it says is something GameIDE does now. The screenshots are of GameIDE itself, made by `e2e/home-images.editor.spec.ts` (`MAKE_HOME_IMAGES=1 npx playwright test home-images`).
- **My Games** (`#/games`) is laid out like microStudio's My Projects:
  - a big title, green **Create New Game** (opens the templates), blue **Import Game**, and a search box;
  - a card per game, with its name, its picture, a size pill, a pill saying how it's published, and blue **Export**, green **Clone**, red **Delete**.
  - The picture is the game's sprite named "icon", as in microStudio, or a pixel game controller.
- **A bar across the top** of every page but the editor: the GameIDE name, then Explore, Create and (for teachers and admins) Approvals, each an icon over a word as in microStudio.
- The editor's GameIDE link now goes back to My Games.

**Also fixed:** a sheet's `sound_play` (or `draw_set_font`) started with an empty name instead of one of the game's own sounds or fonts.

### After review: microStudio's look

The dark theme now follows microStudio's own stylesheets, read from its source (github.com/pmgl/microstudio):
- everything on one hue: a deep blue-teal gradient behind, steel blue for bars, tabs and whatever is selected;
- green for Play and other actions;
- a pastel colour for each kind of thing in the tree, with a matching bar beside what is open (scripts red, sprites yellow, tilesets green, objects cyan, rooms purple, sounds mint, fonts blue, settings pink);
- Source Sans and Ubuntu, bundled with the app so a school filter can't block them;
- code in Ubuntu Mono, in microStudio's Tomorrow Night Bright colours on black.

The light theme is unchanged.

### Known issues and gaps

- **GameIDE can't bring classes in yet.** That's Phase 10, done the way PyIDE does it. Until then there are no GameIDE classes, so "My class" is greyed out, there are no galleries, and teachers' Approvals lists are empty: only an admin can approve a student's game for Explore.
- **Installed games don't play offline.** I built offline play with a service worker, then found in tests (Chromium and real Chrome) that the game's worker loads Python past any service worker, so it was taken out rather than shipped half-working. Install gives an app window and icon; starting needs the internet. The Steam build (9c) packs everything locally, so it is offline by nature.
- **The HTML5 export holds every built file**, the editor's too (about 1 MB more zipped than the player needs). The game's worker is bundled out of sight of the build's file graph, so trimming the list risked a blank exported game.
- **The approval queue lives on its own page** for now; Phase 10's teacher dashboard will take it in.
- No comments on games, as the spec says for v1.

---

## Phase 9a — Sounds, gamepads, save files, fonts ✅ (2026-10-26, reviewed)

Phase 9 is in three parts, as agreed:
- **9a** (this): sounds, gamepads, save files and custom fonts.
- **9b:** HTML5 export and publishing, with the approval queue.
- **9c:** the Steam-ready desktop export.

### Done

- **A Sounds folder.**
  - Add a sound, then choose an MP3, OGG or WAV file (up to 8 MB, so a few minutes of music fits), or one of six **starter sounds**: coin, jump, hit, explosion, powerup, laser. They're made in code the 8-bit way, so no audio files live in the repo.
  - The sound editor plays it, shows its length and size, sets its volume, and has the Python to copy.
  - In Python: `sound_play("coin")` (with `loop=True` and `volume=`), `sound_stop("coin")` or `sound_stop()` for every sound, `sound_playing("coin")`, `music_play("theme")` (one music at a time: it replaces any playing) and `music_stop()`.
- **How sound works:** browsers give a worker no audio, so Python sends orders with each frame and the page plays them with Web Audio. Each sound is measured when the game starts, so `sound_playing` is worked out in Python from its length; nothing waits on the page. Stop, Restart and `game_restart()` silence everything.
- **Gamepads, up to four:**
  - `gamepad_check("a")`, `gamepad_check_pressed`, `gamepad_check_released` (buttons named as on an Xbox pad: a, b, x, y, lb, rb, lt, rt, select, start, ls, rs, up, down, left, right, home).
  - `gamepad_axis("left_x")`, from -1 to 1, with a dead zone so a worn stick rests at 0.
  - `gamepad_connected()`.
  - The page polls the pads while the game runs. A press between two steps still counts as pressed for one step, as keys do.
- **Save files:** `save_set("best", score)`, `save_get("best", 0)`, `save_delete`, `save_clear`.
  - They keep numbers, text, True/False, lists and dicts between plays, in the player's browser.
  - Values are copied in and out, so changing a list after saving it doesn't change the save. The limit is about 1 MB, and the error says so.
  - **Game settings** shows what the game has saved here, and **Clear saved data** resets it, for testing "first time playing".
- **A Fonts folder:** TTF, OTF, WOFF or WOFF2 files, previewed at four sizes with your own sample text. `draw_set_font("pixel", 24)` sets the font and size for `draw_text`; `draw_set_font()` goes back to the built-in font.
- **Everywhere at once:** the new functions are in the catalog, so they're in autocomplete and the docs, the blocks palette (new **Sound** and **Saving** categories, with pickers for sounds, fonts, gamepad buttons and sticks), and the event sheet pickers.
- **The templates use sound:** Collect the coins plays "coin"; the Platformer plays "jump", "coin" and "hit".
- **The server** accepts sounds and fonts, judged by their first bytes like pictures, with an 8 MB limit for a sound and 2 MB for a picture or font. The page applies the same checks before saving, so a file it accepts is never refused later.

The project format is now **version 8** (Sounds and Fonts folders). Older projects load unchanged.

### After review: names in quotes

`room_goto(Level2)` gave only Python's "name 'Level2' is not defined". Objects are Python names (each is a class) but rooms, sprites, sounds and fonts are text, and students mix them up. Such an error now adds what the name is and how to write it: *Level2 is a room. A room is named in quotes, as text: "Level2" — for example room_goto("Level2").*

### Found along the way

- **A font that failed to load was drawn in the browser's default font**, though its warning said "the built-in font". The renderer now uses a game font only if it really loaded, and the built-in font otherwise. The sabotage run found this: the font test passed even with fonts never loaded, because the fallback still looked different.
- **The docs pane had its own list of categories**, so new functions would have quietly gone missing from it. The docs, the blocks palette and the sheet pickers are now each checked against one list in the catalog.

### Tests

```
cd frontend
npm test                      # Vitest: 191
npm run e2e                   # Playwright: 54 editor tests + 7 account tests
../backend/.venv/bin/python ../backend/tests/test_server.py   # 62 server checks
python3 scripts/sabotage.py   # 277 deliberate bugs
```

New:
- `src/python/media.test.ts`, in the real Pyodide:
  - sound orders, `sound_playing` from length, music, and restart silencing;
  - gamepad held/pressed/released, taps, sticks and pad numbers, and the dead zone;
  - save values handed in, sent out only when changed, copied, refusing what JSON can't hold, and the 1 MB limit;
  - fonts in text commands;
  - starter sounds being real WAVs, file sniffing, and sounds and fonts in the built game and the project's assets.
- `e2e/media.spec.ts`:
  - a starter sound really starting through Web Audio;
  - a fake file turned away;
  - a pretend gamepad moving the player;
  - save data surviving a reload, then cleared;
  - a font file drawing differently from the built-in font (compared by screenshot, so a font that never reached the game would fail).
- Server checks for WAV, MP3, OGG and OTF uploads, a 3 MB sound accepted where a 3 MB picture isn't, and non-media refused.

### Known issues and gaps

- **No sound editing** (trimming, effects). Choose a finished file, or a starter sound.
- **Fonts aren't checked as fonts on the server** beyond their first bytes. A damaged font is skipped with a warning when the game starts and the text uses the built-in font.
- Sounds are decoded when Play is pressed, so a game with many long sounds takes a moment longer to start. Decoded sounds are kept between plays.

---

## Phase 8 — Event sheets ✅ (2026-10-26, reviewed)

As agreed: per-event sheets, explicit for-each instead of GDevelop's hidden picking, typed Python boxes, and sheets for creation code but not scripts.

### Done

- **An Event Sheet tab for every event**, and for creation code (in the same dialog as its blocks). The sheet is one method's body, so its subject is `self`; objects, inheritance, collision events with `other`, alarms and scripts all stay as they are.
- **Rows of conditions → actions.** Conditions are on the left, actions on the right, as in GDevelop.
  - A row with no conditions just runs its actions.
  - A row's conditions are all needed (`and`), or click **all (and)** to make any one enough (`or`).
  - **not** turns a condition around.
  - From a row's ⋯ menu: **sub-events** (nested `if`s), **Else** after a row (with conditions it's `elif`), **For each** inside, comments, move up/down, delete.
  - **Drag and drop** (added after review): drag a row by its ⋮⋮ grip, and its sub-events come with it. Drop on the top of another row to put it before, the bottom for after, the middle to make it a sub-event, or below the last row for the end of the sheet. A line or a dashed outline shows where it will land. A row can't go into its own sub-events, nothing goes inside a comment, and a drag is one undo step.
- **For each Enemy as e** is how a sheet works on other instances. The rows under it say `e.x`, `e.hspeed`, `destroy e`: the loop students will write in Python, in the open.
- **Pickers come from the catalog:**
  - Every function that answers True or False is a condition.
  - Every function called for what it does is an action.
  - Your scripts' functions are listed too.
  - Plus **Compare two values**, **Python condition**, **Set or change a value** (`=`, `+=`, `-=`), **Destroy an instance** (`other` to start with in a collision event), **Python line**, and **Trigger once**.
- **Trigger once** is GDevelop's favourite: true the first step the rest of the row is true, then not again until it has been false. It compiles to `self.once("…", condition)`, a small new method on every instance, documented with the other properties.
- **Every box is a small Python editor:**
  - It has the editor's highlighting and autocomplete. Inside the quotes of a name parameter, it suggests the project's objects, sprites, rooms, layers, keys or colours.
  - It's checked as you type (no Pyodide needed on the page): a red outline and a tooltip say "This isn't a Python value." A line box refuses `if`/`for`/`while`, since rows do those.
  - An Else with no row above it, or a for-each with a bad name, is flagged on the row.
- **The Python beside the sheet** is what a person would write: `if keyboard_check("right") and not place_free(self.x + 4, self.y):`, brackets only where `and`/`or` need them, `camera_shake()` while its arguments are the defaults, `pass` only where Python needs it.
- **Errors land on the row:** clicking a game error outlines the action (or row) that made the line, and marks the line in the Python.
- **Undo:**
  - Each box has its own typing undo.
  - Ctrl+Z anywhere else on the sheet (or ↶ ↷ in its toolbar) undoes the last change to the sheet. Typing in one box is one step.
  - The project's undo leaves sheets alone, as it does code and blocks.
- **The same rules as blocks:** empty code switches freely between Python, Blocks and Event Sheet. A sheet converts to Python once, after a warning. Python never becomes a sheet, and blocks and sheets don't turn into each other.
- **Renaming** an object or sprite changes it in a sheet's boxes and for-each rows.
- **Calls to your script functions follow them.** If a function gains or loses a parameter, its calls on a sheet get a box (starting at 0) or lose one when the sheet is next opened, as call blocks do.

The project format is now **version 7**: events and creation code can be sheets. Older projects load unchanged. Sheets are plain JSON (`eventsheets/sheet.ts`), easy for tutorial step checks to read.

### Tests

```
cd frontend
npm test                      # Vitest: 177
npm run e2e                   # Playwright: 49 editor tests + 7 account tests
../backend/.venv/bin/python ../backend/tests/test_server.py   # 53 server checks
python3 scripts/sabotage.py   # 248 deliberate bugs
```

New this phase:
- `src/eventsheets/sheet.test.ts`: the exact Python for and/or/not, no-condition rows, sub-events, else/elif, for-each, comments and Trigger once; the line map; the checks on what's typed; every catalog condition and action compiling in real Python with the arguments its boxes start with; Trigger once firing once and again after resetting, in a real game; renaming; moving rows (before, after, inside, to the end; never into themselves or a comment).
- `e2e/sheets.spec.ts`: dragging rows by their grips; building a sheet with the pickers and playing it with the keyboard; name suggestions inside quotes; nesting, else, for-each and comments; a bad box marked; the Python/Sheet rules and Convert; an error outlining its action; Ctrl+Z on and off the sheet; creation code as a sheet, renamed.

### Known issues and gaps

- **Scripts can't be sheets**, as agreed. A script is function definitions, which aren't conditions → actions.
- A for-each row's object is a dropdown of objects only, not tile layers (those aren't instances).

---

## Phase 7 — Code blocks ✅ (2026-10-26, reviewed)

### After review: blocks everywhere code lives

You were happy with the known gaps except one: only object events had blocks. Now:

- **Scripts can be blocks.** A blocks script is functions: **Make a function** gives Blockly's `def` block, with parameters and `return`. The Python beside it is ordinary, PEP 8 spaced:

  ```python
  import random


  def roll():
      r = random.randint(1, 6)
      return r
  ```

  There's no `self` in a script, so blocks that need one are left out of its palette, and inputs that start as `self` elsewhere start empty.
- **A Functions category in every palette** has a call block for each function your scripts define, whether typed in Python or made with blocks. There's one slot per parameter. If a function gains or loses a parameter, its call blocks follow when next opened and keep what was plugged into slots that still exist.
- **Creation code can be blocks.** The room editor's side panel is too narrow to build in, so blocks open in a large dialog, and the panel shows the Python they make.
- The rules are the same in all three places: no Python yet (nothing, or only comments) switches freely; blocks convert to Python once, after a warning; Python never becomes blocks.

**Found along the way:**
- **Renaming an object never reached creation code**, typed or not. It does now, and the rename prompt counts uses there too.
- **A call to a function that had lost a parameter stopped its blocks loading at all.** The call was reshaped while it was still loading. Now it loads as saved and is updated afterwards.

The project format is now **version 6**: scripts and creation code can be blocks. Older projects load unchanged.

### Done

- **A Blocks tab for every event.** Drag blocks under the event's hat (`def on_step(self):`). The Python they make shows beside them, read-only, and changes as they do. On a narrow window it shows under them instead.
- **The palette is made from the API catalog.** Every function and variable the runtime has is a block, in its catalog category, with its description as the tooltip. Adding a function to the catalog makes its block, with no other work. A test checks every catalog entry has its block and that each block's Python runs in real Python.
- **Categories in Scratch's colours:** Motion, Instances, Collision, Input, Variables, Logic, Loops, Math, Text, Drawing, Rooms, Camera and Debug. Sound arrives with sounds in Phase 9, from the catalog like the rest. The blocks have Scratch's shapes (Blockly's "zelos" renderer).
- **The Python reads like a person wrote it**, since students learn from it:
  - `self.x -= 4`, not `self.x += -4`;
  - `f"Score: {global_vars.score}"` for joined text;
  - `camera_shake()` while its arguments are still the defaults;
  - four-space indents and double quotes;
  - no `x = None` lines, and no unused imports.
  - The blocks say True, False, None, `and`, `or`, `not` and `print`.
- **Variables:**
  - "my" variables belong to the instance (`self.lives`) and keep their value between steps, which is what students almost always mean.
  - "global" variables are shared by every object (`global_vars.score`).
  - Local variables, for loops, live only inside the event.
- **Blocks for the rest:** setting, changing and reading properties (x, hspeed, image_xscale…, also of `other` or a loop's `e`), `self` and `other`, destroy, alarms, and "for each e in instances(...)".
- **Pickers for names:** objects, tile layers, sprites, rooms, keys, mouse buttons and colours, filled from the project. A name the project no longer has is kept, not swapped for another. The game then says "no object called Coin", which a student can act on.
- **Renaming** an object or sprite changes it in blocks too, even in blocks open on screen.
- **Convert to Python** turns a blocks event into ordinary Python, after a warning; it can't be undone. Python never turns into blocks: the Blocks tab is disabled for an event with Python in it. An empty event can switch either way freely.
- **Loose blocks** lying beside the hat are greyed out and left out of the code, as in Scratch.
- **Errors land on the block.** Clicking a game error selects the block that made the line and shows the line in the Python beside it.
- **Undo:** Ctrl+Z inside the blocks undoes blocks, with Blockly's own undo. Anywhere else it undoes the project, and never changes blocks, just as it never changes typed code.
- **Blockly 13.3.0** is the one new dependency. It adds about 220 KB gzipped, downloaded only the first time a Blocks tab opens. Students who only type Python never load it. Its icons and sounds come from our own server, not Google's, so a school filter can't break them.

The project format is now **version 5**: an event can be `mode: "blocks"`, with its blocks beside its Python. Older projects load unchanged.

### Found and fixed along the way

- **Project undo merged unrelated changes.** Any two changes without a label made within a second became one undo step. Adding an event and then ticking Solid was one step, and undoing the tick deleted the event. Unlabelled changes are now always separate steps, and the object editor's changes have their own labels ("Undo change solid").

### Tests

```
cd frontend
npm test                      # Vitest: 157
npm run e2e                   # Playwright: 42 editor tests + 7 account tests
../backend/.venv/bin/python ../backend/tests/test_server.py   # 53 server checks
python3 scripts/sabotage.py   # 214 deliberate bugs
```

New this phase:
- `src/blocks/blocks.test.ts`: every catalog entry's block, every palette block's Python checked in real Pyodide, the exact text of typical programs, blocks running in a game, renaming.
- `e2e/blocks.spec.ts`: building an event by dragging blocks and playing it; the Python/Blocks rules and Convert; an error selecting its block; Ctrl+Z in and out of the blocks; renaming with the blocks open; a blocks script's function called from an event's blocks; creation code built in its dialog.

### Known issues and gaps

- A function block shows its Python name and parameter names (`place_meeting x ( ) y ( ) obj ( )`) rather than a Scratch-style sentence. That's on purpose, so the block matches the Python beside it. Blockly's compare block shows `=` where the Python has `==`.
- After a rename, a palette category still shows the old name until it is opened again. Blocks placed after that, and the code, use the new one.
- No starter tutorial uses blocks yet. "Blocks to Python" is one of the four tutorials in Phase 11.

---

## Phase 6 gaps, fixed (2026-10-26, reviewed)

You asked for Phase 6's known gaps to be fixed before Phase 7. Three of them are fixed, and one more turned out to be a crash.

1. **Undo covers the whole project:** sprites, tilesets, objects, rooms and the resource tree, including deleting things. It lasts for as long as the project is open, whatever tab the change was made in.
   - The **↶ ↷** buttons in the top bar say what they'd undo ("Undo delete Coin"). Ctrl+Z, Ctrl+Shift+Z and Ctrl+Y work everywhere except while typing in a box.
   - Changes close together are one step: a painted stroke, or typing a number into a box.
   - **Undo never changes code.** Code keeps its own undo inside its editor, and restoring an older snapshot keeps every event's, script's and creation code's current text. Without that, undoing a sprite change would wipe out typing done since.
2. **Replacing a tileset's picture** (or changing its tile size, offset or spacing) keeps painted tiles on the same part of the picture. Solid flags and autotile sets move with them. Tiles with nowhere to go are removed with a notice, and Undo brings them back.
3. **Huge levels:** the game draws tile layers in 16 × 16-tile chunks, built only when they come near the view, hidden when they leave, and freed when far away. The room editor draws only the cells on screen, and **Fit now zooms out to 2%** (it stopped at 10%, which left big rooms off screen).

   An honest note: on this laptop, even drawing all 86 000 tiles held 60 fps. The gain is memory, and frame time on slower machines like Chromebooks. So the test checks what is drawn (about 1 700 of the 86 000), not speed. The Debug overlay shows "tiles drawn" too.
4. **Autotiling:**
   - A tileset can have **autotile sets**: 16 tiles, one for each way a cell joins its neighbours.
   - Build one in the tileset editor: pick a slot (each shows which sides it joins) and click its tile; it moves on to the next slot. Or use **Take 16 in order**.
   - In the room editor, the Tiles panel lists autotile **brushes**. Paint, rectangle, bucket fill and erase all pick edges and corners by themselves, and update the neighbours too.
   - The starter tileset now has a 16-piece **grass** set, and the Platformer template's ground is painted with it.

**Not changed, on purpose:** tiles still don't send collision *events*. GameMaker's don't either, and an event firing every step a player stands on the floor would be noise. `place_meeting`, `place_free` and `move_and_collide` cover it.

**Found along the way:**
- **A crash: replacing a tileset's picture crashed the tileset editor.** The old picture was closed while still on screen. The room editor's picture hooks had the same pattern. All three now close old pictures only after the new ones are showing, and a test pins it.
- **The platformer's enemies shook in place** (you spotted this one). They stood a row above the ground, so the "edge of a drop" check found nothing under them and turned them round every step. They now stand on the floor, look half a tile ahead (they used to walk until their middle was past the edge), and a test checks that they walk and turn at both ends.
- **A tile cleared during play was hidden but kept.** Its sprite is now freed.
- **A weak test the sabotage run exposed:** the autotile-set test only checked a button appeared. It now paints with the set and checks the tile.

The project format is at **version 4** (autotile sets). Older projects upgrade on load, unchanged.

### Tests

```
cd frontend
npm test                      # Vitest: 131
npm run e2e                   # Playwright: 35 editor tests + 7 account tests
../backend/.venv/bin/python ../backend/tests/test_server.py   # 50 server checks
python3 scripts/sabotage.py   # 170 deliberate bugs
```

---

## Phase 6 — Tilesets and tile maps ✅ (2026-10-26, reviewed; gaps fixed above)

**The spec's acceptance demo passes**, as an automated browser test that does it the way a student would, from an empty project:
- import a character sprite sheet and slice it;
- make a tileset with solid ground and paint a level with it;
- create Player, Coin and Enemy;
- write a Step event with gravity and jumping in Python;
- drag instances into the room and play.

The player falls, lands exactly on the ground, jumps and comes back down, at 60 fps.

### Done

- **Tilesets** are their own folder in the resource tree (no longer "soon").
  - Choose a picture, then set the tile width and height, offset and spacing; the tile count updates as you type.
  - **Click a tile to make it solid** (red). Solid tiles are what players stand on and bump into; others are scenery.
- **Tile layers** in the room editor (Layers → + Tile layer, named "Ground" by default) have their own tools:
  - **Paint** (drag paints; right-click erases);
  - **Rectangle** (repeats the brush to fill);
  - **Fill** (bucket: everything joined and alike, inside the room, capped so a huge room can't hang the page);
  - **Pick** (eyedropper);
  - **Erase**.
- **The Tiles panel** shows the layer's tileset. Click a tile for the brush, or **drag across several for a multi-tile stamp** (a whole platform, a tree).
- **Layers can be reordered** (↑ ↓), shown, hidden and locked. A hidden tile layer isn't drawn but still collides: the usual way to make invisible walls.
- **Undo and redo** for every room edit (Ctrl+Z, Ctrl+Shift+Z, Ctrl+Y, or the buttons). A painted stroke, a rectangle or a move is one step. Up to 100 steps per room while its tab is open.
- **Solid tiles in collisions**, as the spec asks:
  - `place_meeting(x, y, "Ground")`: a tile layer by name, wherever an object name goes;
  - `place_free` and `move_and_collide` with no object named: solid tiles and solid instances alike;
  - `move_and_collide` also reports the layer it hit by name, so `if move_and_collide(0, self.vy):` is true when the floor stops you.

  Tiles collide by the instance's real shape: turned, scaled, circles.
- **`tile_at(x, y, layer=None)`** gives the tile number there (or None). **`tile_set(x, y, tile, layer=None)`** changes the level while the game runs: breakable blocks, doors. Restarting the room puts the tiles back.
- **A Platformer template:**
  - a scrolling level painted with the starter tileset;
  - running and jumping in 15 lines of plain Python;
  - coins and enemies that patrol and can be stomped;
  - a camera that glides, a shake on a hit, and a HUD in Draw GUI.
- **A starter tileset** (grass, dirt, brick, stone, platform pieces, a bush), drawn in code like the starter sprites.
- **Lighter dark theme:** the editor's greys are a step lighter, as you asked. The stage behind the game stays dark.
- **The project format is at version 3** (tilesets, tile layers). Older projects upgrade on load, unchanged.

### Tests

```
cd frontend
npm test                      # Vitest: 120
npm run e2e                   # Playwright: 28 editor tests + 7 account tests
../backend/.venv/bin/python ../backend/tests/test_server.py   # 50 server checks
python3 scripts/sabotage.py   # 150 deliberate bugs
```

**Found along the way:**
- **A real engine bug: `move_and_collide` from a fractional position stopped short.** After a jump, the player landed 0.4 px above the ground (415.6, not 416). Blocked, it stepped whole pixels from 402.6. It now steps to the next whole pixel first. The acceptance test caught it, and a test pins it.
- **Weak tests the sabotage run exposed:**
  - The tile-shape test never set up a case where box and shape disagree. It now has a ball beside a tile's corner.
  - The tileset-count numbers gave the same answer with or without spacing.
  - The delete test used a partial match where `{}` matches anything.

  All fixed. One redundant case was removed, because a second guard in Python already covers it.

### Known issues and gaps

1. **No autotiling.** The spec lists it as nice to have later.
2. Undo history is per room and lasts while the room's tab is open. There's no undo for other resources yet (code has its own).
3. Every tile is its own sprite in the game. That's fine for levels of a few thousand tiles; a huge map (hundreds of thousands) would want chunked drawing.
4. Tiles don't send collision *events* (GameMaker's don't either). Use `place_meeting`, `place_free` or `move_and_collide`.
5. A tileset's picture can be replaced, but tiles already painted keep their numbers. A picture with a different layout reshuffles them.

---

## Phase 5 — Room editor ✅ (2026-10-25, reviewed)

### Done

- **A drag-and-drop room editor** replaces Phase 2's instance table.
  - **Placing:** drag an object from the resource tree onto the room. Or use the **Place** tool: click to place, drag to paint a row along the grid (painting never stacks a second copy in the same place), right-click to erase.
  - **Selecting:** click, Shift-click to add, or drag a box (it catches what lies wholly inside).
  - **Moving:** drag (snapped to the grid; hold Alt for free) or use the arrow keys.
  - **Keys:** Delete, Ctrl+C / X / V (pastes where the pointer is, even into another room), Ctrl+D to duplicate, Ctrl+A for the whole layer, Esc to clear.
  - **Zoom and pan:** Ctrl+wheel or a pinch zooms about the pointer, the wheel scrolls, Space-drag or the middle button pans, and **Fit** shows the whole room. Coordinates show as you move.
  - Instances are drawn with their sprite, turned and scaled. An object without a sprite shows as a labelled box so it can still be found and moved.
- **Room settings:** size, background colour, grid size, and a Snap switch.
- **Layers:**
  - **Instance layers** organise the editor: show and hide, lock (a locked layer can't be clicked or painted on), and choose which layer new instances go on. An instance still draws at its object's depth.
  - **Background layers** have a colour and/or a picture that repeats, stretches or sits once, with its own depth and scroll speed (a moving sky), and **parallax** (0 = moves with the room, 1 = fixed to the screen, between = far away).
  - Tile layers come in Phase 6.
- **Per-instance settings:** object, x and y, scale x and y, angle, and **creation code**: Python run for that one instance after its Create event, with `self` meaning that instance.
  - An error in creation code says "Room1 → Ball at (128, 96), creation code line 2", and clicking it selects the instance and highlights the line.
- **Camera:** a room can show part of itself, a view of any size, following an object (snapping to it, or gliding with smoothing), and always kept inside the room. The editor draws the view as a dashed box where the game would start it.
  - In code: `camera_follow(self)`, `camera_follow(self, 0.1)` to glide, `camera_set(x, y)`, `camera_shake(strength, steps)`, and `view_x`, `view_y`, `view_width`, `view_height`.
  - `mouse_x`/`mouse_y` are room positions under the camera.
- **Added to this phase:**
  - **Screen shake**: `camera_shake`. It moves only the picture: `view_x`, the mouse and collisions never shake.
  - **A smooth camera**: the room's smoothing setting, or `camera_follow`'s second argument.
  - **Full screen**: a button by Play; Esc leaves.
  - **Crisp pixel scaling**: the game window grows only by whole numbers (2×, 3×…), so every pixel stays square. It's on by default and in Game settings. The camera's position is drawn on whole pixels, so pixel art doesn't shimmer as it glides.
- **A Draw GUI event** draws on the screen over everything, where the camera can't move it: scores, health, menus. The coins template's HUD uses it now.
- **The project format is at version 2.** Older projects are upgraded as they load and look exactly as they did: their instances go on an Instances layer, the camera is off, and nothing is scaled or turned. A test pins this.

### Tests

```
cd frontend
npm test                      # Vitest: 102
npm run e2e                   # Playwright: 24 editor/sprite/room tests + 7 account tests
../backend/.venv/bin/python ../backend/tests/test_server.py   # 50 server checks
python3 scripts/sabotage.py   # 129 deliberate bugs
```

New this phase:
- the room editor's geometry: snapping, hit-testing turned and scaled pictures, the topmost instance, locked and hidden layers, box selection, copy and paste;
- the camera preview;
- the upgrade from version 1 to 2;
- building rooms: overrides only where set, hidden backgrounds left out;
- creation-code errors mapped to their instance;
- in real Python: overrides before Create and creation code after it, follow and clamp, smoothing, `camera_set`, `camera_follow`, shake fading out without moving `view_x`, the mouse in room coordinates, and Draw GUI apart from Draw.

In the browser:
- dropping from the tree;
- painting without stacking, and erasing;
- box select, nudge, copy, paste and delete;
- locked layers;
- creation code, and its errors;
- a following camera with whole-number scaling;
- a scrolling background layer.

**Found along the way:**
- **A real bug: clicking exactly on a grid line could place an instance a whole row up.** Floating-point zoom arithmetic turned 96 into 95.99999. Snapping now allows for that, and a test pins it.
- **The sabotage harness passed silently on a mistyped case name.** It printed "ALL SABOTAGES CAUGHT" for a case that didn't exist. Now it refuses unknown names.
- **Weak tests the sabotage run caught:** the box-select test had nothing partly inside the box, the paste test didn't check the copies' ids differ from each other, and one sabotage broke the build instead of the behaviour. All fixed.

### Known issues and gaps

1. Instance layers don't set depth: an instance draws at its **object's** depth. That keeps Phase 2's Depth setting meaningful. GameMaker 2 does it the other way: the layer sets the depth.
2. The room editor draws each instance's first frame; it doesn't animate.
3. `view_x` in Python is where the camera was at the end of the last step. It's always current for drawing; it just doesn't change in the middle of a step.
4. Hiding an instance layer only hides it in the editor; its instances are still in the game. Hiding a background layer leaves it out of the game.
5. There's no undo for room edits yet. Code has its own undo, per event.

---

## Phase 4 — Sprites ✅ (2026-10-25, reviewed)

### Done

- **Import your own pictures:** PNG, JPG, GIF or WebP, from **Add a sprite → Import your own picture…**, by **dropping a file anywhere on the editor**, or by **pasting** one.
  - Animated GIFs come in frame by frame in Chrome and Edge. Elsewhere you get their first frame.
  - Pictures over 4096 px on a side are refused, and the message says why.
- **The sprite sheet slicer** cuts a picture one of three ways:
  - **Whole picture**;
  - **Equal frames**: N frames across, or stacked;
  - **Grid**: frame width and height, columns and rows (0 = as many as fit), offset, spacing.

  The grid is drawn over the picture as the numbers change, with every frame numbered. Clicking a frame leaves it out or puts it back. The chosen frames play beside it at the speed you set. You also pick the name and the origin (center, bottom-center for feet, or top-left). Half frames at the edge are left out, not cut.
- **The sprite editor:**
  - the picture with its origin and mask drawn over it;
  - a frame strip with add frames (only frames of the sprite's size), move and delete;
  - play and pause, and an **animation speed** in frames per second;
  - the origin by click, numbers or presets;
  - the **collision mask**:
    - **Box fitted to the picture**: the default, kept fitted as frames change;
    - **Box I draw**: drag on the picture;
    - **Circle**: drag from the middle out;
    - **Exact pixels**: frame by frame.
- **Masks turn with `image_angle` and scale with `image_xscale`/`image_yscale`** (added to this phase). A circle under uneven scale is an exact ellipse.
  - A test checks that a turned mask sits exactly where the renderer draws the sprite.
  - The common case, unrotated boxes, costs what it always did.
- **Animation speed belongs to the sprite now**, as in GameMaker. `image_speed` multiplies it: 1 is the sprite's speed, 2 twice as fast, 0 stopped. Sprites made before this phase have no speed and keep the old meaning (one frame per step), so existing games animate exactly as before.
- **Starter sprites** have their own speeds and fitted masks; the ball and coin collide as circles. The coins template no longer needs code to slow its coin down.
- Imported frames are saved like every other picture: in the browser, and in Postgres when signed in.

### Tests

```
cd frontend
npm test                      # Vitest: 85
npm run e2e                   # Playwright: 16 editor and sprite tests + 7 account tests
../backend/.venv/bin/python ../backend/tests/test_server.py   # 50 server checks
python3 scripts/sabotage.py   # 103 deliberate bugs
```

New this phase:
- the slicing arithmetic: grid, spacing, offsets, strips, half frames;
- finding the opaque part of a picture, ignoring soft edges;
- every mask shape, turned and scaled, against the renderer's transform;
- the separating-axis test;
- circles missing a box's corner;
- exact pixels, using the frame on screen;
- slivers thinner than a pixel;
- collision events and queries using the exact shapes;
- per-sprite animation speed;
- refitting automatic masks while keeping hand-drawn ones.

In the browser: dropping a sheet and skipping a frame; a grid with spacing; adding frames of the wrong size and then the right one; drawing a mask; and a ring whose hole really isn't part of it in a running game.

What the sabotage run caught in my own tests: the "touching boxes" check never reached the shape test, because the bounding-box check already rejected those boxes; and one test name was read as a regular expression. Fixed: the touching check now uses squares turned 45°, whose bounding boxes overlap. One real bug was found by looking: frame thumbnails went blank because React runs effects twice in development and my cleanup revoked pictures still on screen.

### Known issues and gaps

1. **Exact-pixel masks are tested by sampling** the overlap one point per pixel, at most 4096 points. Two huge sprites overlapping slightly can, in principle, miss a one-pixel touch. Boxes and circles use exact arithmetic or sampling the same way.
2. GIF frames need Chrome or Edge (`ImageDecoder`); other browsers get the first frame. A GIF's own frame timing becomes one average speed.
3. There's no built-in pixel editor (the spec lists it as nice to have later).
4. Replacing a single frame's picture means deleting it and adding another, then moving it into place.

---

## Phase 3 — Backend core ✅ (2026-10-25, reviewed and deployed at https://gameide.onrender.com/)

### Done

- **The server** is `backend/app.py`, Flask sharing PyIDE's database, Google client and `accounts.py` (a fourth identical copy). Nothing in PyIDE, WebIDE or FlaskIDE had to change.
  - GameIDE's own tables, `gameide_projects`, `gameide_assets` and `gameide_versions`, live in `backend/gamestore.py`. They are created only by this app.
- **Signing in** works exactly as in PyIDE: Google only, the account chooser every time, `TEACHER_EMAILS` for teachers, `ALLOWED_EMAIL_DOMAINS` for who may sign in. Students are signed out after two idle hours; polls don't count as activity.
  - Signing in only adds abilities. Signed out, or with no Google settings at all, the editor keeps projects in the browser as before.
- **Projects in your account:** autosave goes to the server through an offline cache.
  - The top bar says Saved / Saving… / "Offline — saved in this browser" / "Signed out — saved in this browser · Sign in" / Not saved! (with the reason).
  - Work made offline goes up by itself when the connection comes back.
- **Two tabs or two computers** editing one game can't destroy each other's work. The server keeps the version being replaced in History, and the console says so.
- **Pictures** are stored as bytes in Postgres. Only real PNG, JPEG, GIF or WebP files are accepted, judged by their contents. They can't be overwritten once stored.
- **History:**
  - versions are kept automatically about every ten minutes of work, and whenever you press **Save a version** (with an optional name);
  - **Go back to this** restores one, and first keeps what you had, so going back can be undone;
  - versions saved by hand are never pruned; automatic ones keep the newest 40.
- **Size limits**, each with a sentence that names the number: 2 MB of project JSON, 2 MB per picture, 40 MB of pictures per game, 200 MB per person, 300 games per person.
- **Games made before signing in** appear under "In this browser only" with **Move to my account**, so signing in never makes earlier work vanish.
- **Project .zip export and import**, signed in or not. Export is in the editor's top bar; Import is on the front page. An import always becomes a new game and never overwrites one.
- **Render's firewall:** every JSON body is sent base64-packed from the start (FlaskIDE's fix, built in). A test checks the code never appears in a request body.
- **Deployment:** `render.yaml` describes the service. Render's build image has Node, so one build command builds the editor and installs the server.
  - Flask serves the editor with the isolation headers on every response, hashed bundles cached for a year, Pyodide for a day, and the page itself never cached.

### Tests

```
cd frontend
npm test                                                  # Vitest: 57
npm run e2e                                               # Playwright: 11 editor + 7 account tests
../backend/.venv/bin/python ../backend/tests/test_server.py   # 50 server checks
python3 scripts/sabotage.py                               # 82 deliberate bugs, all caught
```

The account tests run the real build served by Flask, with a sign-in that needs no Google and a throwaway database. They cover:
- work opening on a second computer with nothing cached;
- going offline and coming back;
- History, including undoing a restore;
- moving browser games into the account;
- a picture reaching the server;
- two tabs editing one game;
- someone else's project URL being refused.

What the tests and sabotage run found:
- **A real bug: two tabs in the same browser could silently overwrite each other.** They shared the cache's record of which version they were based on, so the server saw no conflict and kept no copy. Each tab now speaks only for what it loaded. This is pinned by a test.
- A race where a picture added during a save could drop off the upload list. I fixed it by inspection; no test covers it (see known issues).
- Three test-side traps:
  - a test checked "Saved" before the save had started;
  - an earlier check left the snapshot cap lowered, which hid a later failure;
  - stale Python bytecode made one sabotage run the previous one's code.

  `CLAUDE.md` now records all three.

### Setting it up on Render (your steps)

1. **New → Web Service** from the `gameide` repo. Use `render.yaml`'s build and start commands, or **New → Blueprint** to read them from the file. Pick the plan in the dashboard.
2. **Environment variables:**
   - `DATABASE_URL`: PyIDE's database **Internal** URL (pyide-db → Connect).
   - `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `ALLOWED_EMAIL_DOMAINS` and `TEACHER_EMAILS`: the same values as PyIDE.
   - `SECRET_KEY`: generated.
3. **Google Cloud Console → the OAuth client → Authorized redirect URIs:** add `https://<the GameIDE address>/auth/callback`. The exact string is printed in the service's logs on the first sign-in attempt.
4. The first boot creates the three `gameide_*` tables in the shared database. This only adds tables; nothing existing changes.

### Known issues and gaps

1. **The race fix in `updateMeta` has no test.** Testing it needs a fake IndexedDB the repo doesn't have (it would be one small dev dependency, `fake-indexeddb`; say if you want it).
2. **Teachers approved by an admin** (the spec) is `TEACHER_EMAILS`, as in PyIDE: changing who teaches is a deploy setting. There's no in-app approval queue.
3. Teachers can't see students' projects yet. That arrives with classrooms in Phase 10, and the server refuses anyone but the owner for now.
4. **Deleting is soft:** a deleted game is hidden, not erased, so it can be recovered by hand. There's no Trash page yet. Pictures are kept as long as their game exists, even if no sprite uses them any more.
5. History needs signing in. Signed out, the History button offers sign-in.
6. **`accounts.py` now has four copies.** PyIDE's, WebIDE's and FlaskIDE's `CLAUDE.md` still say three, so a future change there might not be copied here. That's a one-line edit in each repo, not made yet; say if you want it.

### Exports (agreed 2026-10-25)

| Export | When |
|---|---|
| Project .zip import/export | ✅ done in this phase |
| HTML5 .zip, installable web app, Windows/macOS/Linux (Electron shell, unsigned on macOS) | Phase 9 |
| Android APK | dropped |

## The plan from here (amended 2026-10-25)

The spec's phases 4–11, plus **game feel**, added so student games can look
and feel like GameMaker's showcase (Hyper Light Drifter, Katana Zero, Nuclear
Throne…). Small pieces go into the phase they belong to; the rest is a phase
of its own after Phase 9.

| Phase | Spec | Added |
|---|---|---|
| 4 Sprites | import, sheet slicer, origin, masks, animation | **rotated and pixel-precise masks** |
| 5 Room editor | placement, layers, camera, rooms | **screen shake, smooth camera, full screen and clean pixel scaling** |
| 6 Tiles | tile painting, solid tiles | |
| 7 Blocks | Blockly | |
| 8 Event sheets | conditions → actions | |
| 9 Sounds, export, publishing | audio, HTML5, zip, publish, Explore | **gamepad, save files (progress, high scores), custom fonts**; desktop exports; installable web app (Android APK dropped) |
| 9½ Game feel (new) | — | **particles, lighting and blend modes, ready-made shader effects (glow, CRT, flash, outline), tweening and easing, a dialogue-box helper, hit-pause** |
| 10 Classrooms | classes, assignments, dashboard | PyIDE's classes and Classroom instead of join codes |
| 11 Tutorials | tutorial panel, checks, library | |
| ~~12 Retro mode~~ | — | **Dropped 2026-10-26**: worries about copyright around console formats, and doubt students would use it |

## Next: nothing planned

Every phase in the spec is built (1–11, with 9 and 11 in parts). Retro mode was dropped.

## Phase 11 — Tutorials, with the notes tab, questions and tests (the plan; built as 11a and 11b above)

Agreed 2026-10-26: a **Notes** tab beside Console and Docs (the editor's layout unchanged) showing an assignment's markdown and slides, questions in PyIDE's format, and game-shaped tests ("Player has a Step event", "uses keyboard_check", "after setup there are 15 Coins") with Check my work and Check all — built with the tutorials, which need the same panel and step checks.

(Phase 9's parts are below; the old plan for all of Phase 9 follows them.)

## Phase 9 — Sounds, export, publishing (the plan)

Audio (sounds stored in Postgres like pictures), HTML5 export, the remaining microStudio exports (installable web app, desktop), publish links with all three visibility levels, the public Explore page, the class gallery, remixing and reporting — plus gamepad, save files and custom fonts.

---

## Phase 2 — Project model + object editor (Python only) ✅ (2026-10-25, reviewed)

### Done

- **The editor's layout** follows microStudio and adds a few things:
  - a resource tree with every folder visible at once, instead of switching sections from an icon rail;
  - tabs for open resources;
  - the game above Console and Docs on the right;
  - a draggable handle between every pair of panes, with sizes remembered;
  - dark by default, with a light/dark toggle.
- **The project format** (`store/project.ts`) is plain JSON with a schema version.
  - Resources refer to each other by id, so renaming an object never breaks its room instances, its children or the collision events aimed at it.
  - Images are stored apart from the JSON, so a keystroke doesn't rewrite every picture.
- **Saving** goes through a `ProjectStore` interface; `LocalStore` keeps projects in IndexedDB.
  - Autosave runs 0.6 s after the last change, with Saved / Saving… / Not saved! in the top bar.
  - An edit made in the instant before the tab closes is not lost. The page writes a copy to localStorage as it closes, and the next load prefers it.
- **The front page** lists your games and starts new ones from templates: an empty game, Collect the coins, and the stress test.
- **The resource tree** has Sprites, Objects, Rooms and Scripts. Tilesets and Sounds are shown greyed out as "soon".
  - You can create, rename (double-click or F2), duplicate, delete and drag to reorder.
  - Deleting says what else goes with it ("This also removes: 15 instances in Maze, Player's collision event with it").
  - Renaming an object offers to update `"Coin"` wherever it appears in quotes in your code.
  - Names are checked: an object must be a Python name, can't be a Python keyword, and must be unique ignoring case, because collision events are lower case.
- **The object editor** has the sprite, parent (loops refused), depth, visible, solid and persistent settings.
  - The events list has an Add Event menu covering every event type.
  - Each event's code is shown under its real `def on_step(self):` line.
  - The tabs are Python, Blocks and Event Sheet. Blocks and Event Sheet are greyed out until their phases.
  - A read-only **Python class** view shows exactly the class the events make.
- **The code editor** is CodeMirror 6, chosen over Monaco because it is lighter on Chromebooks.
  - Python highlighting and per-event undo history.
  - Autocomplete from the API catalog, with parameters filled in as placeholders.
  - Inside quotes it suggests what that parameter wants: object names in `place_meeting(x, y, "`, keys in `keyboard_check("`, sprites, rooms and colours.
  - Hovering a function shows what it does.
- **The Docs pane** is the catalog, searchable. Clicking an entry types it at the cursor.
- **Errors are mapped** to Object → Event → line *within the event* (codegen.ts keeps a line map). Clicking one opens the object, selects the event and highlights the line.
- **The game runs in a Web Worker** together with Pyodide and the PixiJS renderer (on an OffscreenCanvas), so the editor never freezes.
  - A **watchdog** notices a game that has stopped answering for 2 s. It interrupts Python, and the student is told the exact line: "Player → Step, line 2: …is there a loop that never ends?"
  - The interrupt needs SharedArrayBuffer, so the page is cross-origin isolated (COOP `same-origin` + COEP `credentialless`).
  - Without that, the worker is replaced and the student is told it stopped responding, without a line.
- **The sprite editor** (preview, animation, origin by click or presets) uses a starter library of ten painted sprites. Importing your own art is Phase 4.
- **The room editor** is a settings form and an instance list for now; Phase 5 replaces it with drag and drop.
- **Scripts** (shared Python, run in order before the objects) and **Game settings** (name, steps per second).
- `data-tutorial` attributes are on the tree, every folder's + button, each resource, the object settings, the event list, Add Event, the code editor, the Python-class toggle, Play, Stop, Debug, the console and Docs.

### Measured (headless Chromium)

| | |
|---|---|
| Stress test, 300 instances | 60 fps |
| Second Play after Stop | 0.1–0.4 s |
| `while True:` caught and reported | about 2.8 s after Play |

### Tests

```
cd frontend
npm test                      # Vitest: 53 checks (the bridge, codegen and error mapping in real Pyodide)
npm run e2e                   # Playwright: 9 editor tests in Chromium
npm run typecheck
python3 scripts/sabotage.py   # 57 deliberate bugs; every one is caught
```

The browser tests:
- build a game from an empty project;
- follow an error back to its line, then type the fix;
- stop an endless loop, both with shared memory and without it;
- reload after saving, and reload in the instant after typing;
- rename with quoted references;
- check autocomplete inside quotes;
- run the 300-instance test and time the second Play.

Several checks were too weak until the sabotage run proved it, and were fixed:
- The error-mapping test put its error on the event's last line, where an off-by-one is hidden.
- The tab test didn't mix tabs and spaces in a way Python rejects.
- The `pass`-mapping test didn't test the mapping at all.
- Some sabotages broke the build instead of the behaviour. The harness now explains that a sabotage must still compile.

Bugs the tests found and fixed: a keystroke made just before closing the tab was lost; after clicking an error, each keystroke threw the cursor back to the error line; a stale interrupt could stop the next healthy game; the dev server reloaded the page on the first Play.

### Known issues and gaps

1. **Safari** doesn't support COEP `credentialless`, so it gets the fallback: an endless loop is still stopped, but without its line. Only Chromium is in the automated tests; Firefox and Edge haven't been tried.
2. **The deployed server must send the two isolation headers** (`vite.config.ts` has them for dev and preview). Without them, the interrupt quietly becomes the fallback.
3. A multi-line string inside an event (`"""…"""`) gets its continuation lines indented by the generator, which changes the string's text.
4. Renaming updates only the name in quotes. A name used another way (a variable that happens to match) is left alone on purpose.
5. Zip import/export of projects is in Phase 9 with HTML5 export, although the spec's storage section says it is "always available". Say if you want it sooner.
6. Play runs in the pane only. Playing in a new tab comes with publishing in Phase 9.
7. Phase 1's gaps remain: rotated collision masks and `move_and_collide` on slopes.

### Decisions needed before Phase 3 (resolved: everything on Render, pictures in Postgres)

- **Where uploaded images and sounds live:** a Render disk, or S3-compatible storage such as Cloudflare R2. I recommend R2: it's backed up, isn't tied to one server, and has a 10 GB free tier with no download fees.
- The Flask server will need to send `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: credentialless` on the GameIDE pages. Google sign-in uses redirects (as PyIDE does), so COOP doesn't break it, but anything that opens a popup to another site would need checking.

---

## Phase 1 — Runtime + Python bridge ✅ (2026-10-25, reviewed)

### Done

- **Game loop** (`engine/loop.ts`): fixed 60 steps a second whatever the
  monitor's refresh rate, drawing once per animation frame, and catching up
  at most 4 steps before it slows down rather than freezing the tab.
- **Instances and shared state** (`engine/layout.ts`, `python/runtime.py`):
  every instance's built-in properties live in one array of doubles that
  Python allocates and JavaScript views directly in the WebAssembly heap.
  `self.x += 4` and the engine's motion code touch the same number, and
  nothing is copied across the bridge per frame.
- **Motion** applied by the engine after Step: `hspeed`, `vspeed`, `speed`,
  `direction` (kept in step with each other both ways), `gravity`,
  `gravity_direction`, `friction`, and animation (`image_index`,
  `image_speed`).
- **Collisions** (`engine/spatialHash.ts`, `engine/engine.ts`): a spatial
  hash with 64 px cells. `place_meeting`, `place_free`, `instance_place`,
  `collision_point`, `instance_nearest` and `move_and_collide` all run in the
  engine. A query made during a Step event sees moves made earlier in that
  same step: property setters queue the instance in a shared "dirty" list,
  and the engine drains it before every query. Collision events, parent
  inheritance (a child fires its parent's collision event unless it has its
  own), and GameMaker's "solid puts you back" rule all work.
- **Events**: Create, Destroy, Clean Up, Begin Step, Step, End Step, Draw,
  Collision, Keyboard down/pressed/released (per key and `any`), mouse on an
  instance and global mouse, Alarm 0–11, Room Start/End, Game Start,
  Animation End, Outside Room and Intersect Boundary. They run in
  GameMaker's order within a step.
- **The one Python call per frame**: JavaScript calls `_frame()` once. Python
  runs the events up to Step, calls back into the engine once for motion and
  collision detection, then runs Collision, End Step and Draw, and returns
  a small JSON string of commands (usually `None`). The only other crossings
  are the collision queries a student's code makes, and those pass numbers
  only.
- **Input**: keys by physical position (WASD works on any layout), presses
  latched so a tap between two steps is never lost, everything released when
  the window loses focus, and keys only reach the game while its canvas has
  focus, so typing in the editor later will not move the player.
- **Rooms**: `room_goto`, `room_restart`, `game_restart`, persistent
  instances, `global_vars`, `room_width`, `room_height`.
- **Drawing**: `draw_self`, `draw_sprite`, `draw_text`, `draw_rect`,
  `draw_set_color` in Draw events, rendered with PixiJS v8 at the
  instance's depth.
- **Errors reach the student in words**: Object → event → line, with only
  the student's own lines in the traceback; syntax errors stop the game
  loading; misspelt event names (`on_stepp`), collision events aimed at an
  object that doesn't exist, drawing outside `on_draw`, and unknown object,
  sprite or key names all get a warning or error with "Did you mean …?".
- **Destroyed instances stay readable**: code that keeps a reference to a
  destroyed enemy reads where it really was, not the values of whatever new
  instance reused its slot.
- **API catalog** (`catalog/api.ts`): every function, variable and instance
  property with its parameters and a beginner description. A test checks it
  against the runtime both ways, so it can't drift.
- **Demos**: Collect the coins (a maze, arrow keys, `move_and_collide`, a
  collision event, an animated coin, a HUD in a Draw event, R to restart)
  and a stress test (300 balls with Python Step and Collision events; Space
  adds 100, Backspace removes 100). The toolbar shows FPS, the instance
  count and the milliseconds spent in Python and in the engine. The debug
  overlay toggle draws every collision mask.
- **Pyodide** is served from the app's own origin, out of `node_modules`,
  not from a CDN, and stays loaded between runs.
- `data-tutorial` attributes are on the toolbar, Play, Stop, the debug
  toggle, the game pane, the canvas and the console.

### Measured

| | node (Vitest) | headless Chromium |
|---|---|---|
| 300 instances with a Step event | 0.4 ms / step | 0.9 ms Python + 0.2 ms engine, steady 60 fps |
| Collect the coins (178 instances) | — | 0.2 ms / step, 60 fps |
| Second Play after Stop | — | 0.3 s |

### Tests

```
cd frontend
npm test          # Vitest: 40 checks, including 25 that run real Pyodide
npm run e2e       # Playwright: builds, serves, plays both demos in Chromium
npm run typecheck
python3 scripts/sabotage.py   # the house rule, see below
```

Every check has been watched to fail. `scripts/sabotage.py` holds 37 small
deliberate bugs, one per guarded behaviour. It applies each one, runs the
test that should catch it, confirms that test fails, and restores the
source. Two checks were too weak at first: friction reversing, and
`instance_nearest` answering the asker. Both were tightened until they
failed. The browser test was falsified by hand (keys never reaching the
game).

### Known issues and gaps

1. **An infinite loop in a student's event freezes the tab.** Pyodide runs
   on the page's main thread, because the frame call has to be synchronous
   with drawing. The fix needs a decision in Phase 2. The options are a step
   budget enforced with `sys.settrace`, which costs speed on every line, or
   moving Python into a worker with a `SharedArrayBuffer`, which needs
   cross-origin-isolation headers from the server and changes the bridge.
2. **Collision masks ignore `image_angle`.** A rotated sprite collides as
   its unrotated box. Rotated and circle masks come with Phase 4's mask
   editor.
3. **Error line numbers count lines of the object's whole class.** Phase 2
   maps them to the line within the event the student typed.
4. **Only Chromium is tested automatically.** Firefox and Edge are not yet
   in the Playwright config (each is another browser download).
5. **`move_and_collide`** does not slide along slopes, and an instance that
   starts inside a wall can't move out of it.
6. **Outside Room and Intersect Boundary fire once** when the instance
   crosses, not on every step it stays outside. This is deliberate, so a
   bullet's `destroy()` isn't called sixty times.
7. **Within one depth**, `draw_self()` is drawn under that depth's
   other Draw-event drawing, whatever order they were called in. (The
   rest stacks in call order since 2026-10-28; before that, texts and
   sprites landed over or under all of a depth's shapes by chance.)
8. The production bundle is 570 kB (PixiJS is most of it). Splitting the
   editor from the player can wait until the editor exists.
9. Camera, sound and `tile_at` are in the spec's API but belong to Phases 5,
   9 and 6. They are not in the catalog until they exist.

### Changes from the spec

- **The backend will be Flask + SQLAlchemy + Authlib, not Django**, sharing
  PyIDE's `accounts.py`, database and Google client, so one sign-in and one
  XP total cover all four apps (decided 2026-10-25). Phase 3 follows that.

### Decisions needed before later phases

- **Phase 2: the infinite-loop guard** (known issue 1). My recommendation is
  the worker with `SharedArrayBuffer`. It also keeps the editor responsive
  while a game runs. Render can send the two headers it needs.
- **Phase 3: where uploaded images and sounds live.** The choice is a Render
  disk or S3-compatible storage such as Cloudflare R2. A Render disk is
  simplest, but ties the service to one instance and isn't backed up. R2
  has free egress and a free tier of 10 GB. The spec asks me to propose and
  then ask; this is the proposal.

