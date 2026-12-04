# script: nature
# Lists: living things and weather, most familiar first. Animal tags: mammal bird fish
# reptile amphibian bug (insects, spiders and the like) sea (lives in the sea) farm.

add_list("animal", "an animal", """
dog|puppy:mammal farm, cat|kitten:mammal, lion:mammal, elephant:mammal, tiger:mammal, horse|pony:mammal farm,
cow|cattle:mammal farm, monkey:mammal, giraffe:mammal, bear:mammal, pig:mammal farm, zebra:mammal,
rabbit|bunny:mammal farm, mouse:mammal, snake:reptile, shark:fish sea, dolphin:mammal sea,
whale:mammal sea, chicken|hen|rooster:bird farm, duck:bird farm, eagle:bird, penguin:bird sea,
sheep|lamb:mammal farm, goat:mammal farm, fish, frog:amphibian, turtle:reptile, wolf:mammal,
fox:mammal, deer:mammal, owl:bird, kangaroo:mammal, panda:mammal, koala:mammal,
gorilla:mammal, cheetah:mammal, hippo|hippopotamus:mammal, rhino|rhinoceros:mammal,
crocodile:reptile, alligator:reptile, lizard:reptile, bee|honeybee:bug, ant:bug, butterfly:bug,
spider:bug, squirrel:mammal, rat:mammal, hamster:mammal, parrot:bird, octopus:sea,
jellyfish:sea, crab:sea, lobster:sea, seal:mammal sea, otter:mammal, beaver:mammal,
raccoon:mammal, skunk:mammal, camel:mammal, llama:mammal farm, alpaca:mammal farm,
donkey:mammal farm, moose:mammal, bat:mammal, sloth:mammal, chimpanzee|chimp:mammal,
orangutan:mammal, leopard:mammal, jaguar:mammal, panther:mammal, cougar|puma|mountain lion:mammal,
polar bear:mammal, grizzly bear|grizzly:mammal, hedgehog:mammal, porcupine:mammal,
turkey:bird farm, goose:bird farm, swan:bird, flamingo:bird, peacock:bird, pigeon:bird,
crow:bird, robin:bird, cardinal:bird, blue jay:bird, hawk:bird, falcon:bird,
hummingbird:bird, ostrich:bird, emu:bird, seagull|gull:bird sea, pelican:bird sea,
woodpecker:bird, sparrow:bird, toucan:bird, vulture:bird, goldfish:fish, salmon:fish sea,
tuna:fish sea, clownfish:fish sea, starfish|sea star:sea, seahorse:fish sea, squid:sea,
stingray:fish sea, eel:fish sea, catfish:fish, trout:fish, bass:fish, cod:fish sea,
swordfish:fish sea, piranha:fish, worm|earthworm:bug, snail:bug, ladybug|ladybird:bug,
grasshopper:bug, cricket:bug, mosquito:bug, fly|housefly:bug, dragonfly:bug,
beetle:bug, caterpillar:bug, moth:bug, scorpion:bug, cockroach|roach:bug, termite:bug,
wasp:bug, hornet:bug, firefly:bug, centipede:bug, tick:bug, flea:bug,
gecko:reptile, iguana:reptile, chameleon:reptile, tortoise:reptile, cobra:reptile,
python:reptile, rattlesnake:reptile, boa constrictor|boa:reptile, komodo dragon:reptile,
toad:amphibian, salamander:amphibian, newt:amphibian, axolotl:amphibian, walrus:mammal sea,
sea lion:mammal sea, manatee:mammal sea, narwhal:mammal sea, orca|killer whale:mammal sea,
blue whale:mammal sea, humpback whale:mammal sea, sea otter:mammal sea, sea turtle:reptile sea,
coral:sea, clam:sea, oyster:sea, shrimp:sea, sea urchin:sea, anemone|sea anemone:sea,
hyena:mammal, warthog:mammal, meerkat:mammal, lemur:mammal, baboon:mammal, gazelle:mammal,
antelope:mammal, wildebeest|gnu:mammal, buffalo:mammal, bison:mammal, yak:mammal,
reindeer|caribou:mammal, elk:mammal, badger:mammal, weasel:mammal, ferret:mammal, mole:mammal,
chipmunk:mammal, gopher:mammal, groundhog|woodchuck:mammal, armadillo:mammal, anteater:mammal,
opossum|possum:mammal, platypus:mammal, wombat:mammal, wallaby:mammal, tasmanian devil:mammal,
guinea pig:mammal, gerbil:mammal, chinchilla:mammal, red panda:mammal, snow leopard:mammal,
lynx:mammal, bobcat:mammal, ocelot:mammal, coyote:mammal, jackal:mammal, dingo:mammal,
mongoose:mammal, tapir:mammal, okapi:mammal, aardvark:mammal, pangolin:mammal, ibex:mammal,
mink:mammal, marmot:mammal, capybara:mammal, vole:mammal, shrew:mammal, lemming:mammal,
heron:bird, stork:bird, crane:bird, kiwi:bird, puffin:bird sea, albatross:bird sea,
cockatoo:bird, macaw:bird, parakeet|budgie:bird, canary:bird, finch:bird, bluebird:bird,
magpie:bird, raven:bird, kingfisher:bird, quail:bird farm, pheasant:bird, condor:bird,
osprey:bird, roadrunner:bird, swallow:bird, starling:bird, wren:bird, oriole:bird,
mockingbird:bird, nightingale:bird, dodo:bird, cassowary:bird, kookaburra:bird,
barracuda:fish sea, mackerel:fish sea, halibut:fish sea, sardine:fish sea, anchovy:fish sea,
herring:fish sea, flounder:fish sea, pufferfish|blowfish:fish sea, angelfish:fish sea,
guppy:fish, carp:fish, koi:fish, pike:fish, perch:fish, sturgeon:fish, marlin:fish sea,
manta ray:fish sea, hammerhead shark|hammerhead:fish sea, great white shark|great white:fish sea,
anglerfish:fish sea, lionfish:fish sea, betta|betta fish:fish, tilapia:fish,
mantis|praying mantis:bug, stick insect:bug, cicada:bug, aphid:bug, louse|lice:bug,
silverfish:bug, earwig:bug, millipede:bug, tarantula:bug, black widow:bug, slug:bug,
leech:bug, krill:sea, barnacle:sea, sea cucumber:sea, nautilus:sea, cuttlefish:sea,
sand dollar:sea, sponge:sea, gila monster:reptile, monitor lizard:reptile, anaconda:reptile,
viper:reptile, mamba|black mamba:reptile, king cobra:reptile, garter snake:reptile,
gharial:reptile, caiman:reptile, bullfrog:amphibian, tree frog:amphibian,
poison dart frog:amphibian, caecilian:amphibian, quokka:mammal, numbat:mammal,
echidna:mammal, kinkajou:mammal, fossa:mammal, binturong:mammal, saiga:mammal,
dugong:mammal sea, beluga:mammal sea, vaquita:mammal sea
""")
ask("animal", "", "Name an animal")
ask("animal", "mammal", "Name a mammal")
ask("animal", "bird", "Name a bird")
ask("animal", "fish", "Name a fish")
ask("animal", "sea", "Name something that lives in the sea")
ask("animal", "bug", "Name an insect, spider or other creepy-crawly")
ask("animal", "reptile|amphibian", "Name a reptile or an amphibian")
ask("animal", "farm", "Name an animal you might find on a farm")
LETTERS.append("animal")

add_list("fruit", "a fruit", """
apple:red green, banana:yellow, orange:orange, strawberry:red berry, grape:purple green,
watermelon:red green, pineapple:yellow tropical, mango:orange tropical, peach:orange, pear:green,
cherry:red, blueberry:blue berry, lemon:yellow, lime:green, raspberry:red berry, kiwi:green,
cantaloupe:orange, coconut:tropical, plum:purple, blackberry:purple berry,
grapefruit:pink, avocado:green, tomato:red, cranberry:red berry, apricot:orange,
pomegranate:red, papaya:orange tropical, honeydew:green, nectarine:orange, tangerine:orange,
clementine:orange, fig:purple, date, raisin, passion fruit:purple tropical,
dragon fruit:pink tropical, guava:tropical, lychee:tropical, star fruit|carambola:yellow tropical,
persimmon:orange, kumquat:orange, mandarin:orange, blood orange:red,
gooseberry:green berry, elderberry:purple berry, boysenberry:purple berry, mulberry:purple berry,
huckleberry:purple berry, currant|blackcurrant|redcurrant:berry, quince:yellow, plantain:yellow tropical,
jackfruit:tropical, durian:tropical, rambutan:red tropical, mangosteen:purple tropical,
tamarind, olive:green, cucumber:green, pumpkin:orange, prune, jujube, loquat:orange,
feijoa:green, cherimoya:green tropical, soursop:green tropical, acai:purple berry,
goji berry:red berry, lingonberry:red berry, cloudberry:orange berry, salak, yuzu:yellow,
pomelo:yellow, ugli fruit, horned melon|kiwano:orange
""")
ask("fruit", "", "Name a fruit")
ask("fruit", "red|pink", "Name a fruit that's red or pink inside or out")
ask("fruit", "berry", "Name a berry")
ask("fruit", "tropical", "Name a tropical fruit")
ask("fruit", "orange|yellow", "Name a fruit that's orange or yellow")

add_list("veg", "a vegetable", """
carrot:root, broccoli:green, potato:root, corn|sweetcorn, lettuce:green leaf, tomato,
cucumber:green, onion:root, peas|pea:green, green beans|green bean|string beans:green,
spinach:green leaf, celery:green, pepper|bell pepper:pepper, cabbage:green leaf,
cauliflower, pumpkin, zucchini|courgette:green, mushroom, garlic:root, sweet potato|yam:root,
asparagus:green, eggplant|aubergine, kale:green leaf, beet|beetroot:root, radish:root,
squash, brussels sprouts|brussel sprouts|brussels sprout:green, artichoke:green, avocado:green,
okra:green, turnip:root, jalapeno:pepper, chili pepper|chili|chilli:pepper, leek, scallion|green onion,
butternut squash, parsnip:root, collard greens|collards:green leaf, arugula|rocket:green leaf,
bok choy|pak choi:green leaf, edamame:green, lima beans|lima bean:green, kidney beans|kidney bean,
black beans|black bean, chickpeas|chickpea|garbanzo beans, lentils|lentil, shallot:root,
ginger:root, rhubarb, fennel, endive:leaf, radicchio:leaf, watercress:leaf, chard|swiss chard:leaf,
kohlrabi, rutabaga|swede:root, jicama:root, cassava|yuca:root, taro:root, daikon:root,
horseradish:root, celeriac:root, bamboo shoots, bean sprouts, snow peas|snow pea:green,
habanero:pepper, poblano:pepper, serrano:pepper, cayenne:pepper, spaghetti squash, acorn squash,
romaine:leaf, iceberg lettuce:leaf, water chestnut, seaweed|kelp, tomatillo, chayote,
sunchoke|jerusalem artichoke:root, mustard greens:leaf, broccolini, romanesco, salsify:root
""")
ask("veg", "", "Name a vegetable")
ask("veg", "green", "Name a green vegetable")
ask("veg", "root", "Name a vegetable that grows underground")

add_list("flower", "a flower or plant", """
rose:flower, sunflower:flower, daisy:flower, tulip:flower, lily:flower, dandelion:flower,
cactus, orchid:flower, daffodil:flower, poppy:flower, lavender:flower, carnation:flower,
violet:flower, marigold:flower, lilac:flower, hibiscus:flower, iris:flower, pansy:flower,
peony:flower, chrysanthemum|mum:flower, lotus:flower, clover, ivy, fern, moss, grass,
bamboo, aloe|aloe vera, poison ivy, venus flytrap, magnolia:flower, jasmine:flower,
gardenia:flower, buttercup:flower, petunia:flower, geranium:flower, zinnia:flower,
dahlia:flower, begonia:flower, azalea:flower, hydrangea:flower, honeysuckle:flower,
morning glory:flower, forget-me-not:flower, snapdragon:flower, gladiolus:flower,
bluebell:flower, crocus:flower, hyacinth:flower, cherry blossom:flower, lily of the valley:flower,
water lily:flower, poinsettia:flower, foxglove:flower, wisteria:flower, camellia:flower,
cosmos:flower, aster:flower, sweet pea:flower, bird of paradise:flower, protea:flower,
edelweiss:flower, primrose:flower, anemone:flower, ranunculus:flower, freesia:flower,
amaryllis:flower, heather:flower, thistle:flower, sage, basil, mint, rosemary, thyme,
dill, parsley, cilantro|coriander, oregano, chamomile:flower, catnip, milkweed, goldenrod,
nettle|stinging nettle, sorrel, succulent, seaweed, lichen
""")
ask("flower", "flower", "Name a flower")
ask("flower", "", "Name a plant (not a tree)")

add_list("tree", "a tree", """
oak, pine, maple, palm|palm tree, apple tree|apple, christmas tree, birch, willow|weeping willow,
cherry tree|cherry, redwood, sequoia, spruce, fir, cedar, elm, ash, aspen, poplar, cypress,
magnolia, dogwood, beech, sycamore, hickory, walnut, chestnut, olive tree|olive,
coconut tree|coconut palm, banana tree, orange tree, lemon tree, peach tree, pear tree,
bamboo, cottonwood, hemlock, juniper, larch, yew, eucalyptus, baobab, mahogany, teak,
ebony, acacia, banyan, cork oak, ginkgo, hawthorn, holly, linden|lime tree, alder,
hazel, rowan, mangrove, joshua tree, sassafras, catalpa, tulip tree, buckeye,
horse chestnut, pecan, almond tree, fig tree, date palm, monkey puzzle, dragon tree,
rubber tree, cinnamon tree, balsa, bristlecone pine, giant sequoia, douglas fir, tamarack,
mesquite, jacaranda, kapok, cacao tree, myrtle, laurel, boxwood, rhododendron
""")
ask("tree", "", "Name a kind of tree")

add_list("dino", "a dinosaur or prehistoric animal", """
tyrannosaurus rex|t rex|trex|tyrannosaurus:meat, triceratops:plant, velociraptor|raptor:meat,
stegosaurus:plant, brachiosaurus:plant, pterodactyl|pteranodon:fly, spinosaurus:meat,
diplodocus:plant, ankylosaurus:plant, brontosaurus|apatosaurus:plant, allosaurus:meat,
parasaurolophus:plant, iguanodon:plant, mammoth|woolly mammoth, saber-toothed tiger|sabertooth|smilodon,
mosasaurus:sea, plesiosaurus|plesiosaur:sea, megalodon:sea, dilophosaurus:meat,
pachycephalosaurus:plant, compsognathus:meat, gallimimus, carnotaurus:meat, giganotosaurus:meat,
archaeopteryx:fly, quetzalcoatlus:fly, ichthyosaurus|ichthyosaur:sea, dimetrodon,
mastodon, dodo, oviraptor, deinonychus:meat, troodon:meat, therizinosaurus, utahraptor:meat,
baryonyx:meat, suchomimus:meat, argentinosaurus:plant, maiasaura:plant, protoceratops:plant,
styracosaurus:plant, edmontosaurus:plant, corythosaurus:plant, megalosaurus:meat,
ceratosaurus:meat, coelophysis:meat, microraptor:fly, sinosauropteryx, kentrosaurus:plant,
camarasaurus:plant, titanosaur:plant, liopleurodon:sea, elasmosaurus:sea, dunkleosteus:sea,
trilobite:sea, ammonite:sea, megatherium|giant sloth, woolly rhinoceros|woolly rhino,
irish elk, glyptodon, terror bird, cave bear, dire wolf, sarcosuchus, deinosuchus,
pachyrhinosaurus:plant, nodosaurus:plant, euoplocephalus:plant, albertosaurus:meat,
gorgosaurus:meat, tarbosaurus:meat, majungasaurus:meat, amargasaurus:plant, mamenchisaurus:plant
""")
ask("dino", "", "Name a dinosaur or other prehistoric animal")

add_list("dog", "a dog breed", """
labrador|labrador retriever|lab, golden retriever, german shepherd, poodle, bulldog, beagle,
chihuahua, pug, dachshund|wiener dog|sausage dog, husky|siberian husky, rottweiler,
boxer, pit bull|pitbull, dalmatian, corgi, great dane, shih tzu, yorkshire terrier|yorkie,
border collie, collie, pomeranian, doberman|doberman pinscher, french bulldog|frenchie,
golden doodle|goldendoodle, labradoodle, saint bernard|st bernard, greyhound,
australian shepherd|aussie, maltese, cocker spaniel, bernese mountain dog,
chow chow|chow, akita, shiba inu, schnauzer, basset hound, bloodhound, mastiff,
newfoundland, jack russell|jack russell terrier, bichon frise|bichon, havanese,
cavalier king charles spaniel|cavalier, boston terrier, shar pei, alaskan malamute|malamute,
samoyed, weimaraner, vizsla, whippet, irish setter, english setter, pointer,
springer spaniel, sheepdog|old english sheepdog, sheltie|shetland sheepdog, papillon,
pekingese, lhasa apso, bull terrier, scottish terrier|scottie, west highland terrier|westie,
airedale, cairn terrier, wolfhound|irish wolfhound, afghan hound, borzoi, saluki,
basenji, rhodesian ridgeback, cane corso, great pyrenees, leonberger, bullmastiff,
chinese crested, xoloitzcuintli|xolo, italian greyhound, miniature pinscher|min pin,
affenpinscher, brussels griffon, keeshond, schipperke, puli, komondor,
coonhound, plott hound, catahoula, australian cattle dog|blue heeler|heeler,
belgian malinois|malinois, dogue de bordeaux, newfypoo, cockapoo, maltipoo, pomsky
""")
ask("dog", "", "Name a breed of dog")

add_list("weather", "a kind of weather", """
rain, snow, sun|sunny|sunshine, wind|windy, cloud|cloudy, storm, thunder, lightning, hail,
fog, tornado, hurricane, rainbow, sleet, blizzard, drizzle, thunderstorm, frost, ice,
heat wave, drought, flood, mist, breeze, gale, monsoon, typhoon, cyclone, dust storm,
sandstorm, hailstorm, ice storm, freezing rain, humidity, smog, haze, dew, overcast,
squall, downpour, shower, flurry|flurries, whiteout, cold front, warm front, heat,
waterspout, derecho, nor'easter, polar vortex, el nino, la nina, sunbow, graupel,
black ice, chinook, sirocco, mistral, aurora|northern lights
""")
ask("weather", "", "Name a kind of weather")
