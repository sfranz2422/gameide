# script: extra
# Lists added 2026-12-17 (the teacher's ask: new questions), most familiar first.
# Loaded before the others (scripts load in name order), but a list's place changes nothing:
# every prompt is shuffled into the days together.

add_list("drink", "a drink", """
water, milk:cold, orange juice|juice:cold, soda|pop|soft drink:cold, coffee:hot, tea:hot,
hot chocolate|hot cocoa|cocoa:hot, lemonade:cold, apple juice:cold, chocolate milk:cold,
iced tea:cold, smoothie:cold, milkshake|shake:cold, sports drink:cold, sparkling water|seltzer|soda water:cold,
energy drink:cold, root beer:cold, ginger ale:cold, cola:cold, iced coffee:cold, latte:hot,
cappuccino:hot, espresso:hot, mocha:hot, chai|chai tea:hot, green tea:hot, herbal tea:hot,
bubble tea|boba|boba tea:cold, slushie|slushy|slush:cold, cranberry juice:cold, grape juice:cold,
fruit punch|punch:cold, coconut water:cold, horchata:cold, agua fresca:cold, apple cider|cider:hot cold,
eggnog:cold, frappuccino|frappe:cold, americano:hot, matcha:hot, kombucha:cold, tomato juice:cold,
lassi:cold, almond milk:cold, oat milk:cold, soy milk:cold, buttermilk:cold, broth:hot, yerba mate|mate:hot,
macchiato:hot, cortado:hot, chamomile tea|chamomile:hot, peppermint tea:hot, earl grey:hot,
milk tea:hot cold, thai iced tea|thai tea:cold, limeade:cold, cream soda:cold, tonic water|tonic:cold
""")
ask("drink", "", "Name a drink")
ask("drink", "hot", "Name a hot drink")

add_list("uscity", "a US city", """
New York|New York City|NYC:big, Los Angeles|LA:big, Chicago:big, Houston:big, Miami, Boston:cap,
Washington|Washington DC|DC:big, San Francisco, Seattle, Las Vegas, Philadelphia:big, Dallas:big,
Atlanta:cap, Denver:cap, Phoenix:cap big, San Diego:big, Detroit, Orlando, New Orleans, Nashville:cap,
Austin:cap big, San Antonio:big, Portland, Baltimore, Pittsburgh, Cleveland, Minneapolis,
St. Louis|Saint Louis, Kansas City, Memphis, Charlotte:big, Indianapolis:cap big, Columbus:cap big,
Cincinnati, Milwaukee, Salt Lake City:cap, Honolulu:cap, Sacramento:cap, Tampa, Jacksonville:big,
Buffalo, Albany:cap, Richmond:cap, Raleigh:cap, Oklahoma City:cap, Omaha, Tucson, Albuquerque,
Anchorage, Boise:cap, Hartford:cap, Providence:cap, Fort Worth:big, El Paso, San Jose:big,
Oakland, Louisville, Birmingham, Charleston:cap, Savannah, Newark, Baton Rouge:cap, Little Rock:cap,
Des Moines:cap, Madison:cap, Lansing:cap, Springfield:cap, Tallahassee:cap, Montgomery:cap,
Jackson:cap, Annapolis:cap, Trenton:cap, Harrisburg:cap, Columbia:cap, Atlantic City,
Santa Fe:cap, Cheyenne:cap, Helena:cap, Bismarck:cap, Pierre:cap, Lincoln:cap, Topeka:cap,
Frankfort:cap, Concord:cap, Montpelier:cap, Augusta:cap, Dover:cap, Juneau:cap, Olympia:cap,
Salem:cap, Carson City:cap, Reno, Spokane, Tacoma, Fresno, Long Beach, Anaheim, Scranton,
Rochester, Syracuse, Burlington, Fargo, Sioux Falls, Wichita, Tulsa, Knoxville,
Chattanooga, Lexington, Greensboro, Durham, Norfolk, Virginia Beach, Key West, Fort Lauderdale
""")
ask("uscity", "", "Name a city in the United States")
ask("uscity", "cap", "Name a US state capital")

add_list("landmark", "a famous landmark", """
Eiffel Tower, Statue of Liberty, Great Wall of China|Great Wall, pyramids|Pyramids of Giza|Great Pyramid,
Taj Mahal, Colosseum, Big Ben, Mount Rushmore, Golden Gate Bridge, Stonehenge, White House,
Empire State Building, Grand Canyon, Leaning Tower of Pisa|Tower of Pisa, Sydney Opera House,
Machu Picchu, Christ the Redeemer, Niagara Falls, Space Needle, Hollywood Sign, Gateway Arch,
Lincoln Memorial, Washington Monument, Sphinx|Great Sphinx, Buckingham Palace, Tower Bridge,
London Eye, Arc de Triomphe, Louvre, Notre-Dame|Notre Dame, Parthenon, Acropolis, Kremlin,
Red Square, Burj Khalifa, Petra, Angkor Wat, Chichen Itza, Mount Fuji, Mount Everest,
Times Square, Central Park, Brooklyn Bridge, Alamo, Liberty Bell, Capitol|US Capitol,
Pentagon, Yellowstone, Old Faithful, Hoover Dam, Alcatraz, Las Vegas Strip, CN Tower,
Sagrada Familia, Neuschwanstein Castle|Neuschwanstein, Brandenburg Gate, Berlin Wall,
Tower of London, Westminster Abbey, Edinburgh Castle, Trevi Fountain, Vatican|St. Peter's Basilica,
Sistine Chapel, Forbidden City, Terracotta Army, Petronas Towers, Uluru|Ayers Rock,
Great Barrier Reef, Victoria Falls, Kilimanjaro|Mount Kilimanjaro, Moai|Easter Island heads,
Hagia Sophia, Blue Mosque, Mont Saint-Michel, Alhambra, Versailles|Palace of Versailles,
Mount Vernon, Independence Hall, Hollywood Walk of Fame, Willis Tower|Sears Tower, Cloud Gate|The Bean,
Space Center Houston, Kennedy Space Center, Pike Place Market, Fenway Park, Wrigley Field
""")
ask("landmark", "", "Name a famous landmark or building")

add_list("room", "a room", """
bedroom, kitchen, bathroom, living room, dining room, garage, basement, attic, closet,
office, laundry room, family room, hallway|hall, porch, guest room, playroom, den, nursery,
pantry, study, mudroom, sunroom, library, cellar, foyer|entryway, game room, gym,
classroom, cafeteria|lunchroom, gymnasium, auditorium, locker room, lobby, waiting room,
break room, conference room|meeting room, storage room|storeroom, utility room, workshop,
studio, loft, balcony, home theater|theater room|media room, wine cellar,
panic room, walk-in closet, master bedroom, powder room, half bath, guest bathroom,
music room, art room, science lab|lab|laboratory, computer lab, nurse's office, principal's office,
staff room|teachers' lounge, boiler room, server room, greenhouse, sauna
""")
ask("room", "", "Name a room in a house or a school")

add_list("carpart", "a part of a car or a bike", """
wheel:both, tire|tyre:both, steering wheel:car, seat:both, engine:car, brakes|brake:both,
door:car, window:car, mirror|rearview mirror|side mirror:car, headlights|headlight:car, horn:car,
seat belt|seatbelt:car, trunk:car, hood:car, windshield:car, windshield wipers|wipers:car,
bumper:car, gas pedal|accelerator:car, gas tank|fuel tank:car, battery:car, radio:car,
pedals|pedal:bike, chain:bike, handlebars|handlebar:bike, bell:bike, gears|gear:both,
kickstand:bike, spokes|spoke:both, frame:both, gear shift|gearshift|stick shift:car, dashboard:car,
speedometer:car, odometer:car, airbag|airbags:car, exhaust|exhaust pipe|tailpipe:car, muffler:car,
license plate:car, taillights|taillight|brake lights:car, turn signal|blinker|indicator:car,
spare tire:car, glove box|glove compartment:car, sunroof:car, cup holder:car, transmission:car,
radiator:car, alternator:car, axle:both, spark plug|spark plugs:car, clutch:car, oil filter:car,
fender:both, grille|grill:car, hubcap:car, rim|rims:both, piston|pistons:car, crankshaft:car,
derailleur:bike, crank|cranks:bike, saddle:bike, reflector|reflectors:both, mudguard:bike, inner tube:both,
fuel injector:car, catalytic converter:car, suspension:both, shock absorbers|shocks:both, ignition:car,
headrest:car, armrest:car, cruise control:car, GPS:car, backup camera:car
""")
ask("carpart", "", "Name a part of a car or a bike")

add_list("bread", "a bread", """
white bread, wheat bread|whole wheat, bagel, croissant, baguette|french bread, tortilla, pita,
sourdough, rye, bun|hamburger bun, roll|dinner roll, biscuit, cornbread, english muffin, muffin,
naan, focaccia, ciabatta, brioche, pretzel, garlic bread, multigrain, pumpernickel, flatbread,
challah, banana bread, zucchini bread, matzo|matzah, soda bread, crumpet, scone,
cinnamon roll, monkey bread, raisin bread, toast, breadstick|breadsticks, hoagie|sub roll,
kaiser roll, potato bread, hawaiian roll, fry bread, injera, chapati|roti, paratha, lavash,
arepa, pupusa, bao|steamed bun, milk bread, pan dulce|concha, bolillo, damper, stollen,
panettone, babka, hot cross bun, sandwich bread, sprouted bread, gluten-free bread
""")
ask("bread", "", "Name a kind of bread")

add_list("mountain", "a mountain or range", """
Mount Everest|Everest:peak, Rocky Mountains|Rockies:range, Alps:range, Himalayas:range,
Appalachian Mountains|Appalachians:range, Mount Kilimanjaro|Kilimanjaro:peak, Mount Fuji|Fuji:peak,
Andes:range, Mount Rushmore:peak, Mount Saint Helens|Mount St. Helens:peak, Denali|Mount McKinley:peak,
K2:peak, Matterhorn:peak, Sierra Nevada:range, Mount Rainier:peak, Pikes Peak:peak,
Smoky Mountains|Great Smoky Mountains:range, Mount Olympus:peak, Mont Blanc:peak, Mount Vesuvius|Vesuvius:peak,
Mount Etna|Etna:peak, Ural Mountains|Urals:range, Pyrenees:range, Atlas Mountains:range,
Mount Whitney:peak, Mount Hood:peak, Mount Washington:peak, Cascades|Cascade Range:range,
Blue Ridge Mountains|Blue Ridge:range, Adirondacks:range, Catskills:range, White Mountains:range,
Green Mountains:range, Ozarks|Ozark Mountains:range, Black Hills:range, Grand Teton|Tetons:peak range,
Mauna Kea:peak, Mauna Loa:peak, Aconcagua:peak, Mount Elbrus|Elbrus:peak, Mount Kenya:peak,
Ben Nevis:peak, Mount Sinai:peak, Mount Ararat|Ararat:peak, Annapurna:peak, Kangchenjunga:peak,
Mount Cook|Aoraki:peak, Table Mountain:peak, Dolomites:range, Carpathians:range, Apennines:range,
Scottish Highlands|Highlands:range, Caucasus:range, Hindu Kush:range, Karakoram:range,
Mount Kosciuszko:peak, Popocatepetl:peak, Chimborazo:peak, Cotopaxi:peak, Mount Shasta:peak,
Longs Peak:peak, Half Dome:peak, El Capitan:peak, Mount Mitchell:peak, Stone Mountain:peak
""")
ask("mountain", "", "Name a mountain or a mountain range")

add_list("greek", "a Greek letter", """
alpha, beta, pi, omega, delta, gamma, sigma, theta, lambda, epsilon, mu, zeta, phi, psi,
kappa, rho, tau, chi, eta, iota, nu, xi, omicron, upsilon
""")
ask("greek", "", "Name a letter of the Greek alphabet")

add_list("subject", "a school subject", """
math|maths|mathematics, English, science, history, art, music, gym|PE|physical education,
biology, chemistry, physics, geography, Spanish, French, computer science|coding|programming,
health, algebra, geometry, calculus, economics, government|civics, psychology, drama|theater,
reading, writing, social studies, world history, US history|American history, statistics,
German, Chinese|Mandarin, Japanese, Latin, Italian, band, choir|chorus, orchestra, photography,
engineering, robotics, journalism, sociology, philosophy, anatomy, earth science, environmental science,
astronomy, trigonometry, accounting, business, marketing, law, medicine, nursing, architecture,
culinary arts|cooking, woodshop|shop, ceramics|pottery, graphic design, film, dance, debate,
public speaking, creative writing, literature, anthropology, archaeology, linguistics, geology,
ecology, genetics, nutrition, finance, personal finance, sign language|ASL, theology|religion,
political science, international relations, criminal justice, forensics, marine biology,
computer engineering, data science, cybersecurity, animation, game design, health science
""")
ask("subject", "", "Name a subject you could study in school or college")

add_list("material", "a material", """
wood, plastic, metal, glass, paper, cotton, steel, iron, stone, rubber, leather, wool,
cardboard, gold, silver, concrete, brick, clay, aluminum|aluminium, copper, silk, nylon,
polyester, denim, ceramic, porcelain, marble, granite, sand, cement, foam, wax, fabric|cloth,
bamboo, cork, velvet, linen, fleece, felt, vinyl, spandex|lycra, rayon, canvas, tin, brass,
bronze, titanium, carbon fiber, fiberglass, plywood, styrofoam, plaster, asphalt, tar, chalk,
graphite, cashmere, suede, satin, lace, burlap, tweed, corduroy, flannel, acrylic, resin,
silicone, kevlar, gravel, slate, limestone, sandstone, terracotta, stainless steel, wicker,
rattan, papier-mache, mother of pearl, ivory, horn, bone, straw, hemp, jute
""")
ask("material", "", "Name a material things are made from")
