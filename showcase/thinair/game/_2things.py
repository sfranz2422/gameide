# script: things
# Lists: everyday things, most familiar first.

add_list("food", "a food or dish", """
pizza:it, hamburger|burger:us, hot dog:us, spaghetti:it, taco|tacos:mx, sandwich, french fries|fries|chips:us,
mac and cheese|macaroni and cheese:us, chicken nuggets|nuggets:us, sushi:jp, burrito:mx, salad,
pancakes|pancake:us, waffles|waffle, soup, steak, fried chicken:us, grilled cheese:us, lasagna:it,
nachos:mx, quesadilla:mx, cereal, toast, bacon, eggs|egg, ice cream, cake, cookie|cookies,
pie, donut|doughnut, muffin, bagel, cheeseburger:us, ramen:jp, fried rice:cn, dumplings|dumpling:cn,
enchilada|enchiladas:mx, meatballs|meatball:it, ravioli:it, pasta:it, chili:us, popcorn,
pretzel|pretzels:de, croissant:fr, french toast, omelette|omelet:fr, mashed potatoes,
corn dog:us, meatloaf:us, pot roast:us, barbecue|bbq|ribs:us, buffalo wings|chicken wings|wings:us,
lobster roll:us, clam chowder|chowder:us, gumbo:us, jambalaya:us, cornbread:us, biscuits and gravy:us,
apple pie:us, brownie|brownies:us, cheesecake, cupcake, churro|churros:mx es, guacamole:mx,
salsa:mx, tamale|tamales:mx, fajitas|fajita:mx, tostada:mx, pozole:mx, mole:mx, elote:mx,
spring roll|egg roll:cn, orange chicken:cn, kung pao chicken:cn, chow mein|lo mein:cn,
sweet and sour chicken:cn, peking duck:cn, dim sum:cn, wonton|wontons:cn, mapo tofu:cn,
hot pot:cn, teriyaki:jp, tempura:jp, udon:jp, miso soup:jp, onigiri:jp, mochi:jp, katsu:jp,
gyoza:jp, curry, tikka masala|chicken tikka masala:in, naan:in, samosa:in, biryani:in, dal|dhal:in,
butter chicken:in, tandoori chicken:in, pad thai:th, tom yum:th, green curry:th, pho:vn,
banh mi:vn, kimchi:kr, bibimbap:kr, bulgogi:kr, tteokbokki:kr, korean barbecue:kr,
fettuccine alfredo|alfredo:it, risotto:it, gnocchi:it, tiramisu:it, gelato:it, calzone:it,
bruschetta:it, carbonara:it, pesto:it, minestrone:it, focaccia:it, cannoli:it, panini:it,
crepe|crepes:fr, quiche:fr, baguette:fr, ratatouille:fr, souffle:fr, escargot:fr,
creme brulee:fr, macaron|macarons:fr, french onion soup:fr, coq au vin:fr, bouillabaisse:fr,
fish and chips:gb, shepherd's pie:gb, bangers and mash:gb, scone|scones:gb, sunday roast:gb,
full english breakfast:gb, yorkshire pudding:gb, haggis:gb, bratwurst:de, schnitzel:de,
sauerkraut:de, strudel|apple strudel:de, paella:es, tapas:es, gazpacho:es, tortilla espanola:es,
hummus, falafel, kebab|kabob, gyro, shawarma, pita, baklava, moussaka:gr, spanakopita:gr,
tzatziki, pierogi:pl, borscht, goulash, poutine:ca, empanada|empanadas, ceviche, arepa,
feijoada, jollof rice, injera, couscous, tagine, bobotie, meat pie, pavlova, lamington,
vegemite, fondue, raclette, smorgasbord, meatball sub, sloppy joe:us, tater tots:us,
cobbler:us, pot pie:us, s'mores:us, jello|jelly:us, pudding, granola, oatmeal|porridge, yogurt,
casserole, stew, curry puff, spring onion pancake, congee
""")
ask("food", "", "Name a food or a dish")
ask("food", "it", "Name an Italian food")
ask("food", "mx", "Name a Mexican food")
ask("food", "cn|jp|kr|th|vn|in", "Name a food from Asia")
ask("food", "us", "Name a food that's very American")
LETTERS.append("food")

add_list("sport", "a sport", """
soccer|football:ball team, basketball:ball team, baseball:ball team, american football|gridiron:ball team,
tennis:ball, volleyball:ball team, golf:ball, swimming:water, hockey|ice hockey:team winter,
softball:ball team, track|track and field, running, boxing, wrestling, gymnastics, skiing:winter,
snowboarding:winter, skateboarding, surfing:water, cycling|biking, bowling:ball,
lacrosse:ball team, rugby:ball team, cricket:ball team, badminton, table tennis|ping pong:ball,
figure skating|ice skating:winter, karate, judo, taekwondo, fencing, archery, diving:water,
water polo:ball water team, rowing:water, sailing:water, kayaking:water, canoeing:water,
horse riding|horseback riding|equestrian, rodeo, motocross, nascar|car racing|auto racing|racing,
formula one|formula 1|f1, marathon, triathlon, weightlifting, powerlifting, rock climbing|climbing,
dodgeball:ball team, kickball:ball team, handball:ball team, field hockey:ball team,
curling:winter team, bobsled|bobsleigh:winter, luge:winter, skeleton:winter, biathlon:winter,
ski jumping:winter, speed skating:winter, cross-country skiing:winter, polo:ball team,
squash:ball, racquetball:ball, pickleball:ball, disc golf, ultimate frisbee|ultimate:team,
cornhole, darts, billiards|pool|snooker, mma|mixed martial arts, kickboxing, sumo, kendo,
jiu-jitsu|jiu jitsu, parkour, bmx, mountain biking, wakeboarding:water, water skiing:water,
bodyboarding:water, snorkeling:water, scuba diving:water, synchronized swimming|artistic swimming:water,
paddleboarding:water, kitesurfing:water, windsurfing:water, sepak takraw:ball, hurling:ball team,
gaelic football:ball team, australian rules football|aussie rules:ball team, netball:ball team,
korfball:ball team, bandy:winter team, shot put, discus, javelin, pole vault, high jump,
long jump, hurdles, decathlon, heptathlon, orienteering, croquet:ball, bocce:ball,
petanque:ball, skeet shooting|shooting, cheerleading, jump rope, roller skating, roller derby,
hang gliding, skydiving, bungee jumping, base jumping, tug of war, sled dog racing|mushing:winter
""")
ask("sport", "", "Name a sport")
ask("sport", "ball", "Name a sport played with a ball")
ask("sport", "team", "Name a team sport")
ask("sport", "water|winter", "Name a water sport or a winter sport")
LETTERS.append("sport")

add_list("instrument", "a musical instrument", """
piano:keys, guitar:string, drums|drum:hit, violin:string, flute:wood, trumpet:brass,
saxophone|sax:wood, clarinet:wood, cello:string, harp:string, ukulele:string, trombone:brass,
bass|bass guitar:string, tuba:brass, harmonica:wood, xylophone:hit, tambourine:hit,
triangle:hit, banjo:string, keyboard:keys, organ:keys, accordion:keys, recorder:wood,
french horn|horn:brass, oboe:wood, bagpipes|bagpipe:wood, cymbals|cymbal:hit, bongos:hit,
maracas:hit, viola:string, double bass|upright bass|contrabass:string, bassoon:wood,
piccolo:wood, synthesizer|synth:keys, electric guitar:string, snare drum:hit,
bass drum:hit, timpani|kettle drum:hit, glockenspiel:hit, marimba:hit, vibraphone:hit,
cowbell:hit, gong:hit, castanets:hit, djembe:hit, conga:hit, steel drum|steelpan:hit,
cajon:hit, mandolin:string, sitar:string, lute:string, lyre:string, zither:string,
dulcimer:string, harpsichord:keys, celesta:keys, cornet:brass, flugelhorn:brass,
euphonium:brass, sousaphone:brass, bugle:brass, kazoo:wood, pan flute|panpipes:wood,
ocarina:wood, didgeridoo:wood, tin whistle|penny whistle:wood, melodica:keys,
theremin, kalimba|thumb piano:hit, tabla:hit, shamisen:string, koto:string,
erhu:string, balalaika:string, bouzouki:string, oud:string, tambura:string,
english horn|cor anglais:wood, contrabassoon:wood, alphorn:brass, shofar:brass,
washboard:hit, spoons:hit, handbells|bells:hit, chimes|wind chimes:hit, autoharp:string
""")
ask("instrument", "", "Name a musical instrument")
ask("instrument", "string", "Name a stringed instrument")
ask("instrument", "brass|wood", "Name an instrument you blow into")
ask("instrument", "hit", "Name an instrument you hit or shake")

add_list("colour", "a colour", """
red, blue, green, yellow, orange, purple, pink, black, white, brown, gray|grey, gold, silver,
teal, turquoise, navy|navy blue, maroon, magenta, cyan, lavender, beige, tan, violet, indigo,
lime|lime green, crimson, scarlet, burgundy, peach, coral, mint|mint green, olive, aqua,
cream, ivory, sky blue, baby blue, hot pink, salmon, mauve, lilac, plum, rose, ruby,
emerald, jade, sapphire, cobalt, royal blue, charcoal, khaki, mustard, rust, copper,
bronze, amber, chartreuse, fuchsia, periwinkle, cerulean, ochre, sepia, taupe, mahogany,
chocolate, coffee, caramel, honey, lemon, sand, slate, steel blue, forest green,
kelly green, sea green, sage, seafoam, eggplant, raspberry, cherry, wine, brick red,
vermilion, saffron, puce, ecru, umber, sienna, burnt orange, tangerine, apricot, mulberry,
orchid, heliotrope, ultramarine, azure, celadon, viridian, cinnabar, gamboge, aubergine
""")
ask("colour", "", "Name a colour")
ask("colour", "~e ~r", "Name a colour with both an E and an R in it")

add_list("clothes", "something you wear", """
shirt|t-shirt|tshirt|t shirt:top, pants|trousers:legs, shoes|shoe:feet, socks|sock:feet, hat:head,
jacket:top, dress, skirt:legs, shorts:legs, jeans:legs, sweater|jumper:top, hoodie:top,
coat:top, boots|boot:feet, sneakers|trainers:feet, scarf, gloves|glove:hands, mittens:hands,
pajamas|pyjamas, underwear, belt, tie|necktie, sandals:feet, flip flops|flip-flops:feet,
cap|baseball cap:head, sunglasses, glasses, watch, necklace, bracelet, ring, earrings,
backpack, vest:top, suit, tuxedo, robe|bathrobe, swimsuit|bathing suit|swimming costume,
leggings:legs, sweatpants:legs, tank top:top, blouse:top, polo|polo shirt:top, cardigan:top,
raincoat:top, parka:top, overalls, jumpsuit, uniform, apron, slippers:feet, heels|high heels:feet,
loafers:feet, beanie:head, helmet:head, crown:head, beret:head, cowboy hat:head, headband:head,
bandana, earmuffs:head, mask, bow tie, cufflinks, brooch, purse|handbag, wallet, umbrella,
kilt:legs, sari, kimono, poncho, cape|cloak, toga, tunic:top, blazer:top, windbreaker:top,
fleece:top, turtleneck:top, crop top:top, camisole:top, onesie, romper, tights:legs,
stockings:legs, capris:legs, cargo pants:legs, joggers:legs, chinos:legs, khakis:legs,
clogs:feet, moccasins:feet, wellies|rain boots|wellington boots:feet, cleats:feet,
espadrilles:feet, fedora:head, bowler hat|derby:head, top hat:head, sombrero:head,
turban:head, hijab:head, visor:head, tiara:head, balaclava:head, sash, suspenders|braces,
shawl, stole, veil, sarong, lederhosen, dirndl, hanbok, dashiki, kaftan|caftan
""")
ask("clothes", "", "Name something you wear")
ask("clothes", "head", "Name something you wear on your head")
ask("clothes", "feet", "Name something you wear on your feet")

add_list("kitchen", "something in a kitchen", """
fridge|refrigerator, stove|oven, microwave, sink, toaster, fork, spoon, knife, plate, bowl,
cup, mug, glass, pot, pan|frying pan, spatula, blender, dishwasher, freezer, kettle,
coffee maker|coffee machine, cutting board|chopping board, whisk, ladle, tongs, can opener,
bottle opener, peeler, grater, colander|strainer, measuring cup, measuring spoons,
rolling pin, oven mitt|oven glove, apron, dish towel|tea towel, sponge, dish soap,
trash can|bin|garbage can, paper towels, napkin, table, chair, cabinet|cupboard, drawer,
counter|countertop, toaster oven, air fryer, slow cooker|crock pot, pressure cooker|instant pot,
rice cooker, mixer|stand mixer, food processor, juicer, waffle iron|waffle maker,
griddle, wok, saucepan, baking sheet|baking tray|cookie sheet, muffin tin, cake pan,
mixing bowl, salt shaker, pepper grinder|pepper mill, spice rack, timer, thermometer,
scale|kitchen scale, pitcher|jug, teapot, thermos, lunchbox, tupperware|container,
aluminum foil|tin foil|foil, plastic wrap|cling film, chopsticks, skewer, mortar and pestle,
garlic press, zester, mandoline, sieve, funnel, baster, pastry brush, cookie cutter,
ice cube tray, ice maker, range hood, dish rack, trivet, placemat, butter dish, bread box,
bread maker, popcorn maker, kitchen island, tablecloth, salad spinner, nutcracker,
egg timer, potato masher, pizza cutter, ice cream scoop, corkscrew, carafe, gravy boat,
ramekin, casserole dish, dutch oven, cast iron skillet|skillet, steamer, double boiler
""")
ask("kitchen", "", "Name something you'd find in a kitchen")

add_list("vehicle", "a vehicle", """
car:road, bus:road, truck:road, train:rail, plane|airplane|aeroplane:air, bike|bicycle:road,
boat:water, motorcycle|motorbike:road, helicopter:air, ship:water, van:road, taxi|cab:road,
scooter:road, skateboard:road, subway|metro|underground:rail, tractor:road, rocket:air space,
submarine:water, ambulance:road, fire truck|fire engine:road, police car:road, jeep:road,
limo|limousine:road, school bus:road, pickup truck|pickup:road, suv:road, minivan:road,
tank:road, golf cart:road, canoe:water, kayak:water, sailboat:water, yacht:water,
ferry:water, cruise ship:water, jet ski:water, speedboat:water, raft:water, hot air balloon:air,
blimp|airship:air, jet:air, glider:air, space shuttle:air space, spaceship|spacecraft:air space,
tram|streetcar|trolley:rail, cable car:rail, monorail:rail, bulldozer:road, excavator|digger:road,
forklift:road, dump truck:road, cement mixer:road, crane:road, garbage truck:road,
tow truck:road, snowplow:road, snowmobile:snow, sled|sledge:snow, sleigh:snow,
toboggan:snow, segway:road, unicycle:road, tricycle:road, go-kart|go kart:road,
rv|camper|motorhome:road, semi|semi truck|eighteen wheeler:road, convertible:road,
race car:road, dune buggy:road, quad|atv|four-wheeler:road, moped:road, rickshaw:road,
tuk tuk:road, carriage|horse and carriage|buggy:road, wagon:road, stagecoach:road,
chariot:road, gondola:water, paddle boat:water, hovercraft:water, tugboat:water,
barge:water, aircraft carrier:water, battleship:water, catamaran:water, rowboat:water,
pontoon:water, zeppelin:air, seaplane:air, drone:air, fighter jet:air, biplane:air,
lunar rover|moon buggy:space, satellite:space, bullet train:rail, steam train:rail,
handcar:rail, ski lift|chairlift:snow
""")
ask("vehicle", "", "Name a vehicle")
ask("vehicle", "water|air", "Name something that floats or flies you somewhere")

add_list("tool", "a tool", """
hammer, screwdriver, wrench|spanner, saw, drill, pliers, tape measure|measuring tape, shovel|spade,
rake, ladder, axe|ax, scissors, level, nail, screw, sandpaper, chisel, crowbar, flashlight|torch,
toolbox, glue gun|hot glue gun, stapler, paintbrush, paint roller, wheelbarrow, hoe, pickaxe,
mallet, sledgehammer, hacksaw, chainsaw, jigsaw, circular saw, sander, router, lathe,
clamp, vise|vice, file, rasp, awl, socket wrench|ratchet, allen key|allen wrench|hex key,
utility knife|box cutter, pocket knife, multitool, soldering iron, wire cutters, wire strippers,
stud finder, putty knife, trowel, caulk gun, plunger, pipe wrench, monkey wrench, tin snips,
bolt cutters, hand plane|plane, spirit level, square|try square, protractor, ruler,
compass, magnifying glass, tweezers, pitchfork, sickle, scythe, shears|hedge shears,
pruning shears|secateurs, leaf blower, lawn mower, hose, sprinkler, nail gun, staple gun,
heat gun, air compressor, jack|car jack, tire iron, pry bar, anvil,
tongs, bellows, whetstone|sharpening stone, plumb bob, chalk line, sawhorse, workbench
""")
ask("tool", "", "Name a tool")

add_list("furniture", "a piece of furniture", """
chair, table, bed, couch|sofa, desk, dresser, bookshelf|bookcase, lamp, stool, bench,
cabinet, nightstand|bedside table, coffee table, rocking chair, recliner, armchair,
futon, bunk bed, crib|cot, wardrobe|armoire, closet, mirror, ottoman|footstool, rug|carpet,
shelf, tv stand, desk chair|office chair, dining table, highchair|high chair, beanbag|bean bag,
hammock, chest|trunk, toy box, hutch, sideboard|buffet, chest of drawers, vanity,
loveseat, sectional, chaise longue|chaise lounge, daybed, hope chest, filing cabinet,
headboard, bar stool, folding chair, picnic table, swing, porch swing, deck chair|lawn chair,
sun lounger, bedside lamp, floor lamp, chandelier, curtains, blinds, coat rack|hat stand,
umbrella stand, shoe rack, end table|side table, console table, nesting tables, credenza,
secretary desk, roll-top desk, canopy bed, four-poster bed, murphy bed, waterbed, trundle bed,
cradle, bassinet, playpen, changing table, room divider|screen, pouf, settee, divan,
chesterfield, bergere, wingback chair, papasan chair, throne, pew, lectern|podium
""")
ask("furniture", "", "Name a piece of furniture")

add_list("shape", "a shape", """
circle, square, triangle, rectangle, star, heart, oval, diamond|rhombus, pentagon, hexagon,
octagon, cube, sphere, cylinder, cone, pyramid, trapezoid|trapezium, parallelogram,
crescent|half moon|moon, semicircle, arrow, cross, heptagon, nonagon, decagon, dodecagon,
prism, cuboid|rectangular prism, ellipse, kite, spiral, ring|annulus, torus|donut,
tetrahedron, octahedron, dodecahedron, icosahedron, hemisphere, polygon, quadrilateral,
right triangle, equilateral triangle, isosceles triangle, scalene triangle, obtuse triangle,
acute triangle, rhombohedron, ellipsoid, helix, mobius strip, lune, sector, chevron,
teardrop, trefoil, quatrefoil, hendecagon|undecagon, triangular prism, hexagonal prism
""")
ask("shape", "", "Name a shape (flat or solid)")

add_list("body", "a part of the body", """
head:out, arm:out, leg:out, hand:out, foot|feet:out, eye|eyes:out, nose:out, mouth:out,
ear|ears:out, hair:out, finger|fingers:out, toe|toes:out, knee:out, elbow:out, heart:in,
brain:in, stomach|belly|tummy:in, neck:out, shoulder:out, back:out, chest:out, teeth|tooth:out,
tongue:out, lips|lip:out, skin:out, bone|bones:in, lungs|lung:in, liver:in, kidney|kidneys:in,
face:out, chin:out, cheek|cheeks:out, forehead:out, eyebrow|eyebrows:out, eyelash|eyelashes:out,
wrist:out, ankle:out, heel:out, thumb:out, nail|fingernail|toenail:out, hip:out, waist:out,
thigh:out, calf:out, shin:out, palm:out, knuckle:out, belly button|navel:out,
skull:in bone, spine|backbone:in bone, ribs|rib:in bone, muscle|muscles:in, blood:in,
veins|vein:in, intestines|intestine|guts:in, bladder:in, throat:in, jaw:out bone,
eyelid:out, pupil:out, iris:out, nostril:out, earlobe:out, armpit:out, collarbone|clavicle:bone in,
pelvis:bone in, femur|thigh bone:bone in, tibia|shinbone:bone in, fibula:bone in,
humerus:bone in, radius:bone in, ulna:bone in, kneecap|patella:bone in, sternum|breastbone:bone in,
scapula|shoulder blade:bone in, vertebra|vertebrae:bone in, coccyx|tailbone:bone in,
mandible:bone in, cranium:bone in, metacarpal:bone in, phalanges|phalanx:bone in,
tarsal:bone in, stirrup|stapes:bone in, anvil|incus:bone in, hammer|malleus:bone in,
pancreas:in, gallbladder:in, appendix:in, spleen:in, esophagus|oesophagus:in, trachea|windpipe:in,
diaphragm:in, tonsils|tonsil:in, thyroid:in, larynx|voice box:in, uvula:in, retina:in,
cornea:in, eardrum:in, cochlea:in, artery|arteries:in, tendon:in, ligament:in, cartilage:in,
achilles tendon:in, biceps:in, triceps:in, quadriceps|quads:in, hamstring:in, abs:in,
glutes:in, temple:out, sideburns:out, cuticle:out, freckles:out, dimple:out, adam's apple:out
""")
ask("body", "", "Name a part of the body")
ask("body", "in", "Name a part of the body you can't see from outside")
ask("body", "bone", "Name a bone")
