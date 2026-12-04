# script: more
# Lists: science, computers, music, games and food again, most familiar first.

add_list("space", "something in space", """
Sun:star, Moon, Earth:planet, Mars:planet, Jupiter:planet, Saturn:planet, Venus:planet,
Mercury:planet, Neptune:planet, Uranus:planet, Pluto:dwarf, star:thing, comet:thing,
asteroid:thing, meteor|meteorite|shooting star:thing, black hole:thing, galaxy:thing,
Milky Way:galaxy, nebula:thing, supernova:thing, satellite:thing, International Space Station|ISS|space station:thing,
Hubble|Hubble Space Telescope:thing, Big Dipper:shape, Orion:shape, North Star|Polaris:star,
Europa:moon, Titan:moon, Io:moon, Ganymede:moon, Callisto:moon, Phobos:moon, Deimos:moon,
Enceladus:moon, Triton:moon, Charon:moon, Ceres:dwarf, Eris:dwarf, Makemake:dwarf, Haumea:dwarf,
Andromeda|Andromeda Galaxy:galaxy, Alpha Centauri:star, Proxima Centauri:star, Sirius:star,
Betelgeuse:star, Rigel:star, Vega:star, Antares:star, Aldebaran:star, Arcturus:star,
Halley's Comet:thing, asteroid belt:thing, Kuiper Belt:thing, Oort Cloud:thing,
red giant:thing, white dwarf:thing, neutron star:thing, pulsar:thing, quasar:thing,
exoplanet:thing, wormhole:thing, dark matter:thing, Big Bang:thing, solar wind:thing,
solar flare:thing, eclipse:thing, aurora:thing, constellation:thing, light-year|light year:thing,
Ursa Major|Great Bear:shape, Ursa Minor|Little Dipper:shape, Cassiopeia:shape, Leo:shape,
Scorpius|Scorpio:shape, Taurus:shape, Gemini:shape, Cancer:shape, Virgo:shape, Libra:shape,
Sagittarius:shape, Capricorn|Capricornus:shape, Aquarius:shape, Pisces:shape, Aries:shape,
Cygnus:shape, Lyra:shape, Draco:shape, Pegasus:shape, Perseus:shape, Hercules:shape,
Andromeda constellation:shape, Southern Cross|Crux:shape, Canis Major:shape, Pleiades|Seven Sisters:shape,
Miranda:moon, Ariel:moon, Oberon:moon, Titania:moon, Umbriel:moon, Rhea:moon, Iapetus:moon,
Dione:moon, Tethys:moon, Mimas:moon, Hyperion:moon, Proteus:moon, Nereid:moon,
Olympus Mons:thing, Great Red Spot:thing, Valles Marineris:thing, Sedna:dwarf,
Vesta:thing, Pallas:thing, Trappist-1:star, Kepler-22b:planet,
Large Magellanic Cloud:galaxy, Small Magellanic Cloud:galaxy, Sombrero Galaxy:galaxy,
Whirlpool Galaxy:galaxy, Triangulum Galaxy:galaxy, Crab Nebula:thing, Orion Nebula:thing,
Horsehead Nebula:thing, Pillars of Creation:thing, Voyager 1|Voyager:thing, James Webb Space Telescope|James Webb|JWST:thing,
Apollo 11:thing, Sputnik:thing, Curiosity|Curiosity rover:thing, Perseverance:thing
""")
ask("space", "", "Name something in space")
ask("space", "planet|dwarf|moon", "Name a planet, a dwarf planet or a moon")
ask("space", "shape|star", "Name a star or a constellation")

add_list("element", "a chemical element", """
oxygen:gas, hydrogen:gas, carbon, gold:metal, iron:metal, silver:metal, helium:gas noble,
nitrogen:gas, copper:metal, aluminum|aluminium:metal, sodium:metal, calcium:metal,
lead:metal, uranium:metal, neon:gas noble, platinum:metal, zinc:metal, mercury:metal,
chlorine:gas, potassium:metal, magnesium:metal, sulfur|sulphur, silicon, nickel:metal,
tin:metal, titanium:metal, plutonium:metal, lithium:metal, iodine, fluorine:gas,
phosphorus, argon:gas noble, cobalt:metal, chromium:metal, tungsten:metal, radium:metal,
radon:gas noble, krypton:gas noble, xenon:gas noble, boron, arsenic, bromine, manganese:metal,
beryllium:metal, cesium|caesium:metal, barium:metal, bismuth:metal, cadmium:metal,
francium:metal, gallium:metal, germanium, indium:metal, iridium:metal, molybdenum:metal,
osmium:metal, palladium:metal, rhodium:metal, rubidium:metal, ruthenium:metal,
scandium:metal, selenium, strontium:metal, tantalum:metal, tellurium, thallium:metal,
thorium:metal, vanadium:metal, yttrium:metal, zirconium:metal, niobium:metal, hafnium:metal,
rhenium:metal, antimony, polonium:metal, astatine, actinium:metal, protactinium:metal,
neptunium:metal, americium:metal, curium:metal, berkelium:metal, californium:metal,
einsteinium:metal, fermium:metal, mendelevium:metal, nobelium:metal, lawrencium:metal,
lanthanum:metal, cerium:metal, praseodymium:metal, neodymium:metal, promethium:metal,
samarium:metal, europium:metal, gadolinium:metal, terbium:metal, dysprosium:metal,
holmium:metal, erbium:metal, thulium:metal, ytterbium:metal, lutetium:metal,
technetium:metal, rutherfordium:metal, dubnium:metal, seaborgium:metal, bohrium:metal,
hassium:metal, meitnerium:metal, darmstadtium:metal, roentgenium:metal, copernicium:metal,
nihonium:metal, flerovium:metal, moscovium:metal, livermorium:metal, tennessine,
oganesson:gas noble
""")
ask("element", "", "Name a chemical element")
ask("element", "metal", "Name a metal on the periodic table")
ask("element", "gas", "Name an element that's a gas at room temperature")

add_list("gem", "a gem, rock or mineral", """
diamond:gem, ruby:gem, emerald:gem, sapphire:gem, gold, pearl:gem, amethyst:gem, opal:gem,
topaz:gem, jade:gem, crystal|quartz:gem, granite:rock, marble:rock, obsidian:rock,
limestone:rock, sandstone:rock, coal:rock, lava rock|basalt:rock, turquoise:gem, garnet:gem,
aquamarine:gem, onyx:gem, amber:gem, pumice:rock, slate:rock, shale:rock, chalk:rock,
flint:rock, gypsum, talc, salt|halite, mica, feldspar, pyrite|fool's gold, geode,
citrine:gem, peridot:gem, tanzanite:gem, tourmaline:gem, moonstone:gem, lapis lazuli:gem,
jasper:gem, agate:gem, malachite:gem, bloodstone:gem, tiger's eye|tigers eye:gem,
rose quartz:gem, zircon:gem, spinel:gem, alexandrite:gem, coral:gem, jet:gem, beryl:gem,
corundum, graphite, hematite, magnetite, calcite, fluorite, gneiss:rock, schist:rock,
quartzite:rock, conglomerate:rock, breccia:rock, tuff:rock, andesite:rock, rhyolite:rock,
diorite:rock, gabbro:rock, dolomite:rock, soapstone:rock, serpentine, kyanite, apatite,
galena, cinnabar, azurite, rhodochrosite, labradorite:gem, sunstone:gem, chrysoberyl:gem,
kunzite:gem, morganite:gem, iolite:gem, carnelian:gem, chalcedony:gem, sodalite:gem
""")
ask("gem", "", "Name a gem, a rock or a mineral")

add_list("code", "a programming language", """
Python, JavaScript|JS, Java, Scratch, C++|cpp|c plus plus, C, HTML, CSS, C#|c sharp|csharp,
Swift, Ruby, PHP, SQL, Go|Golang, Rust, Kotlin, TypeScript, Lua, R, MATLAB, Perl, BASIC,
Visual Basic, Assembly, Fortran, COBOL, Pascal, Lisp, Scheme, Haskell, Scala, Dart,
Julia, Objective-C, Bash|shell, PowerShell, Logo, Smalltalk, Prolog, Erlang, Elixir,
Clojure, F#|f sharp, OCaml, Groovy, Ada, Delphi, Racket, Elm, Zig, Nim, Crystal,
Snap, Blockly, GML|GameMaker Language, GDScript, Solidity, VHDL, Verilog, APL, Forth,
ALGOL, Simula, Brainfuck|brainf, Whitespace, LOLCODE, Kojo, Alice, Processing, Arduino
""")
ask("code", "", "Name a programming language")

add_list("pyword", "a word from Python", """
print:fn, input:fn, if:kw, else:kw, for:kw, while:kw, def:kw, return:kw, import:kw,
True:kw, False:kw, len:fn, range:fn, int:fn, str:fn, list:fn, and:kw, or:kw, not:kw,
in:kw, elif:kw, break:kw, continue:kw, None:kw, class:kw, float:fn, dict:fn, is:kw,
try:kw, except:kw, pass:kw, max:fn, min:fn, sum:fn, abs:fn, round:fn, sorted:fn,
type:fn, open:fn, bool:fn, tuple:fn, set:fn, from:kw, as:kw, with:kw, lambda:kw,
global:kw, finally:kw, raise:kw, enumerate:fn, zip:fn, map:fn, filter:fn, reversed:fn,
any:fn, all:fn, isinstance:fn, chr:fn, ord:fn, help:fn, yield:kw, del:kw, assert:kw,
nonlocal:kw, async:kw, await:kw, pow:fn, divmod:fn, hex:fn, bin:fn, oct:fn, format:fn,
id:fn, hash:fn, iter:fn, next:fn, repr:fn, eval:fn, exec:fn, dir:fn, vars:fn,
getattr:fn, setattr:fn, hasattr:fn, delattr:fn, callable:fn, super:fn, object:fn,
property:fn, staticmethod:fn, classmethod:fn, slice:fn, frozenset:fn, bytes:fn,
bytearray:fn, complex:fn, memoryview:fn, issubclass:fn, globals:fn, locals:fn,
compile:fn, ascii:fn, breakpoint:fn, aiter:fn, anext:fn
""")
ask("pyword", "kw", "Name a Python keyword (if, for…)")
ask("pyword", "fn", "Name a function or type built into Python (print, len…)")

add_list("computer", "a computer part or word", """
keyboard:part, mouse:part, monitor|screen:part, laptop, CPU|processor:part, RAM|memory:part,
hard drive|hdd:part, USB|usb drive|flash drive:part, speaker|speakers:part, headphones:part,
webcam|camera:part, printer:part, router, wifi|wi-fi, internet, website, email, app,
password, browser, download, upload, file, folder, desktop, icon, cursor, click,
motherboard:part, graphics card|gpu|video card:part, power supply|psu:part, fan:part,
SSD|solid state drive:part, microphone|mic:part, touchpad|trackpad:part, charger:part,
battery:part, cable, modem, server, cloud, network, bluetooth, bug, virus, malware,
firewall, algorithm, variable, loop, function, code, program, software, hardware,
operating system|os, byte, bit, pixel, megabyte, gigabyte, terabyte, kilobyte, binary,
database, spreadsheet, cache, cookie, url, html, domain, ip address, bandwidth, ethernet,
hotspot, scanner, projector, tablet, smartphone|phone, joystick|controller, stylus,
heat sink, bios, kernel, compiler, debugger, syntax, string, integer, boolean, array,
recursion, encryption, hacker, phishing, spam, backup, update, reboot|restart, login,
username, emoji, gif, jpeg|jpg, png, pdf, zip, terminal, command line, pixel art
""")
ask("computer", "part", "Name a part of a computer")
ask("computer", "", "Name a computer or internet word")

add_list("genre", "a kind of music", """
pop, rock, rap|hip hop|hip-hop, country, jazz, classical, r&b|rnb|rhythm and blues, reggae,
blues, metal|heavy metal, punk, edm|electronic, k-pop|kpop, disco, folk, gospel, soul,
funk, techno, house, dubstep, reggaeton, salsa, latin, indie, alternative, grunge,
emo, opera, musical theater|musicals|show tunes, christmas music, lo-fi|lofi, trap, drill,
bluegrass, rock and roll|rock n roll, motown, ska, swing, big band, bebop, ragtime,
mariachi, flamenco, tango, samba, bossa nova, afrobeats|afrobeat, dancehall, calypso,
zydeco, cajun, polka, bachata, merengue, cumbia, banda, corrido, j-pop|jpop, city pop,
trance, drum and bass, ambient, synthwave, new wave, garage, grime,
hyperpop, shoegaze, psychedelic rock, progressive rock|prog rock, hard rock, glam rock,
death metal, thrash metal, hardcore, pop punk, screamo, a cappella, barbershop, choral,
chant|gregorian chant, baroque, romantic, minimalism, sea shanty|shanty, lullaby,
nursery rhyme, chiptune|8-bit, soundtrack|film score, video game music, jingle, anthem
""")
ask("genre", "", "Name a kind (genre) of music")

add_list("dance", "a dance", """
ballet, hip hop, tap, salsa, waltz, tango, breakdance|breakdancing|breaking, jazz,
line dancing, square dance, swing, ballroom, cha-cha|cha cha, the floss|floss, the macarena|macarena,
the robot|robot, moonwalk, conga, limbo, polka, disco, flamenco, foxtrot, samba,
rumba, quickstep, jive, lindy hop, charleston, hula, belly dance|belly dancing,
irish dance|irish dancing|riverdance, clogging, contemporary, modern, lyrical, krumping,
popping, locking, voguing|vogue, twerk, cumbia, bachata, merengue, zumba, two-step|two step,
the twist|twist, the hustle|hustle, the electric slide|electric slide, cotton eye joe,
chicken dance, hokey pokey, cupid shuffle, dab, dougie, nae nae, whip, shuffle,
bhangra, bollywood, kathak, bharatanatyam, haka, capoeira, lambada,
mambo, paso doble, viennese waltz, maypole dance, morris dance, sword dance, can-can,
highland fling, polonaise, mazurka, minuet, gavotte, jig, reel, step dance, stomp
""")
ask("dance", "", "Name a dance")

add_list("game", "a board game, card game or playground game", """
chess:board, checkers|draughts:board, Monopoly:board, Uno:card, Scrabble:board, Clue|Cluedo:board,
Candy Land:board, Sorry:board, Battleship:board, Connect Four|Connect 4:board, Jenga,
Twister, Operation, poker:card, Go Fish:card, Old Maid:card, war:card, solitaire:card,
blackjack:card, Crazy Eights:card, Spoons:card, Go:board, Mancala:board, Backgammon:board,
Trouble:board, Guess Who:board, Life|The Game of Life:board, Risk:board, Catan|Settlers of Catan:board,
Ticket to Ride:board, Chutes and Ladders|Snakes and Ladders:board, Mouse Trap:board,
Hungry Hungry Hippos, Yahtzee, Boggle, Pictionary, Charades, Taboo, Apples to Apples:card,
Exploding Kittens:card, Dominoes|dominos, Bingo, Mahjong, Pente:board, Othello|Reversi:board,
Stratego:board, Scattergories, Codenames:card, Rummikub, Rummy:card, Gin Rummy:card,
Hearts:card, Spades:card, Euchre:card, Bridge:card, Cribbage:card, Canasta:card,
Speed:card, Slapjack:card, Egyptian Ratscrew:card, Pinochle:card, Skip-Bo:card,
Phase 10:card, tic-tac-toe|tic tac toe|noughts and crosses:board, hangman, dots and boxes,
tag:play, hide and seek:play, hopscotch:play, red rover:play, freeze tag:play,
duck duck goose:play, simon says:play, red light green light:play, four square:play,
tetherball:play, kickball:play, jump rope:play, marbles:play, jacks:play, capture the flag:play,
musical chairs:play, hot potato:play, sardines:play, kick the can:play, leapfrog:play,
rock paper scissors:play, cat's cradle:play, clapping games:play, double dutch:play,
Pandemic:board, Carcassonne:board, Dixit:board, Azul:board, Splendor:board, Mastermind:board,
Chinese checkers:board, Parcheesi|Ludo:board, Shogi:board, Xiangqi:board, Nine Men's Morris:board
""")
ask("game", "board", "Name a board game")
ask("game", "card", "Name a card game")
ask("game", "play", "Name a playground or party game (no board or cards)")

add_list("treat", "a sweet treat", """
chocolate, ice cream, cake, cookie|cookies, candy, cupcake, donut|doughnut, brownie|brownies,
pie, lollipop, cotton candy|candy floss, gummy bears|gummies, marshmallow|marshmallows,
pudding, cheesecake, popsicle|ice pop|ice lolly, jelly beans, caramel, fudge, muffin,
cinnamon roll, milkshake, sundae, banana split, s'mores, candy cane, licorice,
taffy|salt water taffy, gum|bubble gum|chewing gum, mints, toffee, peanut brittle,
churros, funnel cake, waffle, pancakes, crepe, macaron, eclair, cannoli, tiramisu,
gelato, sorbet, frozen yogurt|froyo, apple pie, pumpkin pie, pecan pie, key lime pie,
cobbler, crumble, trifle, jello|jelly, custard, flan, creme brulee, mousse, souffle,
baklava, mochi, churro, beignet, cream puff|profiterole, strudel, tart, scone, shortbread,
gingerbread, snickerdoodle, biscotti, madeleine, meringue, pavlova, truffle, bonbon,
praline, nougat, marzipan, halva, turkish delight, rock candy, candy corn, jawbreaker,
gumdrop, peppermint bark, rice krispie treat, lemon bar, whoopie pie,
ice cream sandwich, slushie|slushy, snow cone|shaved ice, kulfi, gulab jamun, brigadeiro,
alfajor, tres leches, dulce de leche, mooncake, dango, halo-halo, sticky toffee pudding
""")
ask("treat", "", "Name a sweet treat")

add_list("cheese", "a cheese or a pasta", """
cheddar:cheese, mozzarella:cheese, spaghetti:pasta, macaroni:pasta, parmesan:cheese,
swiss:cheese, american cheese|american:cheese, penne:pasta, lasagna:pasta, ravioli:pasta,
fettuccine:pasta, pepper jack:cheese, provolone:cheese, feta:cheese, cream cheese:cheese,
cottage cheese:cheese, brie:cheese, gouda:cheese, colby jack|colby:cheese, monterey jack:cheese,
linguine:pasta, rigatoni:pasta, rotini:pasta, bowtie|farfalle:pasta, tortellini:pasta,
ziti:pasta, angel hair|capellini:pasta, shells|conchiglie:pasta, elbow macaroni|elbows:pasta,
orzo:pasta, gnocchi:pasta, ricotta:cheese, blue cheese:cheese, goat cheese|chevre:cheese,
string cheese:cheese, muenster:cheese, havarti:cheese, camembert:cheese, gruyere:cheese,
asiago:cheese, manchego:cheese, halloumi:cheese, mascarpone:cheese, burrata:cheese,
pecorino:cheese, romano:cheese, gorgonzola:cheese, stilton:cheese, roquefort:cheese,
emmental:cheese, edam:cheese, jarlsberg:cheese, limburger:cheese, paneer:cheese,
queso fresco:cheese, cotija:cheese, oaxaca:cheese, raclette:cheese, fontina:cheese,
taleggio:cheese, wensleydale:cheese, red leicester:cheese, double gloucester:cheese,
pappardelle:pasta, tagliatelle:pasta, bucatini:pasta, vermicelli:pasta, fusilli:pasta,
cavatappi:pasta, orecchiette:pasta, cannelloni:pasta, manicotti:pasta, ditalini:pasta,
rotelle|wagon wheels:pasta, radiatori:pasta, campanelle:pasta, gemelli:pasta,
paccheri:pasta, cavatelli:pasta, stelline:pasta, acini di pepe:pasta,
lumache:pasta, mafalde:pasta, trofie:pasta, strozzapreti:pasta
""")
ask("cheese", "cheese", "Name a cheese")
ask("cheese", "pasta", "Name a shape of pasta")

add_list("spice", "a herb or spice", """
salt, pepper|black pepper, cinnamon, garlic, oregano, basil, paprika, chili powder,
ginger, cumin, nutmeg, parsley, rosemary, thyme, mint, vanilla, cilantro|coriander,
dill, bay leaf|bay leaves, cayenne, curry powder, turmeric, sage, onion powder,
garlic powder, cloves, allspice, red pepper flakes|crushed red pepper, chives,
mustard|mustard seed, sesame seeds|sesame, poppy seeds, cardamom, fennel seed, saffron,
tarragon, marjoram, lemongrass, star anise|anise, caraway, celery seed, fenugreek,
garam masala, five spice|chinese five spice, za'atar|zaatar, sumac, smoked paprika,
chipotle, ancho, wasabi, horseradish, white pepper, pink peppercorns, juniper berries,
mace, lavender, chamomile, lemon balm, curry leaves, kaffir lime leaves|makrut lime leaves,
galangal, asafoetida, ajwain, nigella seed, epazote, herbes de provence, italian seasoning,
old bay, cajun seasoning, everything bagel seasoning, msg, licorice root
""")
ask("spice", "", "Name a herb or a spice")

add_list("unit", "a unit of measurement", """
inch:length, foot|feet:length, yard:length, mile:length, meter|metre:length, centimeter|centimetre:length,
millimeter|millimetre:length, kilometer|kilometre:length, pound:weight, ounce:weight,
ton|tonne:weight, gram:weight, kilogram|kilo:weight, gallon:volume, quart:volume, pint:volume,
cup:volume, liter|litre:volume, milliliter|millilitre:volume, teaspoon:volume,
tablespoon:volume, second:time, minute:time, hour:time, day:time, week:time, month:time,
year:time, decade:time, century:time, millennium:time, degree, celsius, fahrenheit, kelvin,
volt, watt, amp|ampere, ohm, joule, newton, calorie, acre, hectare, mile per hour|mph,
light-year|light year:length, knot, fathom:length, furlong:length, league:length,
nautical mile:length, micrometer|micron:length, nanometer:length, stone:weight,
carat|karat:weight, grain:weight, milligram:weight, fluid ounce:volume, barrel:volume,
bushel:volume, peck:volume, cubic meter:volume, hertz, decibel, byte, bit, pixel,
horsepower, kilowatt, megawatt, pascal, bar, atmosphere, mole, candela, lumen, lux,
coulomb, farad, henry, tesla, weber, becquerel, sievert, gray, parsec:length,
astronomical unit|au:length, angstrom:length, hand:length, cubit:length, chain:length,
rod:length, span:length, fortnight:time, nanosecond:time, millisecond:time, leap year:time
""")
ask("unit", "", "Name a unit of measurement")
ask("unit", "length", "Name a unit for measuring length or distance")

add_list("holiday", "a holiday or celebration", """
Christmas, Halloween, Thanksgiving, Easter, New Year's Day|New Year|New Year's,
Valentine's Day|Valentines Day, Fourth of July|Independence Day|July 4th,
Birthday, Hanukkah|Chanukah, St. Patrick's Day|Saint Patrick's Day, Mother's Day, Father's Day,
Memorial Day, Labor Day, Veterans Day, Martin Luther King Jr. Day|MLK Day, Presidents' Day|Presidents Day,
New Year's Eve, Christmas Eve, Kwanzaa, Diwali, Ramadan, Eid|Eid al-Fitr, Passover,
Lunar New Year|Chinese New Year, Cinco de Mayo, Day of the Dead|Dia de los Muertos,
Groundhog Day, April Fools' Day|April Fools Day, Earth Day, Columbus Day|Indigenous Peoples' Day,
Juneteenth, Mardi Gras, Rosh Hashanah, Yom Kippur, Holi, Boxing Day, Good Friday,
Palm Sunday, Ash Wednesday, Lent, Advent, Epiphany, Pi Day, Arbor Day, Flag Day,
Grandparents Day, Teacher Appreciation Day, Black Friday, Cyber Monday, Leap Day,
Super Bowl Sunday, Canada Day, Bastille Day, Guy Fawkes Night|Bonfire Night,
Oktoberfest, Carnival, Hogmanay, Mid-Autumn Festival|Moon Festival, Dragon Boat Festival,
Lantern Festival, Obon, Tanabata, Songkran, Nowruz, Hajj, Eid al-Adha, Sukkot, Purim,
Shavuot, Vesak, Lohri, Pongal, Onam, Navratri, Raksha Bandhan, Anzac Day, Australia Day,
Waitangi Day, Remembrance Day, St. Andrew's Day, St. David's Day, Burns Night,
St. Lucia Day, Midsummer, Walpurgis Night, Hanami, Children's Day, Star Wars Day,
Talk Like a Pirate Day, World Kindness Day
""")
ask("holiday", "", "Name a holiday or a celebration")

add_list("feeling", "a feeling", """
happy, sad, angry|mad, scared|afraid, excited, nervous, tired, bored, surprised, worried,
lonely, jealous, proud, embarrassed, confused, calm, love, hate, joy, fear, anxious,
grateful|thankful, hopeful, frustrated, annoyed, disappointed, curious, shy, brave,
confident, guilty, ashamed, relieved, content, cheerful, grumpy, sleepy, hungry,
silly, stressed, overwhelmed, peaceful, safe, loved, hurt, upset, furious, terrified,
delighted, thrilled, ecstatic, miserable, gloomy, glum, depressed, hopeless, homesick,
nostalgic, amused, inspired, determined, motivated, impatient, irritated, envious,
insecure, sympathetic, compassionate, empathetic, disgusted, horrified, shocked,
startled, puzzled, bewildered, perplexed, satisfied, pleased, elated, euphoric,
melancholy, wistful, resentful, bitter, indifferent, apathetic, serene, tranquil,
enthusiastic, eager, restless, uneasy, tense, panicked, dread, awe, wonder, bliss,
regret, remorse, sorrow, grief, pity, contempt, scorn, smug, sheepish, flustered,
giddy, jittery, mellow, moody, cranky, sulky, weary, exhausted, energetic, hyper
""")
ask("feeling", "", "Name a feeling")

# "Starts with" prompts for more lists, for variety: every letter with enough answers.
LETTERS.extend(["colour", "clothes", "kitchen", "vehicle", "tool", "body", "language", "feeling",
                "element", "treat", "instrument", "furniture", "capital", "scientist", "myth"])
