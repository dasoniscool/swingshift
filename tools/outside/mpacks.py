# Everything Wowmart sells. id | aisle | shape | width height depth in cm | big name | small line | colours | ink | picture | pattern.  Shapes: b box, c can, t bottle, j jug, g bag, u tub. Every brand is made up.
RAW = '''
starhoops|cereal|b|21 31 7|STAR HOOPS|toasted oat hoops|ffcf2e f28a12|c8201c|⭐|rays
cocomoons|cereal|b|21 31 7|COCO MOONS|chocolate crescents|5a2a14 a8562a|ffe08a|🌙|dots
berrybop|cereal|b|21 31 7|BERRY BOP|with real-ish berries|e8387c 8a1a5c|ffffff|🍓|rays
dinocrunch|cereal|b|21 31 7|DINO CRUNCH|roarsome corn puffs|3fb84a 14702c|fff04a|🦖|rays
honeybzz|cereal|b|21 31 7|HONEY BZZ|golden flakes|ffb81c e07a08|5a2a08|🐝|dots
branbran|cereal|b|19 29 7|BRAN BRAN|serious breakfast|e8dcc0 b89a68|5a3418|🌾|band
rocketos|cereal|b|21 31 7|ROCKET O'S|3 2 1 crunch|2a4ad8 0c1a6a|ffd83a|🚀|rays
unicrisps|cereal|b|21 31 7|UNICRISPS|marshmallow magic|c89aff 7a3ae0|ffffff|🦄|dots
oatmeal|cereal|c|13 18 13|OLD OATS|rolled and rested|f4e6c8 d8b888|a82a1c|🥣|band
pancake|cereal|b|15 21 6|FLIP IT|pancake mix|f8d878 e8a838|8a2a14|🥞|swoosh
syrup|cereal|t|9 24 6|MAPLEY|syrup|7a3a14 b8682a|ffe8b0|🍁|band
toastem|cereal|b|22 14 9|TOASTEMS|strawberry pastries|ff8ab0 e83a78|ffffff|🍓|swoosh
beans|cans|c|8 11 8|BOSS BEANS|in tomato sauce|2f9ab8 14607a|ffffff|🫘|swoosh
tomsoup|cans|c|7 10 7|GRANDAD'S|tomato soup|e23a28 a81410|fff4dc|🍅|half
corn|cans|c|8 11 8|SUPER SWEET|corn|3f9a3c 1c6a24|ffe84a|🌽|swoosh
peas|cans|c|8 11 8|TINY PEAS|garden fresh|8ed04a 3f8a24|ffffff|🫛|half
tuna|cans|u|9 5 9|TUNA TUNA|chunks|2a6ad8 143c98|ffffff|🐟|band
chickpea|cans|c|8 11 8|CHICKY|chickpeas|f0b83a d08414|6a2410|🥙|half
chili|cans|c|8 11 8|HOT STUFF|chili with beans|c41c14 6a0a08|ffd23a|🌶️|rays
peaches|cans|c|8 11 8|SUNNY SIDE|peaches|ffb05a f07a2a|ffffff|🍑|half
ravioli|cans|c|8 11 8|CHEF GUIDO|ravioli|d8281c 9a1410|fff0c0|🍝|half
broth|cans|b|10 20 6|CLUCK|chicken broth|f8e8b0 e8c050|a82414|🐔|band
spaghetti|pasta|b|9 28 4|LUNGHI|spaghetti no. 5|1c4aa8 0a2464|ffffff|🍝|band
penne|pasta|g|16 24 7|PENNE|for your thoughts|2a7ad0 1450a0|ffffff|🍝|swoosh
macbox|pasta|b|10 18 4|MAC YES|macaroni & cheese|2a50c8 1a2f90|ffd83a|🧀|rays
sauce|pasta|t|9 17 9|NONNA NO|tomato basil sauce|c82a1c 8a1410|fff4d8|🍅|band
rice|pasta|g|20 30 9|JAZZ RICE|long grain|f8f4e8 d8c8a0|1c7a4a|🍚|band
ramen|pasta|b|12 9 9|SLURPY NOOD|ramen cup|ff7a1c d83a0c|ffffff|🍜|rays
taco|pasta|b|22 15 7|TACO DAZE|12 crunchy shells|ffd23a f08a1c|b81c14|🌮|swoosh
salsa|pasta|t|9 14 9|SALSA DANCE|medium-ish|d83a1c 8a1c0c|ffffff|🌶️|half
potatochip|snacks|g|24 32 9|KRINKLE|sea salt chips|ffd62e f0a010|c81c1c|🥔|rays
bbqchip|snacks|g|24 32 9|KRINKLE|smoky bbq|b83214 6a1808|ffe060|🍖|rays
sourchip|snacks|g|24 32 9|KRINKLE|sour cream|3fae5a 1a7a3c|ffffff|🧅|rays
tortilla|snacks|g|25 34 9|TRIANGOS|corn chips|f0501c b82a0c|ffe84a|🔺|swoosh
popcorn|snacks|b|17 21 7|POP POP|movie butter|e8241c a81010|ffffff|🍿|stripes
pretzel|snacks|g|20 28 8|TWISTY|pretzels|2f6ac8 1a3c88|ffffff|🥨|swoosh
crackers|snacks|b|16 23 7|GOLDEN HOUR|butter crackers|e8302a b01818|ffe8a0|🧈|band
cookies|snacks|b|24 16 7|CHIP HAPPENS|chocolate chip|2a5ae0 142f98|ffffff|🍪|swoosh
sandwich|snacks|b|26 11 7|MOO-O'S|cream cookies|1c50c8 0c2a80|ffffff|🍪|half
peanuts|snacks|c|10 14 10|NUTS TO YOU|salted peanuts|1c2a6a 0c1440|ffd23a|🥜|half
gummies|snacks|g|15 20 5|GUMMY GANG|fruit bears|ff4a8a a81ce0|ffffff|🐻|dots
granola|snacks|b|19 14 6|TRAIL PAL|granola bars|6aa83a 3a7020|ffffff|🏔️|swoosh
jerky|snacks|g|15 21 4|CHEW TOY|beef jerky|2a1c18 6a2418|ffb83a|🐂|band
peanutbutter|spread|c|9 14 9|SMOOTHIE P.|peanut butter|d8242a 9a1018|ffffff|🥜|half
jam|spread|t|8 12 8|JAM SESSION|strawberry|d81c3c 8a0c24|ffffff|🍓|half
honey|spread|t|8 17 6|BEAR HUG|honey|f8b41c e08a08|6a3008|🍯|half
ketchup|spread|t|7 22 5|KETCH UP!|tomato ketchup|e0201c a80c0c|ffffff|🍅|half
mustard|spread|t|7 20 5|YELLA|mustard|ffd81c f0b408|b8241c|🌭|half
mayo|spread|t|10 17 10|HOLD THE|mayo|f4f8ff c8d8f0|1c4aa8|🥪|band
bbq|spread|t|8 22 6|SMOKE SHOW|bbq sauce|6a1c10 38100a|ffc23a|🔥|half
hotsauce|spread|t|5 17 5|OUCH|hot sauce|f02a14 a8100a|ffe83a|🥵|half
oil|spread|t|9 28 9|SLICK|vegetable oil|ffd860 e8a820|2a7a3a|🌻|half
sugar|baking|g|12 18 8|SWEET NOTHING|sugar|ffffff c8dcf8|2a5ac8|🍬|band
flour|baking|g|14 22 9|POWER FLOUR|all purpose|f8f0e0 e0cca8|c8281c|🌾|half
cakemix|baking|b|14 19 4|CAKE THAT|yellow cake|ffd84a f0a02a|8a3414|🎂|swoosh
brownie|baking|b|14 19 4|BROWNIE PTS|fudge brownie|5a2a18 2f120a|ffd8a0|🍫|swoosh
chocchip|baking|g|13 19 5|MORSELS|chocolate chips|e8c01c c8880c|5a2410|🍫|dots
coffee|coffee|c|15 18 15|WAKE UP|ground coffee|c82018 7a0c0a|ffffff|☕|half
coffeebag|coffee|g|13 24 8|BEAN THERE|whole bean|3a2218 1a0e08|f0c878|☕|band
tea|coffee|b|14 9 8|TEA HEE|100 tea bags|2a8a5a 14583a|ffe8b0|🫖|swoosh
cocoa|coffee|b|13 16 7|HOT CHOC|with marshmallows|7a3a20 4a1c0c|ffffff|☕|dots
creamer|coffee|t|8 22 8|CREAMSICLE|vanilla creamer|58b8f0 2a7ad0|ffffff|🥛|swoosh
cola|soda|t|11 31 11|GULP COLA|2 litres|d8141c 8a080c|ffffff|🥤|swoosh
lime|soda|t|11 31 11|LIMELIGHT|2 litres|38c04a 14802c|ffffff|🍋|swoosh
orangeade|soda|t|11 31 11|OH ORANGE|2 litres|ff8a1c e8580a|ffffff|🍊|rays
grape|soda|t|11 31 11|GRAPE ESCAPE|2 litres|8a3ae0 4a14a0|ffffff|🍇|rays
colapack|soda|b|40 13 20|GULP COLA|12 cans|d8141c 8a080c|ffffff|🥤|swoosh
limepack|soda|b|40 13 20|LIMELIGHT|12 cans|38c04a 14802c|ffffff|🍋|swoosh
rootpack|soda|b|40 13 20|OLD ROOTS|12 root beers|7a3a18 48200c|ffe0a0|🍺|band
energy|soda|c|6 16 6|ZAP!|energy drink|141c28 303c50|7aff3a|⚡|rays
water|soda|b|40 22 26|DRIP|24 spring waters|a8e0ff 4aa8f0|0c4a9a|💧|swoosh
sports|soda|t|7 20 7|SWEATORADE|blue flavour|1c90f0 0c50b0|ffffff|🏃|rays
applejuice|soda|j|14 27 10|CORE VALUES|apple juice|e8b83a c08414|2a7a2a|🍎|half
oj|soda|j|14 27 10|PULP FACTION|orange juice|ff9a1c f0700a|ffffff|🍊|half
paper|paper|b|52 36 26|CLOUD 9|24 mega rolls|8ac8ff 3a80e8|ffffff|☁️|swoosh
paper2|paper|b|46 32 23|BUM DEAL|18 soft rolls|c8a8ff 7a50d8|ffffff|🧻|dots
towels|paper|b|46 30 24|SPILL TEAM|8 paper towels|48c878 1a8a48|ffffff|🧻|swoosh
tissues|paper|b|23 9 12|ACHOO|facial tissues|ffb0d0 f0609a|ffffff|🤧|dots
plates|paper|b|24 24 8|NO DISHES|100 paper plates|ffffff c8d8e8|d8281c|🍽️|stripes
trashbags|paper|b|22 13 8|HOLD IT|80 trash bags|2a2f38 14181f|ffd23a|🗑️|band
foil|paper|b|33 7 6|SHINY|foil 200 sq ft|c8ccd4 8a92a0|c81c28|✨|band
detergent|laundry|j|23 30 13|TIDY UP|laundry detergent|ff7a0c e84a08|ffffff|🧺|rays
detergent2|laundry|j|23 30 13|SUDS LAW|fresh linen|1c60e8 0c349a|ffffff|🫧|rays
softener|laundry|j|18 27 11|SNUGGLY|fabric softener|7ac8ff 9a8aff|ffffff|🧸|dots
bleach|laundry|j|17 28 12|WHITE OUT|bleach|f4f8ff c0d4f0|1c50b8|🤍|band
pods|laundry|u|16 15 16|PODS|do not eat|f05a1c c8300a|ffffff|🫧|dots
dryer|laundry|b|16 12 10|STATIC CLING|dryer sheets|b0e8c8 50b888|ffffff|🍃|swoosh
dishsoap|clean|t|9 24 5|GLEAMY|dish soap|2ad0b8 0c8a88|ffffff|🍽️|rays
allclean|clean|t|11 27 6|SPLAT|all purpose cleaner|ffe03a f0a80c|c8201c|🧽|rays
glassclean|clean|t|11 27 6|SEE THRU|glass cleaner|58b8ff 1c78e0|ffffff|🪟|swoosh
wipes|clean|c|11 21 11|WIPE OUT|lemon wipes|ffe860 f0c01c|2a7a3a|🍋|half
sponges|clean|b|15 12 7|SPONGE BUDS|6 sponges|ffe03a 38b85a|1c5a3a|🧽|swoosh
bugspray|clean|c|6 22 6|BUG OFF|kills ants|e02a1c 1c1c20|ffffff|🐜|half
shampoo|beauty|t|8 21 5|HAIR WE GO|shampoo|a83ae0 6a14a0|ffffff|💇|swoosh
conditioner|beauty|t|8 21 5|HAIR WE GO|conditioner|ff8ac8 e04a9a|ffffff|💇|swoosh
soap|beauty|b|13 9 6|LATHER UP|8 bars|f0f8ff b0d8f0|1c6ab0|🧼|dots
lotion|beauty|t|9 20 6|SOFTIE|hand lotion|ffe8d8 ffb8a0|b84a3a|🤲|band
toothpaste|beauty|b|20 5 4|GRIN|mint toothpaste|e81c28 1c60d0|ffffff|🦷|swoosh
mouthwash|beauty|t|10 22 7|SWISH|cool mint|28c8c0 0c8890|ffffff|🦷|half
razors|beauty|b|14 20 3|CLOSE CALL|5 razors|1c3a5a 0a1a30|58d0ff|🪒|rays
deodorant|beauty|t|7 14 4|NO SWEAT|fresh deodorant|1c7ae0 0c3a90|ffffff|💪|swoosh
sunscreen|beauty|t|8 18 5|LOBSTER NOT|spf 50|ff9a2a f0601c|ffffff|🌞|rays
vitamins|health|t|8 14 8|MULTI-V|gummy vitamins|f0502a c8241c|ffffff|💊|half
painkill|health|b|11 7 4|HEAD OFF|pain relief|d8202a 8a0c18|ffffff|🤕|swoosh
bandage|health|b|12 9 4|OW-WEE|bandages|ff8a6a e85a3a|ffffff|🩹|dots
coldmed|health|b|12 14 5|SNIFFLE|day & night|1c4ab0 e8742a|ffffff|🤧|half
diapers|baby|b|38 30 22|LITTLE STINKERS|size 3, 88 count|58c8e8 1c90c8|ffffff|👶|dots
wetwipes|baby|b|20 9 12|CLEAN CHEEKS|baby wipes|b0f0d0 58c898|ffffff|👶|swoosh
formula|baby|c|13 16 13|MOO JR.|baby formula|ffe080 f0b030|3a5ac8|🍼|half
dogfood|pet|g|38 60 14|GOOD BOY|chicken dinner|d8281c 8a100c|ffe03a|🐶|rays
dogfood2|pet|g|38 60 14|WOOF IT DOWN|big dog chow|1c6ad0 0c3a88|ffffff|🐕|rays
catfood|pet|g|24 36 10|PICKY EATER|salmon bits|8a3ad8 5a18a0|ffffff|🐱|swoosh
catcan|pet|u|9 4 9|MEOW|tuna pate|ff9ac0 e85a90|ffffff|🐱|half
litter|pet|j|24 28 18|DIG IT|cat litter|2a90a8 14586a|ffffff|🐾|band
treats|pet|g|16 22 5|BISCUIT BRIBES|dog treats|f0a01c c8700a|ffffff|🦴|dots
turtlefood|pet|c|9 13 9|SLOW FOOD|turtle pellets|2aa85a 0c6a38|ffe84a|🐢|half
fishflake|pet|c|7 10 7|BLUB|fish flakes|1c90e0 0c4aa0|ffe03a|🐠|half
blocks|toys|b|42 30 9|BRIX CITY|1204 pieces|ffd01c f0940c|d81c1c|🏰|rays
blocks2|toys|b|34 26 8|BRIX SPACE|moon base|1c2a78 0a0e38|58e0ff|🚀|rays
doll|toys|b|18 33 7|GLITTERINA|surf's up|ff5ab0 d81c88|ffffff|💃|dots
robot|toys|b|24 32 12|MEGABOLT|turns into a van|2a2f48 e8401c|ffd81c|🤖|rays
racecar|toys|b|30 20 14|TURBO RC|remote control car|f02a1c 8a0a0a|ffe03a|🏎️|swoosh
puzzle|toys|b|30 22 6|1000 PIECES|of a turtle|38b0a0 186a70|ffffff|🧩|swoosh
boardgame|toys|b|38 26 6|FAMILY FEUDING|the last board game|7a28c8 40108a|ffd83a|🎲|rays
dough|toys|b|24 16 7|DOH TOWN|10 colours|58c0ff ff8a3a|ffffff|🎨|dots
dino|toys|b|32 26 14|T-WRECKS|he walks he roars|2a8a3a 0c4a1c|ffe03a|🦖|rays
teaset|toys|b|32 24 12|POSH TEA|for four bears|ffc0e0 c88aff|ffffff|🫖|dots
slime|toys|c|9 10 9|SLIME TIME|goopy|7aff3a 28b81c|5a14a0|👾|dots
cards|toys|b|7 10 3|TURTLE TCG|booster pack|1c2f88 7a1cb0|ffd83a|🐢|rays
waterblast|toys|b|60 26 9|SOAKZILLA|3 litre tank|ff7a0c 1c90f0|ffffff|💦|swoosh
headphones|elec|b|20 23 9|THUMP|wireless headphones|14161c 3a3f4c|ff3a5a|🎧|half
speaker|elec|b|22 14 10|BOOM ROOM|bluetooth speaker|1c50c8 0a1c60|ffffff|🔊|rays
gamepad|elec|b|18 17 8|THUMBSTICK|controller|e8e8f0 a8b0c0|d81c3a|🎮|swoosh
gamebox|elec|b|14 19 2|TURTLE KART|racing game|28b84a 0c6a28|ffffff|🐢|rays
gamebox2|elec|b|14 19 2|PROP COP|find the lamp|d83a1c 5a0c0c|ffffff|🔎|rays
gamebox3|elec|b|14 19 2|FARM ARMS|farming shooter|f0b01c 7a4a0c|ffffff|🚜|swoosh
camera|elec|b|17 15 11|SNAPPER|instant camera|58d8d0 ffffff|e8301c|📷|swoosh
printer|elec|b|46 26 34|PAPER JAM|colour printer|f4f6fa c0c8d4|1c60c8|🖨️|band
tablet|elec|b|21 27 4|SLAB 8|8 inch tablet|ffffff c8d4e8|14181f|📱|swoosh
bulbs|hard|b|13 13 7|WATT'S UP|4 led bulbs|ffe03a f0a80c|1c3a7a|💡|rays
batteries|hard|b|11 16 3|JUICED|24 AA batteries|14161c c86a1c|ffd23a|🔋|half
tape|hard|b|14 14 6|STICK IT|duct tape|58606c 2a2f38|ffd81c|🦆|swoosh
drill|hard|b|32 28 12|HOLEY|20 volt drill|ffc81c e8940a|14161c|🔩|swoosh
screws|hard|b|11 8 6|SCREW IT|200 screws|2a5a8a 143050|ffd23a|🔩|band
paint|hard|c|17 19 17|COAT CHECK|interior paint|ffffff d8e0ea|e8401c|🎨|half
spraypaint|hard|c|7 20 7|PSSST|spray paint|28c8a0 0c7a60|ffffff|🎨|rays
glue|hard|t|7 17 5|FOREVER|wood glue|ffe03a f0b81c|d8281c|🪵|band
motoroil|auto|j|12 25 9|SLIPSTREAM|5W-30 motor oil|1c2028 e8a01c|ffffff|🛢️|half
antifreeze|auto|j|19 30 12|COOL HAND|antifreeze|28c83a 0c7a1c|ffffff|❄️|rays
washfluid|auto|j|19 30 12|SQUEEGEE|washer fluid|38a0ff 0c58d0|ffffff|💧|swoosh
carwax|auto|b|14 11 11|WAX ON|car wax|c81c1c 1c1c20|ffd83a|🚗|swoosh
airfresh|auto|b|10 18 2|NEW CAR|pine smell|2a9a4a 0c5a24|ffffff|🌲|band
fertil|garden|g|34 48 12|GROW UP|lawn food|38a83a 0c6a1c|ffe03a|🌱|rays
seed|garden|g|28 38 10|GRASS ACT|grass seed|8ad04a 3a8a1c|ffffff|🌿|swoosh
charcoal|garden|g|30 46 16|BRIQUETTE|charcoal|1c3a8a 0a1440|ffffff|🔥|rays
football|sport|b|24 18 18|KICKOFF|football|c8641c 7a3410|ffffff|🏈|swoosh
dumbbell|sport|b|30 14 14|HEAVY STUFF|2 x 5 kg|2a2f3a e8301c|ffffff|🏋️|rays
yogamat|sport|b|14 62 14|BENDY|yoga mat|a878f0 5ac8d8|ffffff|🧘|swoosh
lure|sport|b|12 16 4|FISHY BIZ|lure set|2a90b8 0c4a70|ffe03a|🎣|swoosh
tentbox|sport|b|62 22 22|INTENTS|4 person tent|e8742a 2a6a4a|ffffff|⛺|swoosh
pillow|home|g|46 32 14|HEADQUARTERS|2 soft pillows|e8f0ff a8c0f0|2a4a9a|🛏️|dots
candle|home|c|10 12 10|WICKED|vanilla candle|fff0d0 f0c890|8a4a1c|🕯️|half
frame|home|b|24 30 3|SAY CHEESE|photo frame|2a2320 5a4a40|ffffff|🖼️|band
toaster|home|b|32 24 20|CRUMBY|2 slice toaster|e83a28 a81814|ffffff|🍞|swoosh
blender|home|b|24 38 22|WHIRLY|600 watt blender|28b8a8 0c6a70|ffffff|🍹|rays
airfryer|home|b|34 36 34|HOT AIR|air fryer|1c2028 4a5264|ff8a1c|🍟|rays
coffeemaker|home|b|28 36 22|DRIP DROP|12 cup coffee maker|a81c1c 3a0c0c|ffe0b0|☕|swoosh
pan|home|b|34 34 8|NON STICK UP|frying pan|28303c d83a1c|ffffff|🍳|swoosh
storage|home|b|46 28 32|STASH|storage tote|38a0d8 1c60a0|ffffff|📦|band
rug|home|b|22 60 22|FLOOR SCORE|soft rug|c8a888 8a5a48|ffffff|🧶|stripes
pizza|frozen|b|32 32 4|SLICE OF LIFE|pepperoni pizza|d8241c 8a0c0c|ffe03a|🍕|rays
pizza2|frozen|b|32 32 4|THE BIG CHEESE|four cheese|2a8a3a 0c5a1c|ffe03a|🧀|rays
nuggets|frozen|g|26 30 8|CLUCKY 13|chicken nuggets|ffd01c f0880c|c81c1c|🍗|rays
fries|frozen|g|28 32 8|FRY ME|crinkle fries|e8241c 9a0c0c|ffe03a|🍟|stripes
icecream|frozen|u|20 14 16|MOO FREEZE|vanilla|fff4d8 f0c878|2a50b0|🍨|dots
icecream2|frozen|u|20 14 16|MOO FREEZE|mint chip|a8f0d0 48c098|5a2a1c|🍦|dots
waffles|frozen|b|22 15 9|WAFFLE ON|10 waffles|ffd83a f0a01c|c8281c|🧇|swoosh
popsicle|frozen|b|22 18 9|BRAIN FREEZE|20 ice pops|58c8ff ff5aa0|ffffff|🍧|rays
veg|frozen|g|20 24 6|FROZEN PEAS|and thank you|58c04a 1c7a28|ffffff|🫛|swoosh
burrito|frozen|b|20 12 6|BURRITO BABY|bean & cheese|e8601c 9a2a0c|ffe83a|🌯|swoosh
tvdinner|frozen|b|24 19 5|COUCH FEAST|meatloaf dinner|2a3a78 0c1440|ffd83a|🍽️|band
milk|dairy|j|15 27 15|MOO|whole milk|f4f8ff c8dcf8|c81c28|🐄|half
milk2|dairy|j|15 27 15|MOO|2% milk|f4f8ff c8dcf8|1c50c8|🐄|half
choccy|dairy|j|13 24 10|MOO|chocolate milk|7a3a1c 48200c|ffffff|🐄|half
eggs|dairy|b|29 8 11|SUNNY & SONS|12 large eggs|ffe8a0 f0c040|b8401c|🥚|band
butter|dairy|b|13 7 7|BUTTER UP|salted butter|ffe03a f0b01c|1c4aa8|🧈|swoosh
yogurt|dairy|u|9 10 9|YO GURT|strawberry|ffb0d0 f0609a|ffffff|🍓|half
cheddar|dairy|b|15 10 5|SAY CHEESE|sharp cheddar|ffa81c e8700a|ffffff|🧀|swoosh
shredded|dairy|g|18 23 4|SHRED IT|mexican blend|1c60c0 0c3a80|ffd83a|🧀|rays
creamch|dairy|u|11 7 11|SCHMEAR|cream cheese|d8ecff 88b8f0|1c3a90|🥯|band
bacon|meat|b|24 30 3|SIZZLE|thick bacon|c81c28 7a0a14|ffe8d0|🥓|stripes
hotdogs|meat|b|22 15 4|FRANKLY|8 hot dogs|ffd01c d8301c|ffffff|🌭|swoosh
burger|meat|b|22 18 6|PATTY PARTY|beef patties|2a2320 8a1c14|ffffff|🍔|band
sausage|meat|b|22 17 5|LINK UP|breakfast links|b8501c 6a240c|ffe8b0|🌭|band
ham|meat|b|18 16 3|HAMLET|honey ham|ff9aa8 d84a68|ffffff|🐖|swoosh
bread|bread|g|13 14 32|LOAFER|white bread|fff4d8 f0b850|c8281c|🍞|dots
wheat|bread|g|13 14 32|LOAFER|whole wheat|c8883a 7a4818|ffffff|🌾|dots
buns|bread|g|24 12 20|BUN INTENDED|8 burger buns|58b8f0 1c78c8|ffffff|🍔|dots
bagels|bread|g|16 14 24|HOLE LOTTA|6 bagels|3a2a6a 1c1440|ffd8a0|🥯|dots
'''
PACK = {}
for l in RAW.strip().split('\n'):
    n, cat, k, d, name, sub, bg, ink, pic, pat = l.split('|'); w, h, t = map(float, d.split()); PACK[n] = dict(cat=cat, k=k, w=w, h=h, d=t, name=name, sub=sub, bg=['#'+c for c in bg.split()], ink='#'+ink, pic=pic, pat=pat)
if __name__ == '__main__': import collections; print(len(PACK), collections.Counter(p['cat'] for p in PACK.values()))
