"""Timeline content for the Earth-history video.

All times are in years before the present (``ya``), with the present taken as
``PRESENT`` CE. Dates are rounded consensus values: deep-time ages follow the
ICS chart, archaeological dates the commonly cited estimates (several are still
debated and are flagged with "?" in the caption).
"""

PRESENT = 2026

KA = 1e3
MA = 1e6
GA = 1e9


def bce(year):
    return PRESENT + year


def ce(year):
    return PRESENT - year


# Video pacing: (from_ya, to_ya, seconds, scale). The video spends its time
# unevenly on purpose; the timeline bar shows how fast each stretch runs.
SEGMENTS = [
    (4.54 * GA, 1.8 * GA, 26, "lin"),
    (1.8 * GA, 539 * MA, 28, "lin"),
    (539 * MA, 3 * MA, 48, "lin"),
    (3 * MA, 12 * KA, 34, "log"),
    (12 * KA, bce(500), 26, "lin"),
    (bce(500), ce(1500), 30, "lin"),
    (ce(1500), 0, 32, "lin"),
]
TIMELINE_TICKS = ["4.54 Ga", "1.8 Ga", "539 Ma", "3 Ma", "10,000 BCE", "500 BCE", "1500 CE", "today"]

INTRO_SECONDS = 5
OUTRO_SECONDS = 7

# Region tags: (name, colour used for pins and captions).
REGIONS = {
    "W": ("Earth", "#e8e8e8"),
    "AF": ("Africa", "#f5a623"),
    "EU": ("Europe", "#5aa9ff"),
    "AS": ("Asia", "#ff6b6b"),
    "AM": ("Americas", "#58d68d"),
    "OC": ("Oceania", "#c39bff"),
}

# Geological time units: (start_ya, name), oldest first.
GEO_UNITS = [
    (4540 * MA, "Hadean eon"),
    (4000 * MA, "Archean eon"),
    (2500 * MA, "Proterozoic eon"),
    (538.8 * MA, "Cambrian period · Paleozoic era"),
    (485.4 * MA, "Ordovician period · Paleozoic era"),
    (443.8 * MA, "Silurian period · Paleozoic era"),
    (419.2 * MA, "Devonian period · Paleozoic era"),
    (358.9 * MA, "Carboniferous period · Paleozoic era"),
    (298.9 * MA, "Permian period · Paleozoic era"),
    (251.9 * MA, "Triassic period · Mesozoic era"),
    (201.4 * MA, "Jurassic period · Mesozoic era"),
    (145.0 * MA, "Cretaceous period · Mesozoic era"),
    (66.0 * MA, "Paleogene period · Cenozoic era"),
    (23.03 * MA, "Neogene period · Cenozoic era"),
    (2.58 * MA, "Pleistocene (Ice Age) · Quaternary"),
    (11.7 * KA, "Holocene · Quaternary"),
]

# Ice-covered ("Snowball Earth") intervals: (start_ya, end_ya).
SNOWBALLS = [(2400 * MA, 2220 * MA), (717 * MA, 635 * MA)]

# Events: (ya, region, caption, lat, lon). lat/lon are present-day
# coordinates; deep-time pins move with their tectonic plate. None = no pin.
EVENTS = [
    (4540 * MA, "W", "Earth forms from dust and rock around the young Sun", None, None),
    (4510 * MA, "W", "Giant impact with 'Theia' blasts out the Moon", None, None),
    (4400 * MA, "OC", "Oldest mineral grains: zircons of Jack Hills, Australia", None, None),
    (4000 * MA, "AM", "Oldest surviving rocks: Acasta Gneiss, Canada", None, None),
    (3700 * MA, "EU", "Earliest signs of life? Isua, Greenland", None, None),
    (3480 * MA, "OC", "Microbial reefs (stromatolites), Pilbara, Australia", None, None),
    (2700 * MA, "W", "First large landmasses (Kenorland?)", None, None),
    (2450 * MA, "W", "Great Oxidation Event: oxygen builds up in the air", None, None),
    (2400 * MA, "W", "Huronian glaciation: first 'Snowball Earth'", None, None),
    (2100 * MA, "AF", "Francevillian fossils, Gabon: early large life?", None, None),
    (2023 * MA, "AF", "Vredefort impact, South Africa: largest known crater", None, None),
    (1850 * MA, "AM", "Sudbury impact, Canada", None, None),
    (1800 * MA, "W", "Complex cells with a nucleus (eukaryotes) spread", None, None),
    (1600 * MA, "W", "Supercontinent Nuna (Columbia) at its largest", None, None),
    (1600 * MA, "AS", "Early red algae, Chitrakoot, India", 25.2, 80.9),
    (1050 * MA, "AM", "Bangiomorpha, Canada: oldest known sexual reproduction", 73.0, -90.0),
    (1000 * MA, "W", "Supercontinent Rodinia assembled", None, None),
    (717 * MA, "W", "Cryogenian 'Snowball Earth': ice reaches the equator", None, None),
    (635 * MA, "W", "The ice melts; oxygen rises again", None, None),
    (575 * MA, "AM", "Ediacaran animals, Mistaken Point, Newfoundland", 46.6, -53.2),
    (539 * MA, "W", "Cambrian explosion: most animal groups appear", None, None),
    (508 * MA, "AM", "Burgess Shale sea creatures, Canada", 51.4, -116.5),
    (470 * MA, "W", "First land plants (moss-like)", None, None),
    (445 * MA, "W", "End-Ordovician mass extinction", None, None),
    (375 * MA, "AM", "Tiktaalik, a fish with limbs, Arctic Canada", 78.5, -84.0),
    (335 * MA, "W", "Supercontinent Pangaea assembles", None, None),
    (312 * MA, "AM", "First reptiles, Joggins, Nova Scotia", 45.7, -64.4),
    (300 * MA, "EU", "Coal forests across Europe and North America", 51.5, 7.0),
    (252 * MA, "AS", "Great Dying: ~90% of species lost (Siberian Traps)", 65.0, 100.0),
    (231 * MA, "AM", "First dinosaurs, Ischigualasto, Argentina", -30.0, -67.8),
    (225 * MA, "W", "First mammals", None, None),
    (201 * MA, "W", "Pangaea breaks up; the Atlantic begins to open", None, None),
    (150 * MA, "EU", "Archaeopteryx, first birds, Solnhofen, Germany", 48.9, 11.0),
    (130 * MA, "W", "First flowering plants", None, None),
    (66 * MA, "AM", "Asteroid hits Chicxulub, Mexico: dinosaurs die out", 21.3, -89.5),
    (50 * MA, "AS", "India collides with Asia: Himalayas rise", 28.0, 85.0),
    (34 * MA, "W", "Antarctica freezes over", -80.0, 30.0),
    (7 * MA, "AF", "Human and chimpanzee lineages split, Africa", None, None),
    (2.8 * MA, "AM", "Isthmus of Panama joins the Americas", 9.0, -79.5),
    (2.8 * MA, "AF", "Genus Homo appears, Ledi-Geraru, Ethiopia", 11.2, 40.7),
    (2.6 * MA, "W", "Ice-age cycles begin", None, None),
    (1.8 * MA, "AS", "Homo erectus leaves Africa (Dmanisi, Georgia)", 41.3, 44.3),
    (1.2 * MA, "EU", "First humans in Europe (Atapuerca, Spain)", 42.35, -3.5),
    (1.0 * MA, "AF", "Controlled fire, Wonderwerk Cave, South Africa", -27.8, 23.5),
    (400 * KA, "EU", "Neanderthals in Europe", 51.2, 6.9),
    (300 * KA, "AF", "Homo sapiens: Jebel Irhoud, Morocco", 31.85, -8.9),
    (160 * KA, "AS", "Denisovans live in Asia (Tibet, Siberia)", 35.4, 102.6),
    (65 * KA, "OC", "Humans reach Australia (Madjedbebe)", -12.5, 133.0),
    (60 * KA, "AF", "Out of Africa: modern humans spread worldwide", 12.6, 43.3),
    (45 * KA, "EU", "Modern humans reach Europe (Bacho Kiro, Bulgaria)", 42.9, 25.4),
    (45 * KA, "AS", "Oldest figurative cave art, Sulawesi", -5.0, 119.7),
    (40 * KA, "EU", "Neanderthals disappear", 37.0, -5.0),
    (36 * KA, "EU", "Chauvet cave paintings, France", 44.4, 4.4),
    (26 * KA, "AM", "Ice Age peak: low seas open the Beringia land bridge", 65.0, -168.0),
    (23 * KA, "AM", "First Americans? Footprints at White Sands, USA", 32.8, -106.3),
    (20 * KA, "AS", "Earliest pottery, Xianrendong, China", 28.7, 117.0),
    (14.5 * KA, "AM", "Monte Verde settlement, Chile", -41.5, -73.2),
    (13 * KA, "AM", "Clovis hunters across North America", 34.3, -103.3),
    (11.7 * KA, "W", "Ice Age ends: the Holocene begins", None, None),
    (bce(9500), "AS", "Göbekli Tepe stone temple, Turkey", 37.2, 38.9),
    (bce(8500), "AS", "Farming begins in the Fertile Crescent", 34.0, 40.0),
    (bce(7000), "AM", "Maize domesticated, Balsas valley, Mexico", 18.3, -99.5),
    (bce(7000), "AS", "Rice farming on the Yangtze, China", 30.0, 120.0),
    (bce(7000), "OC", "Early farming in New Guinea (Kuk swamp)", -5.8, 144.3),
    (bce(6500), "EU", "Farming spreads into Europe", 40.6, 22.9),
    (bce(5000), "AF", "Green Sahara: cattle herders and rock art", 25.0, 9.0),
    (bce(3200), "AS", "Writing invented in Sumer (Uruk)", 31.3, 45.6),
    (bce(3100), "AF", "Egypt unified under the first pharaohs", 26.0, 32.7),
    (bce(3000), "EU", "Stonehenge begun, England", 51.2, -1.8),
    (bce(2600), "AM", "Caral, first city of the Americas, Peru", -10.9, -77.5),
    (bce(2600), "AS", "Indus Valley cities (Mohenjo-daro)", 27.3, 68.1),
    (bce(2560), "AF", "Great Pyramid of Giza", 30.0, 31.1),
    (bce(1600), "AS", "Shang dynasty, China: bronze and oracle bones", 36.1, 114.3),
    (bce(1350), "OC", "Lapita seafarers sail into the Pacific", -4.0, 152.0),
    (bce(1200), "AM", "Olmec civilization, Mexico", 18.1, -94.6),
    (bce(1200), "EU", "Bronze Age collapse in the Mediterranean", 37.5, 22.0),
    (bce(900), "AF", "Nok culture iron-working, Nigeria", 9.5, 8.0),
    (bce(753), "EU", "Rome founded (legend)", 41.9, 12.5),
    (bce(550), "AS", "Persian Empire of Cyrus the Great", 30.0, 53.0),
    (bce(508), "EU", "Democracy in Athens", 38.0, 23.7),
    (bce(500), "AS", "Buddha in India, Confucius in China", 24.7, 85.0),
    (bce(221), "AS", "Qin unifies China; Great Wall", 34.3, 108.9),
    (bce(27), "EU", "Roman Empire under Augustus", 41.9, 12.5),
    (ce(100), "AF", "Kingdom of Aksum, Ethiopia", 14.1, 38.7),
    (ce(250), "AM", "Classic Maya cities (Tikal)", 17.2, -89.6),
    (ce(320), "AS", "Gupta Empire: India's golden age", 25.6, 85.1),
    (ce(476), "EU", "Fall of the Western Roman Empire", 41.9, 12.5),
    (ce(618), "AS", "Tang dynasty, China", 34.3, 108.9),
    (ce(622), "AS", "Rise of Islam (Mecca, Medina)", 21.4, 39.8),
    (ce(700), "AF", "Ghana Empire, West Africa", 15.5, -8.0),
    (ce(800), "EU", "Charlemagne crowned emperor", 50.8, 6.1),
    (ce(1000), "AM", "Vikings reach Newfoundland", 51.6, -55.5),
    (ce(1000), "OC", "Polynesians settle Hawaii", 19.8, -155.5),
    (ce(1050), "AM", "Cahokia, city on the Mississippi", 38.7, -90.1),
    (ce(1150), "AS", "Angkor Wat, Cambodia", 13.4, 103.9),
    (ce(1206), "AS", "Genghis Khan founds the Mongol Empire", 47.9, 106.9),
    (ce(1235), "AF", "Mali Empire (Sundiata); Great Zimbabwe", 12.6, -8.0),
    (ce(1280), "OC", "Māori settle New Zealand", -41.0, 174.0),
    (ce(1325), "AM", "Aztecs found Tenochtitlan", 19.4, -99.1),
    (ce(1347), "EU", "Black Death sweeps Europe", 45.4, 12.3),
    (ce(1405), "AS", "Zheng He's treasure fleets", 32.0, 118.8),
    (ce(1438), "AM", "Inca Empire expands from Cusco", -13.5, -72.0),
    (ce(1450), "EU", "Gutenberg's printing press", 50.0, 8.3),
    (ce(1453), "AS", "Ottomans take Constantinople", 41.0, 29.0),
    (ce(1492), "AM", "Columbus reaches the Caribbean", 24.0, -74.5),
    (ce(1498), "AS", "Vasco da Gama sails to India", 11.3, 75.8),
    (ce(1519), "AM", "Cortés lands in Mexico; Magellan sets sail", 19.2, -96.1),
    (ce(1526), "AS", "Mughal Empire, India", 28.6, 77.2),
    (ce(1532), "AM", "Spanish conquest of the Inca", -7.2, -78.5),
    (ce(1538), "AM", "Bogotá founded", 4.6, -74.1),
    (ce(1543), "EU", "Copernicus: the Earth orbits the Sun", 54.4, 18.6),
    (ce(1603), "AS", "Tokugawa (Edo) Japan", 35.7, 139.7),
    (ce(1607), "AM", "Jamestown: English colonies in North America", 37.2, -76.8),
    (ce(1644), "AS", "Qing dynasty, China", 39.9, 116.4),
    (ce(1700), "AF", "Atlantic slave trade at its peak", 6.4, 2.1),
    (ce(1760), "EU", "Industrial Revolution, Britain", 53.5, -2.2),
    (ce(1776), "AM", "United States declares independence", 40.0, -75.2),
    (ce(1788), "OC", "British colony founded in Australia", -33.9, 151.2),
    (ce(1789), "EU", "French Revolution", 48.9, 2.35),
    (ce(1804), "AM", "Haiti: first free Black republic", 18.5, -72.3),
    (ce(1819), "AM", "Bolívar wins at Boyacá: Gran Colombia", 5.5, -73.4),
    (ce(1839), "AS", "Opium Wars, China", 23.1, 113.3),
    (ce(1859), "EU", "Darwin's On the Origin of Species", 51.5, -0.1),
    (ce(1868), "AS", "Meiji Restoration, Japan", 35.7, 139.7),
    (ce(1884), "AF", "Scramble for Africa (Berlin Conference)", 2.0, 20.0),
    (ce(1914), "EU", "World War I", 50.0, 3.0),
    (ce(1917), "EU", "Russian Revolution", 59.9, 30.3),
    (ce(1939), "EU", "World War II", 52.2, 21.0),
    (ce(1945), "AS", "Atomic bombs on Japan; United Nations founded", 34.4, 132.5),
    (ce(1947), "AS", "India and Pakistan independent", 28.6, 77.2),
    (ce(1949), "AS", "People's Republic of China", 39.9, 116.4),
    (ce(1960), "AF", "'Year of Africa': 17 nations independent", 5.6, -0.2),
    (ce(1969), "AM", "Humans walk on the Moon", 28.5, -80.6),
    (ce(1989), "EU", "Berlin Wall falls; Cold War ends", 52.5, 13.4),
    (ce(1991), "EU", "World Wide Web goes public (CERN)", 46.2, 6.1),
    (ce(1994), "AF", "Apartheid ends, South Africa", -25.7, 28.2),
    (ce(2020), "AS", "COVID-19 pandemic", 30.6, 114.3),
    (ce(2026), "W", "Today: about 8.2 billion people", None, None),
]

# "Meanwhile" panel: what was going on at the same moment, per track. Each
# span is (from_ya, to_ya, text). Deep-time tracks are shown until
# HUMAN_ERA_YA, regional tracks after it.
HUMAN_ERA_YA = 3 * MA

DEEP_TRACKS = {
    "Continents": [
        (4540 * MA, 4400 * MA, "Molten surface: a magma ocean"),
        (4400 * MA, 4000 * MA, "First crust; oceans condense"),
        (4000 * MA, 2800 * MA, "Small protocontinents (cratons) grow"),
        (2800 * MA, 2400 * MA, "First large landmasses (Kenorland?)"),
        (2400 * MA, 2000 * MA, "Cratons drift and collide"),
        (2000 * MA, 1800 * MA, "Cratons converge: Nuna assembles"),
        (1800 * MA, 1350 * MA, "Supercontinent Nuna (Columbia)"),
        (1350 * MA, 1100 * MA, "Nuna breaks apart"),
        (1100 * MA, 750 * MA, "Supercontinent Rodinia"),
        (750 * MA, 600 * MA, "Rodinia breaks apart"),
        (600 * MA, 520 * MA, "Gondwana assembles in the south"),
        (520 * MA, 335 * MA, "Gondwana, Laurentia, Baltica, Siberia"),
        (335 * MA, 175 * MA, "Supercontinent Pangaea"),
        (175 * MA, 100 * MA, "Pangaea splits; the Atlantic opens"),
        (100 * MA, 50 * MA, "Continents drift apart; India races north"),
        (50 * MA, 0, "India hits Asia; a near-modern map"),
    ],
    "Life": [
        (4540 * MA, 3700 * MA, "No life (yet)"),
        (3700 * MA, 2450 * MA, "Microbes only (bacteria & archaea)"),
        (2450 * MA, 1800 * MA, "Microbes; photosynthesis makes oxygen"),
        (1800 * MA, 1000 * MA, "First complex cells (eukaryotes)"),
        (1000 * MA, 635 * MA, "First multicellular algae"),
        (635 * MA, 539 * MA, "Ediacaran soft-bodied animals"),
        (539 * MA, 470 * MA, "Cambrian explosion: animals in the sea"),
        (470 * MA, 375 * MA, "Plants and bugs move onto land"),
        (375 * MA, 300 * MA, "Four-legged animals; coal forests"),
        (300 * MA, 252 * MA, "Reptiles and mammal ancestors"),
        (252 * MA, 201 * MA, "Recovery; first dinosaurs and mammals"),
        (201 * MA, 66 * MA, "Age of dinosaurs"),
        (66 * MA, 0, "Age of mammals; apes appear in Africa"),
    ],
    "Climate & air": [
        (4540 * MA, 4000 * MA, "Scorching; heavy asteroid bombardment"),
        (4000 * MA, 2450 * MA, "No free oxygen; methane haze"),
        (2450 * MA, 2220 * MA, "Huronian 'Snowball Earth'"),
        (2220 * MA, 720 * MA, "Little oxygen; stable 'boring billion'"),
        (720 * MA, 635 * MA, "Cryogenian 'Snowball Earth'"),
        (635 * MA, 445 * MA, "Oxygen rises toward modern levels"),
        (445 * MA, 252 * MA, "Ice ages and hothouses alternate"),
        (252 * MA, 34 * MA, "Greenhouse world: no polar ice caps"),
        (34 * MA, 0, "Antarctic ice; climate cools"),
    ],
}

REGION_TRACKS = {
    "Africa": [
        (3 * MA, 300 * KA, "Early humans: Homo habilis, H. erectus"),
        (300 * KA, 70 * KA, "Homo sapiens evolves"),
        (70 * KA, 12 * KA, "Hunter-gatherers; some leave Africa"),
        (12 * KA, bce(3100), "Green Sahara; herders and early farmers"),
        (bce(3100), bce(30), "Ancient Egypt; Kush; Nok culture"),
        (bce(30), ce(600), "Kingdom of Aksum; Roman North Africa"),
        (ce(600), ce(1450), "Ghana, Mali; Swahili coast; Great Zimbabwe"),
        (ce(1450), ce(1880), "Songhai, Kongo, Ethiopia; slave trade"),
        (ce(1880), ce(1957), "European colonial rule"),
        (ce(1957), 0, "Independent African nations"),
    ],
    "Europe": [
        (3 * MA, 1.2 * MA, "No humans yet"),
        (1.2 * MA, 400 * KA, "Early humans (Homo antecessor)"),
        (400 * KA, 45 * KA, "Neanderthals"),
        (45 * KA, 12 * KA, "Homo sapiens arrive; cave art; Ice Age"),
        (12 * KA, bce(6500), "Hunter-gatherers after the ice"),
        (bce(6500), bce(2800), "Farming spreads; megaliths"),
        (bce(2800), bce(800), "Bronze Age: Minoans, Mycenaeans"),
        (bce(800), ce(476), "Classical Greece and Rome"),
        (ce(476), ce(1450), "Middle Ages; Vikings; Crusades"),
        (ce(1450), ce(1760), "Renaissance; overseas empires"),
        (ce(1760), ce(1914), "Industrial Revolution; nation-states"),
        (ce(1914), ce(1945), "Two World Wars"),
        (ce(1945), ce(1991), "Cold War: East/West split"),
        (ce(1991), 0, "European Union"),
    ],
    "Asia": [
        (3 * MA, 1.8 * MA, "No humans yet"),
        (1.8 * MA, 60 * KA, "Homo erectus; later Denisovans"),
        (60 * KA, 12 * KA, "Homo sapiens arrive; first pottery"),
        (12 * KA, bce(3200), "First farms: wheat, rice, millet"),
        (bce(3200), bce(1600), "Sumer, Babylon, Indus Valley cities"),
        (bce(1600), bce(221), "Shang & Zhou China; Persia; Buddha"),
        (bce(221), ce(618), "Han China; Silk Road; Gupta India"),
        (ce(618), ce(1206), "Tang & Song China; Islamic Golden Age"),
        (ce(1206), ce(1368), "Mongol Empire"),
        (ce(1368), ce(1839), "Ming/Qing China; Ottomans; Mughals; Edo Japan"),
        (ce(1839), ce(1945), "Colonial pressure; Japan modernizes"),
        (ce(1945), 0, "Independence; rise of China and India"),
    ],
    "Americas": [
        (3 * MA, 23 * KA, "No humans yet"),
        (23 * KA, 13 * KA, "First Americans arrive (date debated)"),
        (13 * KA, bce(7000), "Clovis hunters; mammoths die out"),
        (bce(7000), bce(3000), "Maize, potato and squash farming"),
        (bce(3000), bce(1200), "Caral (Peru): first American cities"),
        (bce(1200), ce(250), "Olmec, Chavín, Muisca ancestors"),
        (ce(250), ce(900), "Classic Maya; Teotihuacan"),
        (ce(900), ce(1425), "Toltecs, Cahokia, Chimú, Muisca"),
        (ce(1425), ce(1520), "Aztec and Inca empires"),
        (ce(1520), ce(1776), "European conquest and colonies"),
        (ce(1776), ce(1826), "Independence: USA, Haiti, Latin America"),
        (ce(1826), 0, "Modern nations of the Americas"),
    ],
    "Oceania": [
        (3 * MA, 65 * KA, "No humans yet"),
        (65 * KA, bce(1350), "Aboriginal Australians and Papuans"),
        (bce(1350), ce(1280), "Lapita and Polynesian voyagers"),
        (ce(1280), ce(1788), "Māori in New Zealand; Pacific chiefdoms"),
        (ce(1788), ce(1901), "British colonization of Australia & NZ"),
        (ce(1901), 0, "Australia and New Zealand as nations"),
    ],
}

REGION_TRACK_TAGS = {"Africa": "AF", "Europe": "EU", "Asia": "AS", "Americas": "AM", "Oceania": "OC"}
