# script: geo
# Lists: places. Each is written MOST FAMILIAR FIRST (to a student in the US): where an
# answer falls in its prompt's answers is how rare it is. Tags after ":" let prompts
# ask for part of a list. Countries: af as eu na sa oc (continent), lock (no coast).

add_list("country", "a country", """
United States|USA|US|America|United States of America|the US:na, Canada:na, Mexico:na, China:as,
Japan:as, France:eu, Germany:eu, Italy:eu, Spain:eu, England:eu, United Kingdom|UK|Britain|Great Britain:eu,
Russia:eu as, Brazil:sa, Australia:oc, India:as, Egypt:af, Ireland:eu,
South Korea|Korea:as, North Korea:as, Greece:eu, Argentina:sa, Peru:sa, Chile:sa, Colombia:sa,
Cuba:na, Jamaica:na, Puerto Rico:na, Kenya:af, Nigeria:af, South Africa:af, Israel:as, Iran:as,
Iraq:as, Afghanistan:as lock, Vietnam:as, Thailand:as, Philippines:as, Sweden:eu, Norway:eu,
Switzerland:eu lock, Netherlands|Holland:eu, Portugal:eu, Poland:eu, Ukraine:eu, Scotland:eu,
Wales:eu, New Zealand:oc, Turkey|Turkiye:as eu, Saudi Arabia:as, Pakistan:as, Indonesia:as,
Venezuela:sa, Ecuador:sa, Bolivia:sa lock, Haiti:na, Dominican Republic:na, Guatemala:na,
Honduras:na, El Salvador:na, Nicaragua:na, Costa Rica:na, Panama:na, Belgium:eu, Austria:eu lock,
Denmark:eu, Finland:eu, Iceland:eu, Morocco:af, Ethiopia:af lock, Ghana:af, Somalia:af,
Sudan:af, Libya:af, Algeria:af, Tunisia:af, Madagascar:af, Congo|Republic of the Congo:af,
Democratic Republic of the Congo|DRC|DR Congo:af, Uganda:af lock, Tanzania:af, Rwanda:af lock,
Zimbabwe:af lock, Syria:as, Lebanon:as, Jordan:as, Kuwait:as, Qatar:as,
United Arab Emirates|UAE:as, Singapore:as, Malaysia:as, Taiwan:as, Mongolia:as lock,
Nepal:as lock, Bangladesh:as, Sri Lanka:as, Cambodia:as, Laos:as lock, Myanmar|Burma:as,
Czech Republic|Czechia:eu lock, Hungary:eu lock, Romania:eu, Bulgaria:eu, Serbia:eu lock,
Croatia:eu, Slovakia:eu lock, Slovenia:eu, Bosnia and Herzegovina|Bosnia:eu, Albania:eu,
North Macedonia|Macedonia:eu lock, Montenegro:eu, Kosovo:eu lock, Moldova:eu lock, Belarus:eu lock,
Lithuania:eu, Latvia:eu, Estonia:eu, Luxembourg:eu lock, Monaco:eu, Vatican City|Vatican|Holy See:eu lock,
San Marino:eu lock, Liechtenstein:eu lock, Andorra:eu lock, Malta:eu, Cyprus:eu as,
Paraguay:sa lock, Uruguay:sa, Guyana:sa, Suriname:sa, Belize:na, Bahamas|The Bahamas:na,
Barbados:na, Trinidad and Tobago:na, Grenada:na, Saint Lucia:na, Dominica:na,
Antigua and Barbuda:na, Saint Kitts and Nevis:na, Saint Vincent and the Grenadines:na,
Fiji:oc, Papua New Guinea:oc, Samoa:oc, Tonga:oc, Solomon Islands:oc, Vanuatu:oc,
Kiribati:oc, Micronesia:oc, Marshall Islands:oc, Palau:oc, Tuvalu:oc, Nauru:oc,
Senegal:af, Mali:af lock, Niger:af lock, Chad:af lock, Cameroon:af, Ivory Coast|Cote d'Ivoire:af,
Liberia:af, Sierra Leone:af, Guinea:af, Mozambique:af, Angola:af, Namibia:af, Botswana:af lock,
Zambia:af lock, Malawi:af lock, Mauritania:af, Gabon:af, Eritrea:af, Djibouti:af,
Burkina Faso:af lock, Benin:af, Togo:af, Gambia|The Gambia:af, Guinea-Bissau:af,
Equatorial Guinea:af, Central African Republic:af lock, South Sudan:af lock, Burundi:af lock,
Lesotho:af lock, Eswatini|Swaziland:af lock, Mauritius:af, Seychelles:af, Comoros:af,
Cape Verde|Cabo Verde:af, Sao Tome and Principe:af, Kazakhstan:as lock, Uzbekistan:as lock,
Turkmenistan:as lock, Kyrgyzstan:as lock, Tajikistan:as lock, Azerbaijan:as, Armenia:as lock,
Georgia:as, Oman:as, Yemen:as, Bahrain:as, Bhutan:as lock, Maldives:as, Brunei:as,
East Timor|Timor-Leste:as, Palestine:as
""")
ask("country", "", "Name a country")
ask("country", "af", "Name a country in Africa")
ask("country", "eu", "Name a country in Europe")
ask("country", "as", "Name a country in Asia")
ask("country", "sa", "Name a country in South America")
ask("country", "na", "Name a country in North America (Central America and the Caribbean count)")
ask("country", "oc", "Name a country in Oceania (Australia and the Pacific islands)")
ask("country", "lock", "Name a country with no coast (landlocked)")
ask("country", "_", "Name a country with more than one word in its name")
ask("country", "~z", "Name a country with a Z in its name")
LETTERS.append("country")

add_list("state", "a US state", """
California, Texas, Florida, New York, Hawaii, Alaska, Washington, Ohio, Georgia, Arizona,
Colorado, Michigan, Illinois, Nevada, Oregon, Pennsylvania, Virginia, North Carolina,
Tennessee, Kentucky, Utah, New Jersey, Massachusetts, Louisiana, Alabama, Indiana,
South Carolina, Mississippi, Missouri, Oklahoma, Kansas, Iowa, Minnesota, Wisconsin,
Maine, Montana, Idaho, Wyoming, Nebraska, Arkansas, New Mexico, Maryland, Connecticut,
West Virginia, South Dakota, North Dakota, Vermont, New Hampshire, Rhode Island, Delaware
""")
ask("state", "", "Name a US state")
ask("state", "_", "Name a US state with two words in its name")
ask("state", "^m", "Name a US state that starts with M")
ask("state", "^n", "Name a US state that starts with N")
ask("state", "~k", "Name a US state with a K in its name")

add_list("capital", "a capital city", """
Washington DC|Washington|Washington D.C.:na, London:eu, Paris:eu, Tokyo:as, Rome:eu, Beijing|Peking:as,
Moscow:eu, Berlin:eu, Madrid:eu, Ottawa:na, Mexico City:na, Cairo:af, Athens:eu, Dublin:eu,
Seoul:as, New Delhi|Delhi:as, Canberra:oc, Lisbon:eu, Amsterdam:eu, Brussels:eu, Vienna:eu,
Stockholm:eu, Oslo:eu, Copenhagen:eu, Helsinki:eu, Warsaw:eu, Prague:eu, Budapest:eu,
Bangkok:as, Havana:na, Buenos Aires:sa, Lima:sa, Santiago:sa, Bogota:sa, Caracas:sa,
Brasilia:sa, Quito:sa, Kyiv|Kiev:eu, Jerusalem:as, Baghdad:as, Tehran:as, Kabul:as,
Nairobi:af, Wellington:oc, Manila:as, Hanoi:as, Jakarta:as, Kuala Lumpur:as, Singapore:as,
Taipei:as, Riyadh:as, Doha:as, Abu Dhabi:as, Islamabad:as, Kathmandu:as, Bern:eu,
Edinburgh:eu, Cardiff:eu, Belfast:eu, Reykjavik:eu, Bucharest:eu, Sofia:eu, Belgrade:eu,
Zagreb:eu, Kingston:na, Panama City:na, San Jose:na, Montevideo:sa, Asuncion:sa, La Paz:sa,
Sucre:sa, Pretoria:af, Cape Town:af, Bloemfontein:af, Abuja:af, Accra:af, Addis Ababa:af, Rabat:af, Tunis:af,
Algiers:af, Tripoli:af, Khartoum:af, Dakar:af, Kinshasa:af, Kampala:af, Kigali:af,
Dodoma:af, Harare:af, Lusaka:af, Luanda:af, Maputo:af, Windhoek:af,
Antananarivo:af, Damascus:as, Beirut:as, Amman:as, Ankara:as, Baku:as, Tbilisi:as,
Yerevan:as, Astana|Nur-Sultan:as, Tashkent:as, Ulaanbaatar|Ulan Bator:as, Dhaka:as,
Colombo:as, Phnom Penh:as, Vientiane:as, Naypyidaw:as, Pyongyang:as, Muscat:as, Sanaa:as,
Manama:as, Kuwait City:as, Thimphu:as, Male:as, Vilnius:eu, Riga:eu, Tallinn:eu, Minsk:eu,
Bratislava:eu, Ljubljana:eu, Sarajevo:eu, Tirana:eu, Skopje:eu, Podgorica:eu,
Chisinau:eu, Valletta:eu, Nicosia:eu, Luxembourg:eu, Monaco:eu, Vaduz:eu, Andorra la Vella:eu,
Guatemala City:na, Tegucigalpa:na, San Salvador:na, Managua:na, Belmopan:na, Nassau:na,
Port-au-Prince:na, Santo Domingo:na, Port of Spain:na, Bridgetown:na, Georgetown:sa,
Paramaribo:sa, Suva:oc, Port Moresby:oc, Apia:oc, Nuku'alofa:oc, Bamako:af, Niamey:af,
N'Djamena:af, Yaounde:af, Monrovia:af, Freetown:af, Conakry:af, Ouagadougou:af,
Nouakchott:af, Libreville:af, Asmara:af, Djibouti:af, Lome:af, Porto-Novo:af, Banjul:af,
Bissau:af, Malabo:af, Bangui:af, Juba:af, Gitega:af, Maseru:af, Mbabane:af, Gaborone:af,
Lilongwe:af, Port Louis:af, Victoria:af, Moroni:af, Praia:af, Bishkek:as, Dushanbe:as,
Ashgabat:as, Bandar Seri Begawan:as, Dili:as
""")
ask("capital", "", "Name a country's capital city")
ask("capital", "eu", "Name a capital city in Europe")
ask("capital", "af|as", "Name a capital city in Africa or Asia")
ask("capital", "na|sa", "Name a capital city in the Americas")

add_list("water", "a river, lake, sea or ocean", """
Pacific Ocean|Pacific:ocean, Atlantic Ocean|Atlantic:ocean, Mississippi River|Mississippi:river,
Nile|Nile River:river, Amazon|Amazon River:river, Indian Ocean:ocean, Arctic Ocean:ocean,
Lake Michigan:lake, Great Salt Lake:lake, Lake Superior:lake, Gulf of Mexico:sea,
Mediterranean Sea|Mediterranean:sea, Caribbean Sea|Caribbean:sea, Lake Erie:lake,
Lake Huron:lake, Lake Ontario:lake, Missouri River:river, Colorado River:river,
Hudson River|Hudson:river, Southern Ocean|Antarctic Ocean:ocean, Dead Sea:sea lake,
Red Sea:sea, Rio Grande:river, Ohio River:river, Thames|River Thames:river,
Lake Tahoe:lake, Black Sea:sea, Yangtze|Yangtze River:river, Lake Victoria:lake,
North Sea:sea, Danube:river, Seine:river, Ganges:river, Mekong:river, Rhine:river,
Columbia River:river, Potomac:river, Tennessee River:river, Delaware River:river,
Snake River:river, Arkansas River:river, Yukon River:river, Loch Ness:lake, Caspian Sea:sea lake,
Baltic Sea:sea, Arabian Sea:sea, Bering Sea:sea, Lake Titicaca:lake, Lake Baikal:lake,
Tigris:river, Euphrates:river, Jordan River:river, Volga:river, Congo River:river,
Niger River:river, Zambezi:river, Yellow River|Huang He:river, Indus:river,
St. Lawrence River|Saint Lawrence River:river, Lake Champlain:lake, Lake Okeechobee:lake,
Sea of Japan|East Sea:sea, South China Sea:sea, Coral Sea:sea, Tasman Sea:sea,
Sargasso Sea:sea, Aegean Sea:sea, Adriatic Sea:sea, Irish Sea:sea, Barents Sea:sea,
Lake Geneva:lake, Lake Como:lake, Lake Tanganyika:lake, Lake Malawi:lake, Great Bear Lake:lake,
Lake Winnipeg:lake, Crater Lake:lake, Lake Powell:lake, Lake Mead:lake, Tiber:river,
Elbe:river, Loire:river, Po:river, Shannon:river, Murray River:river, Orinoco:river,
Parana:river, Mackenzie River:river, Brahmaputra:river, Irrawaddy:river, Ob:river,
Lena:river, Yenisei:river, Amur:river, Limpopo:river, Orange River:river
""")
ask("water", "", "Name a river, lake, sea or ocean")
ask("water", "river", "Name a river")
ask("water", "lake|sea", "Name a lake or a sea")
