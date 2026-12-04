# script: people
# Lists: people, jobs, myths and words, most familiar first. A famous person is matched
# by their last name too, so "Einstein" counts as "Albert Einstein".

add_list("job", "a job", """
teacher, doctor, nurse, police officer|cop|policeman|policewoman, firefighter|fireman, chef|cook,
farmer, lawyer, dentist, pilot, astronaut, engineer, scientist, artist, singer, actor|actress,
mechanic, plumber, electrician, carpenter, construction worker|builder, waiter|waitress|server,
cashier, vet|veterinarian, soldier, programmer|coder|software engineer|developer, writer|author,
musician, athlete, coach, principal, librarian, janitor|custodian, mail carrier|mailman|postman,
truck driver, bus driver, taxi driver, baker, barber, hairdresser|hairstylist, photographer,
designer, architect, accountant, banker, judge, president, mayor, senator, governor,
journalist|reporter, news anchor, dancer, painter, sculptor, comedian, magician, clown,
zookeeper, lifeguard, paramedic|emt, surgeon, pharmacist, therapist, psychologist,
counselor, secretary, receptionist, manager, ceo, entrepreneur, salesperson, realtor|real estate agent,
butcher, fisherman|fisher, lumberjack, miner, welder, roofer, painter and decorator,
gardener|landscaper, florist, tailor, seamstress, cobbler|shoemaker, jeweler, blacksmith,
locksmith, chemist, biologist, physicist, astronomer, geologist, archaeologist,
historian, mathematician, economist, professor, tutor, nanny|babysitter, maid|housekeeper,
butler, chauffeur, bodyguard, security guard, detective, spy, sheriff, park ranger,
game designer|game developer, animator, illustrator, editor, translator|interpreter,
youtuber|streamer, influencer, dj, producer, director, stunt double|stuntman, model,
referee|umpire, jockey, sailor, captain, flight attendant, air traffic controller,
nutritionist, optometrist, chiropractor, midwife, radiologist, anesthesiologist,
pediatrician, dermatologist, paralegal, notary, auditor, actuary, statistician, data scientist,
web designer, it technician|it support, cybersecurity analyst, sommelier, barista, bartender,
dishwasher, busboy, bellhop, concierge, usher, cartographer, surveyor, meteorologist,
zoologist, botanist, marine biologist, paleontologist, volcanologist, beekeeper, shepherd,
rancher, cowboy, dog walker, groomer, taxidermist, undertaker|mortician, chimney sweep,
glassblower, potter, puppeteer, ventriloquist, acrobat, juggler, mime, lion tamer
""")
ask("job", "", "Name a job")
LETTERS.append("job")

add_list("president", "a US president", """
George Washington|Washington, Abraham Lincoln|Lincoln|Abe Lincoln, Barack Obama|Obama,
Donald Trump|Trump, Joe Biden|Biden, Thomas Jefferson|Jefferson, John F. Kennedy|JFK|Kennedy|John Kennedy,
Franklin D. Roosevelt|FDR|Franklin Roosevelt, Theodore Roosevelt|Teddy Roosevelt|Roosevelt,
Ronald Reagan|Reagan, George W. Bush|Bush, Bill Clinton|Clinton, Richard Nixon|Nixon,
John Adams|Adams, George H. W. Bush, Jimmy Carter|Carter, Andrew Jackson|Jackson,
Ulysses S. Grant|Grant, Dwight D. Eisenhower|Eisenhower|Ike, Harry Truman|Truman,
Lyndon B. Johnson|LBJ, James Madison|Madison, James Monroe|Monroe, Woodrow Wilson|Wilson,
Gerald Ford|Ford, John Quincy Adams, Herbert Hoover|Hoover, Andrew Johnson,
William McKinley|McKinley, Calvin Coolidge|Coolidge, William Howard Taft|Taft,
James K. Polk|Polk, Grover Cleveland|Cleveland, Martin Van Buren|Van Buren,
William Henry Harrison, Benjamin Harrison, John Tyler|Tyler, Zachary Taylor|Taylor,
Millard Fillmore|Fillmore, Franklin Pierce|Pierce, James Buchanan|Buchanan,
Rutherford B. Hayes|Hayes, James Garfield|Garfield, Chester A. Arthur|Chester Arthur|Arthur,
Warren G. Harding|Harding
""")
ask("president", "", "Name a president of the United States")

add_list("scientist", "a scientist or inventor", """
Albert Einstein|Einstein, Isaac Newton|Newton, Thomas Edison|Edison, Marie Curie|Curie,
Charles Darwin|Darwin, Nikola Tesla|Tesla, Galileo|Galileo Galilei, Benjamin Franklin|Franklin,
Stephen Hawking|Hawking, Alexander Graham Bell|Graham Bell, the Wright brothers|Wright brothers|Orville Wright|Wilbur Wright,
Leonardo da Vinci|da Vinci, Bill Nye, Neil deGrasse Tyson, Isaac Asimov, Copernicus|Nicolaus Copernicus,
Aristotle, Archimedes, Pythagoras, Louis Pasteur|Pasteur, Alan Turing|Turing, Ada Lovelace|Lovelace,
Gregor Mendel|Mendel, George Washington Carver|Carver, Jane Goodall|Goodall, Carl Sagan|Sagan,
Johannes Kepler|Kepler, Michael Faraday|Faraday, Alexander Fleming|Fleming, Henry Ford,
Steve Jobs|Jobs, Bill Gates|Gates, Tim Berners-Lee|Berners-Lee, Rosalind Franklin,
James Watson|Watson, Francis Crick|Crick, Niels Bohr|Bohr, Max Planck|Planck,
Werner Heisenberg|Heisenberg, Erwin Schrodinger|Schrodinger, Richard Feynman|Feynman,
Dmitri Mendeleev|Mendeleev, Antoine Lavoisier|Lavoisier, Robert Hooke|Hooke,
Edwin Hubble|Hubble, Katherine Johnson, Grace Hopper|Hopper, Rachel Carson|Carson,
James Watt|Watt, Guglielmo Marconi|Marconi, Samuel Morse|Morse, Eli Whitney|Whitney,
Johannes Gutenberg|Gutenberg, Alessandro Volta|Volta, Andre-Marie Ampere|Ampere,
Georg Ohm|Ohm, James Clerk Maxwell|Maxwell, Ernest Rutherford|Rutherford, J. J. Thomson,
Enrico Fermi|Fermi, J. Robert Oppenheimer|Oppenheimer, Lise Meitner|Meitner,
Edward Jenner|Jenner, Jonas Salk|Salk, Hippocrates, Euclid, Carl Linnaeus|Linnaeus,
Alfred Nobel|Nobel, Rudolf Diesel|Diesel, Mae Jemison|Jemison, Sally Ride,
Hedy Lamarr|Lamarr, Barbara McClintock|McClintock, Chien-Shiung Wu, Srinivasa Ramanujan|Ramanujan,
Leonhard Euler|Euler, Carl Friedrich Gauss|Gauss, Rene Descartes|Descartes, Blaise Pascal|Pascal,
Gottfried Leibniz|Leibniz, John von Neumann|von Neumann, Claude Shannon|Shannon,
Emmy Noether|Noether, Tycho Brahe|Brahe, Ptolemy, Alhazen|Ibn al-Haytham, Al-Khwarizmi,
Mary Anning|Anning, Alfred Wegener|Wegener, Dorothy Hodgkin|Hodgkin, Linus Pauling|Pauling
""")
ask("scientist", "", "Name a famous scientist or inventor")

add_list("artist", "a painter, sculptor or composer", """
Leonardo da Vinci|da Vinci|Leonardo:paint, Pablo Picasso|Picasso:paint, Vincent van Gogh|van Gogh:paint,
Michelangelo:paint carve, Claude Monet|Monet:paint, Mozart|Wolfgang Amadeus Mozart:music,
Beethoven|Ludwig van Beethoven:music, Bach|Johann Sebastian Bach:music, Andy Warhol|Warhol:paint,
Frida Kahlo|Kahlo:paint, Salvador Dali|Dali:paint, Rembrandt:paint, Bob Ross:paint,
Georgia O'Keeffe|O'Keeffe:paint, Jackson Pollock|Pollock:paint, Raphael:paint,
Tchaikovsky|Pyotr Ilyich Tchaikovsky:music, Chopin|Frederic Chopin:music, Vivaldi|Antonio Vivaldi:music,
Banksy:paint, Edgar Degas|Degas:paint, Henri Matisse|Matisse:paint, Auguste Rodin|Rodin:carve,
Johannes Vermeer|Vermeer:paint, Paul Cezanne|Cezanne:paint, Pierre-Auguste Renoir|Renoir:paint,
Edvard Munch|Munch:paint, Gustav Klimt|Klimt:paint, Keith Haring|Haring:paint,
Jean-Michel Basquiat|Basquiat:paint, Roy Lichtenstein|Lichtenstein:paint, Norman Rockwell|Rockwell:paint,
Handel|George Frideric Handel:music, Haydn|Joseph Haydn:music, Schubert|Franz Schubert:music,
Brahms|Johannes Brahms:music, Wagner|Richard Wagner:music, Verdi|Giuseppe Verdi:music,
Debussy|Claude Debussy:music, Stravinsky|Igor Stravinsky:music, John Williams:music,
Hans Zimmer:music, Gershwin|George Gershwin:music, Scott Joplin:music, Duke Ellington:music,
Leonard Bernstein|Bernstein:music, Copland|Aaron Copland:music, Sousa|John Philip Sousa:music,
Liszt|Franz Liszt:music, Mendelssohn|Felix Mendelssohn:music, Puccini|Giacomo Puccini:music,
Rachmaninoff|Sergei Rachmaninoff:music, Grieg|Edvard Grieg:music, Dvorak|Antonin Dvorak:music,
Holst|Gustav Holst:music, Ravel|Maurice Ravel:music, Satie|Erik Satie:music, Philip Glass:music,
Botticelli|Sandro Botticelli:paint, Donatello:carve, Caravaggio:paint, Titian:paint,
El Greco:paint, Francisco Goya|Goya:paint, Diego Velazquez|Velazquez:paint, Paul Gauguin|Gauguin:paint,
Georges Seurat|Seurat:paint, Wassily Kandinsky|Kandinsky:paint, Piet Mondrian|Mondrian:paint,
Joan Miro|Miro:paint, Marc Chagall|Chagall:paint, Rene Magritte|Magritte:paint,
J. M. W. Turner|Turner:paint, John Constable|Constable:paint, Mary Cassatt|Cassatt:paint,
Winslow Homer|Homer:paint, Grant Wood:paint, Edward Hopper|Hopper:paint,
Jacob Lawrence:paint, Yayoi Kusama|Kusama:paint, Katsushika Hokusai|Hokusai:paint,
Alexander Calder|Calder:carve, Henry Moore:carve, Louise Bourgeois:carve, Bernini:carve,
Camille Claudel:carve, Augusta Savage:carve, Ai Weiwei:carve, Jeff Koons|Koons:carve
""")
ask("artist", "paint", "Name a famous painter")
ask("artist", "music", "Name a classical or film composer")
ask("artist", "", "Name a famous painter, sculptor or composer")

add_list("myth", "a god or creature of myth", """
Zeus:greek god, Thor:norse god, Poseidon:greek god, Hercules|Heracles:greek, Hades:greek god,
Athena:greek god, Apollo:greek god, Odin:norse god, Loki:norse god, Aphrodite:greek god,
Ares:greek god, Hermes:greek god, Artemis:greek god, Hera:greek god, Medusa:greek beast,
Cupid:roman god, Jupiter:roman god, Mars:roman god, Neptune:roman god, Venus:roman god,
Mercury:roman god, Pluto:roman god, dragon:beast, unicorn:beast, phoenix:beast, mermaid:beast,
centaur:greek beast, minotaur:greek beast, pegasus:greek beast, cyclops:greek beast,
griffin|gryphon:beast, kraken:norse beast, hydra:greek beast, sphinx:egypt beast,
cerberus:greek beast, Ra|Re:egypt god, Anubis:egypt god, Osiris:egypt god, Isis:egypt god,
Horus:egypt god, Set|Seth:egypt god, Bastet:egypt god, Thoth:egypt god, Freya|Freyja:norse god,
Frigg:norse god, Baldur|Balder:norse god, Tyr:norse god, Heimdall:norse god,
Dionysus|Bacchus:greek god, Hephaestus|Vulcan:greek god, Demeter|Ceres:greek god,
Persephone:greek god, Hestia|Vesta:greek god, Eros:greek god, Nike:greek god, Gaia:greek god,
Cronus|Kronos|Saturn:greek god, Atlas:greek, Prometheus:greek, Pandora:greek, Achilles:greek,
Odysseus|Ulysses:greek, Perseus:greek, Theseus:greek, Jason:greek, Icarus:greek, Orpheus:greek,
Narcissus:greek, Helen of Troy:greek, Janus:roman god, Juno:roman god, Minerva:roman god,
Diana:roman god, Romulus:roman, Remus:roman, siren:greek beast, harpy:greek beast,
chimera:greek beast, satyr:greek beast, nymph:greek beast, titan:greek beast, troll:norse beast,
giant:norse beast, valkyrie:norse beast, fenrir:norse beast, jormungandr:norse beast,
sleipnir:norse beast, yggdrasil:norse, Valhalla:norse, Asgard:norse, werewolf:beast,
vampire:beast, goblin:beast, elf|elves:beast, dwarf:beast, fairy:beast, ogre:beast,
gnome:beast, leprechaun:beast, banshee:beast, yeti|abominable snowman:beast,
bigfoot|sasquatch:beast, loch ness monster|nessie:beast, chupacabra:beast, basilisk:beast,
golem:beast, genie|djinn:beast, kitsune:beast, kappa:beast, oni:beast, wendigo:beast,
thunderbird:beast, quetzalcoatl:god, amaterasu:god, susanoo:god, ganesha:god, shiva:god,
vishnu:god, brahma:god, krishna:god, kali:god, hanuman:god, sun wukong|monkey king:beast,
anansi:beast, maui:god, pele:god
""")
ask("myth", "god", "Name a god or goddess from any myth")
ask("myth", "beast", "Name a creature from myth or legend")
ask("myth", "greek|roman", "Name someone or something from Greek or Roman myth")

add_list("language", "a language", """
English, Spanish, French, Chinese|Mandarin, German, Japanese, Italian, Russian, Arabic,
Korean, Portuguese, Hindi, Latin, Greek, Hebrew, Dutch, Swedish, Polish, Turkish,
Vietnamese, Cantonese, Irish|Gaelic|Irish Gaelic, Welsh, Scottish Gaelic, Norwegian,
Danish, Finnish, Icelandic, Ukrainian, Czech, Hungarian, Romanian, Bulgarian, Serbian,
Croatian, Persian|Farsi, Urdu, Bengali, Punjabi, Tamil, Telugu, Gujarati, Marathi,
Thai, Tagalog|Filipino, Indonesian, Malay, Swahili, Zulu, Xhosa, Afrikaans, Amharic,
Somali, Yoruba, Igbo, Hausa, Sign Language|ASL|American Sign Language, Navajo, Cherokee,
Hawaiian, Maori, Samoan, Tongan, Quechua, Guarani, Nahuatl, Mayan, Inuktitut, Basque,
Catalan, Galician, Breton, Cornish, Esperanto, Yiddish, Sanskrit, Estonian, Latvian,
Lithuanian, Slovak, Slovenian, Albanian, Macedonian, Belarusian, Georgian, Armenian,
Azerbaijani, Kazakh, Uzbek, Mongolian, Tibetan, Nepali, Sinhala, Burmese, Khmer, Lao,
Hmong, Pashto, Kurdish, Kinyarwanda, Shona, Wolof, Haitian Creole|Creole, Luxembourgish,
Maltese, Faroese, Klingon, Elvish, Old English, Ancient Egyptian, Aramaic, Coptic
""")
ask("language", "", "Name a language")

add_list("money", "a currency", """
dollar|us dollar, euro, pound|british pound|pound sterling, yen, peso, rupee, yuan|renminbi,
canadian dollar, australian dollar, franc|swiss franc, ruble|rouble, won, real|brazilian real,
rand, krona, krone, lira, shekel, dinar, dirham, riyal, baht, rupiah, ringgit, dong,
zloty, forint, koruna, kuna, lev, leu, hryvnia, lari, dram, manat, tenge, som, afghani,
taka, kyat, kip, riel, rufiyaa, tugrik, naira, cedi, shilling|kenyan shilling, birr,
kwacha, pula, metical, kwanza, dalasi, leone, ouguiya, ariary, colon, quetzal, lempira,
cordoba, balboa, bolivar, sol, guarani, boliviano, gourde, new zealand dollar, bitcoin,
doubloon, drachma, mark|deutsche mark, guilder, escudo, peseta, penny, cent,
nickel, dime, quarter, half dollar, sovereign, groat, farthing, ducat, florin, denarius
""")
ask("money", "", "Name a currency (money from any country or time)")
