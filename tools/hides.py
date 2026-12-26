"""풍경마다 숨는 물건 스무 가지. 종류가 풍경마다 다르고, 그 풍경에 이미 그려진 것과 헷갈리는 것은 넣지 않는다. 한 판에는 이 가운데 열여섯 가지가 나온다.

한 줄에 다섯 가지씩 네 줄. 앞은 아이에게 들려주는 이름이고, 뒤의 영어는 무엇을 그릴지 정한 풀이다. 그림은 tools/trinkets/의 같은 이름 파일에 코드로 그려 둔다."""

_LIST = '''
shop | 마을 가게 | village general store; honey wood, checked cloth, bread and jam colours
옥수수=corn cob, 가지=purple eggplant, 바나나=bunch of bananas, 파인애플=pineapple, 레몬=lemon
우유갑=milk carton, 달걀=white egg, 프라이팬=frying pan, 국자=soup ladle, 주전자=kettle with a spout
앞치마=apron, 동전 지갑=clasp coin purse, 전구=light bulb, 빗자루=straw broom, 칫솔=toothbrush
비누=bar of soap with bubbles on it, 휴지=toilet paper roll, 사탕=wrapped candy, 치약=toothpaste tube, 계산기=calculator with blank keys
undersea | 바닷속 마을 | village on the sea floor; coral, pearl and sand tones
문어=octopus, 꽃게=crab, 해마=seahorse, 조개=clam with a pearl, 소라=spiral conch shell
해파리=jellyfish, 가오리=stingray, 상어=friendly small shark, 새우=shrimp, 돌고래=dolphin
오징어=squid, 복어=round pufferfish, 소라게=hermit crab, 성게=purple sea urchin, 닻=ship's anchor
삼지창=trident, 왕관=golden crown, 편지 담긴 병=glass bottle with a letter inside, 오리발=pair of swim flippers, 물안경=diving mask with snorkel
camp | 숲속 캠핑장 | night campsite in the woods; canvas, rope, bark and tartan
손전등=flashlight, 나침반=compass, 하모니카=harmonica, 야구 모자=baseball cap, 등산화=hiking boot
낚싯대=fishing rod with a reel, 호루라기=whistle on a cord, 잠자리채=butterfly net, 반딧불이=firefly, 무당벌레=red ladybird
고슴도치=hedgehog, 솔방울=pinecone, 도토리=acorn, 밤송이=chestnut in its prickly shell, 소시지 꼬치=sausage on a stick
물통=round metal canteen with a strap, 우쿨렐레=ukulele, 베개=pillow, 구급상자=first aid box, 라디오=portable radio with an antenna
green | 채소 온실 | wooden vegetable greenhouse; terracotta, twine, soft earth colours
물뿌리개=watering can, 고무장화=yellow rubber boot, 밀짚모자=straw hat, 달팽이=snail, 지렁이=smiling earthworm
꿀벌=bee, 나비=butterfly, 분무기=spray bottle, 전지가위=garden pruning shears, 갈퀴=garden rake
허수아비=friendly scarecrow, 딸기=strawberry, 참외=yellow striped oriental melon, 고구마=purple sweet potato, 감자=potato
양파=onion, 고추=red chili pepper, 파프리카=yellow bell pepper, 두더지=mole, 장갑=striped gardening glove
market | 항구 시장 | busy harbour market; striped awnings, sun-faded paint, rope trims
물고기=blue fish, 갈매기=seagull, 아이스크림=ice cream cone, 솜사탕=cotton candy on a stick, 핫도그=hot dog
팝콘=popcorn in a striped box, 종=hand bell, 확성기=megaphone, 저울=balance scale, 동전=gold coin with a star
선장 모자=captain's hat, 바람개비=pinwheel, 선글라스=sunglasses, 손가방=handbag, 꽃다발=bouquet of flowers
코코넛=half coconut, 체리=pair of cherries, 꿀단지=honey pot, 치즈=wedge of cheese with holes, 아코디언=accordion
clock | 다락방 시계 공방 | attic clock workshop; brass, copper and dark walnut
열쇠=old key, 모래시계=hourglass, 안경=round eyeglasses, 기름통=small oil can with a long spout, 자석=horseshoe magnet
자물쇠=padlock, 오르골=music box with a crank, 파랑새=small blue bird, 줄자=tape measure, 촛불=candle in a holder
연필=pencil, 찻잔=teacup on a saucer, 쿠키=round chocolate chip cookie, 슬리퍼=one slipper, 액자=small oval picture frame
우산=closed umbrella, 돼지 저금통=piggy bank, 건전지=battery, 전화기=old rotary telephone, 깃털=feather
winter | 눈 내린 겨울 장터 | snowy winter fair; knitted patterns, frost, berry red and pale blue
벙어리장갑=one mitten, 털 장화=fur winter boot, 눈송이=big snowflake, 고드름=cluster of icicles, 스키=pair of skis
귀마개=earmuffs, 지팡이 사탕=candy cane, 생강 쿠키=gingerbread man, 크리스마스 양말=Christmas stocking, 노란 별=yellow star
눈삽=snow shovel, 붕어빵=fish-shaped waffle cake, 호두=walnut, 호두까기 인형=nutcracker doll, 스노볼=snow globe
순록=small reindeer, 이글루=igloo, 털실=ball of yarn, 스웨터=sweater, 귤=tangerine
library | 이층 도서관 | two-storey library; polished old wood, leather, gold trim, fairy tales
지우개=pink eraser, 돋보기=magnifying glass, 가위=scissors, 필통=pencil case, 지구본=globe on a stand
잉크병=ink bottle with a quill, 도장=wooden rubber stamp, 헤드폰=headphones, 퍼즐=one jigsaw puzzle piece, 주사위=dice
체스 말=chess knight, 요술봉=magic wand with a star, 마법사 모자=wizard hat, 아기 용=cute orange baby dragon, 유니콘=unicorn
호박 마차=pumpkin carriage, 사과=red apple, 유리 구두=glass slipper, 종이비행기=paper airplane, 테이프=roll of sticky tape in a dispenser
balloon | 열기구 잔치 | hot-air balloon festival at sunset; peach, yellow and sky-blue stripes
구름=white cloud, 무지개=rainbow, 해님=sun with rays, 잠자리=dragonfly, 낙하산=parachute
비행기=small propeller plane, 헬리콥터=helicopter, 비눗방울 막대=bubble wand, 배드민턴 채=badminton racket, 셔틀콕=shuttlecock
축구공=soccer ball, 부메랑=boomerang, 와플=waffle, 컵케이크=cupcake, 주스=juice box with a straw
트로피=golden trophy, 메달=medal on a ribbon, 새 둥지=bird's nest with eggs, 민들레=fluffy dandelion, 부채=folding fan
toys | 장난감 방 | big toy room; painted wood, cheerful pastel colours, dots and stars
팽이=spinning top, 로봇=toy robot, 공룡=orange toy dinosaur, 요요=yo-yo, 딸랑이=baby rattle
포클레인=toy excavator, 탬버린=tambourine, 실로폰=xylophone with mallets, 크레파스=crayon, 볼링 핀=bowling pin
줄넘기=skipping rope, 세발자전거=tricycle, 종이배=paper boat, 하트 쿠션=heart cushion, 젖병=baby bottle
코끼리=toy elephant, 기린=toy giraffe, 킥보드=kick scooter, 사자=toy lion, 깜짝 상자=jack-in-the-box
sheep | 양 목장 | sheep farm; wool, straw, weathered wood, gingham cloth
우유통=metal milk can, 소 방울=cowbell, 말굽=horseshoe, 트랙터=red tractor, 카우보이모자=cowboy hat
거위=white goose, 칠면조=turkey, 염소=goat, 조랑말=pony, 강아지 집=doghouse
뼈다귀=dog bone, 피리=wooden pipe flute, 곡괭이=pickaxe, 물 펌프=old hand water pump, 닭 풍향계=rooster weathervane
사다리=ladder, 배=yellow pear, 밧줄=coil of rope, 머리빗=wooden comb, 우편함=farm mailbox on a post
night | 등불 야시장 | lantern-lit night market; warm amber, lantern red, dark wood
탈=smiling Korean wooden mask, 금붕어=goldfish in a bag of water, 폭죽=firework rocket, 한복=Korean hanbok dress, 고무신=one Korean rubber shoe
복주머니=Korean lucky pouch, 김밥=slice of gimbap, 초밥=salmon sushi, 송편=half-moon rice cake, 박쥐=cute little bat
사과 사탕=candy apple on a stick, 반지=ring with a gem, 목걸이=bead necklace, 종이학=paper crane, 풍경=small wind chime
장구=Korean hourglass drum, 호리병=gourd-shaped bottle, 연꽃=pink lotus flower, 손거울=hand mirror, 도깨비방망이=bumpy goblin club, cute
museum | 자연사 박물관 | natural history museum; aged bronze, ivory, stone, dusty purple
투구=knight's helmet, 방패=shield, 피라미드=pyramid, 스핑크스=sphinx statue, 매머드=woolly mammoth
카메라=camera, 베레모=beret, 붓=paintbrush, 딱정벌레=shiny beetle, 하프=harp
돌하르방=Jeju stone grandfather statue, 공룡 알=spotted dinosaur egg, 돌도끼=stone axe, 화살=arrow, 카누=canoe
팔레트=painter's palette, 조각상=marble bust statue, 마차=horse carriage without a horse, 왕의 의자=royal throne, 무전기=walkie-talkie
jungle | 정글 탐험 | jungle expedition; canvas, leather, bamboo, bright tropical colours
원숭이=monkey, 호랑이=tiger cub, 도마뱀=orange lizard, 큰부리새=toucan, 나무늘보=sloth
표범=leopard cub, 고릴라=baby gorilla, 코뿔소=rhino, 하마=hippo, 플라밍고=flamingo
타조=ostrich, 개미핥기=anteater, 지프차=safari jeep, 횃불=torch, 황금 가면=golden mask with a smile
봉고=bongo drums, 보물 상자=treasure chest, 개미=ant, 아르마딜로=armadillo, 보석=big blue gem
bakery | 과자 부엌 | pink pastry kitchen; icing, sprinkles, rose pink, cream and caramel
마카롱=macaron, 푸딩=caramel pudding, 초콜릿=chocolate bar, 도넛=ring donut with sprinkles, 크루아상=croissant
프레첼=pretzel, 포크=fork, 찻주전자=round teapot, 밀크셰이크=milkshake with a straw, 롤케이크=slice of swiss roll cake
냄비=cooking pot with a lid, 토스터=toaster, 고깔모자=party cone hat, 리본=ribbon bow, 버터=block of butter on a dish
꿀 뜨개=honey dipper, 막대 사탕=round lollipop, 냉장고=small fridge, 믹서기=blender, 곰 젤리=gummy bear
harbor | 바닷가 항구 | seaside harbour village; navy and white stripes, driftwood, sandy tones
튜브=striped swim ring, 서핑보드=surfboard, 수영복=child's swimsuit, 물개=seal, 수달=sea otter
펠리컨=pelican, 노=boat oar, 그물=fishing net, 아이스바=popsicle on a stick, 팥빙수=bowl of shaved ice
부표=floating buoy, 잠수 헬멧=old diving helmet, 거북이=brown sea turtle, 망원경=spyglass, 해적 모자=pirate hat without a skull
구명조끼=life vest, 도시락=open lunch box, 기타=guitar, 셔츠=beach shirt, 샌드위치=triangle sandwich
train | 가을 기차역 | autumn railway station; suitcase leather, brass, rust and pumpkin colours
기차표=train ticket with a hole punch mark, 깃발=red signal flag, 신호등=traffic light, 신문=folded newspaper, 종이컵=paper coffee cup
중절모=bowler hat, 목베개=travel neck pillow, 사이다=soda bottle, 너구리=raccoon, 사슴=deer
감=orange persimmon, 유모차=baby stroller, 지도=folded map, 버스=bus, 소방차=fire truck
구두=leather shoe, 지팡이=walking cane, 자판기=vending machine, 참새=sparrow, 소화기=fire extinguisher
windmill | 하늘섬 농장 | floating island farm in the sky; birch wood, honey yellow, pale sky blue
날개=pair of white angel wings, 초승달=crescent moon, 번개=yellow lightning bolt, 가오리연=stingray-shaped kite, 빨간 풍선=red balloon on a string
황새=stork, 그네=wooden swing with ropes, 블루베리=blueberries, 포도=bunch of purple grapes, 복숭아=peach
병아리=yellow chick, 튤립=red tulip, 제비=swallow bird, 비둘기=white dove, 벌집=honeycomb
밀 이삭=ear of wheat, 열기구=hot-air balloon, 자두=red plum, 요정=little fairy with wings, 새장=bird cage
space | 우주선 공장 | rocket workshop; riveted metal, silver, coral red and pale teal
외계인=cute purple alien, 비행접시=flying saucer, 인공위성=satellite with solar panels, 달 탐사차=moon rover, 별똥별=shooting star
달력=desk calendar with blank squares, 리모컨=remote control, 접시 안테나=satellite dish, 드릴=electric drill, 산소통=oxygen tank
노트북=laptop, 안전모=yellow hard hat, 로봇 강아지=robot dog, 제트팩=jetpack, 선풍기=electric fan
마이크=microphone, 플러그=electric plug with a cord, 우주인=astronaut, 조이스틱=joystick, 컵라면=cup noodles
desert | 사막 시장 | desert bazaar; hammered brass, woven patterns, saffron, turquoise and terracotta
요술 램프=magic oil lamp, 터번=turban with a jewel, 뾰족 신발=curly-toed slipper, 물주머니=leather water pouch, 독수리=eagle
미어캣=meerkat, 만돌린=round lute, 보석함=open jewel box, 팔찌=bracelet, 향수병=perfume bottle
양산=lace parasol, 케밥=meat kebab on a skewer, 아몬드=almond, 안장=saddle, 스카프=patterned scarf
마라카스=pair of maracas, 캐스터네츠=castanets, 귀걸이=pair of earrings, 실타래=spool of thread, 벽돌=brick
glass | 꽃 온실 | glass flower house; white iron, rose porcelain, soft pink and lemon
벌새=hummingbird, 카나리아=yellow canary, 백조=swan, 손수건=lace handkerchief, 바이올린=violin
드레스=pink dress, 뾰족구두=high-heeled shoe, 화관=flower crown, 머리핀=hair clip with a flower, 아기 천사=little cupid statue
온도계=thermometer, 흔들의자=rocking chair, 촛대=candelabra with three candles, 발레 신발=ballet slipper, 나비넥타이=bow tie
립스틱=lipstick, 소파=small sofa, 애벌레=yellow caterpillar, 색칠 달걀=painted Easter egg, 레모네이드=glass of lemonade
post | 숲속 우체국 | forest post office; brown paper, string, letter-box red
오토바이=motor scooter, 트럭=delivery truck, 풀=glue stick, 볼펜=ballpoint pen, 스테이플러=stapler
타자기=typewriter, 넥타이=necktie, 비옷=raincoat, 클립=paper clip, 배지=round badge with a star
알람 시계=alarm clock, 딱따구리=woodpecker, 사슴벌레=stag beetle, 나팔=curled post horn, 손목시계=wristwatch
운동화=sneaker, 목도리=knitted scarf, 장난감 병정=toy soldier, 삼각자=triangle ruler, 보온병=thermos bottle
mill | 물레방아 마을 | watermill village; old oak, flour linen, blue and white cottage colours
맷돌=millstone with a handle, 아기 오리=duckling, 비버=beaver, 도끼=axe, 절구=wooden mortar and pestle
항아리=big brown clay jar with a lid, 주걱=rice paddle, 두루미=crane bird, 당나귀=donkey, 대걸레=mop
다리미=clothes iron, 빨래집게=clothespin, 짚신=straw shoe, 우물=small well with a roof, 땅콩=peanut
까치=magpie, 뗏목=log raft, 가마솥=iron cauldron with a wooden lid, 돌탑=stack of stones, 오소리=badger
music | 음악 교실 | music hall; lacquered violin wood, brass, coral velvet
마술사 모자=black top hat, 장미=red rose, 색소폰=saxophone, 발레리나=ballerina doll, 백파이프=bagpipes
오카리나=ocarina, 카세트=cassette tape, 스피커=loudspeaker box, 망토=red cape, 파티 가면=party eye mask
하트 카드=playing card with a heart, 꼭두각시=string puppet, 반짝이 공=disco ball, 무대 조명=stage spotlight, 귀뚜라미=brown cricket insect
텔레비전=old television, 리코더=recorder flute, 방울=jingle bells on a handle, 소고=small Korean hand drum with a handle, 물병=water bottle
ship | 돛단배 | deck of a big sailing ship; rope, sailcloth, brass, navy and cream
앵무새=red parrot, 안대=eye patch, 갈고리=captain's hook, 날치=flying fish, 고래=small whale
황새치=swordfish, 금덩이=gold bar, 암탉=hen, 망치=hammer, 작은 섬=tiny island with a palm tree
바다코끼리=walrus, 배 담긴 병=ship in a bottle, 허리띠=belt with a buckle, 두건=red bandana, 바닷가재=lobster
조끼=vest, 고기=meat on the bone, 비스킷=square biscuit, 줄줄이 소시지=string of sausages, 숟가락=wooden spoon
herbs | 약초 가게 | herbalist's shop in a tree; bark, cork, amber and lavender
청진기=stethoscope, 반창고=adhesive bandage, 붕대=roll of bandage, 버섯=red mushroom with spots, 인삼=ginseng root
생강=ginger root, 계피=bundle of cinnamon sticks, 수정 구슬=crystal ball on a stand, 깔때기=funnel, 마늘=garlic bulb
대추=red jujube fruits, 석류=cut pomegranate, 무화과=purple fig cut in half, 살구=apricot, 산딸기=raspberry
티백=tea bag with a string, 표주박=gourd dipper, 족제비=weasel, 왕진 가방=doctor's bag, 마스크=face mask with ear loops
spa | 온천 마을 | autumn hot-spring village; cypress wood, bamboo bands, orange and indigo
고무 오리=rubber duck, 샴푸=shampoo pump bottle, 스펀지=bath sponge, 드라이어=hair dryer, 목욕 가운=bathrobe
샤워기=shower head with a hose, 욕조=bathtub with feet, 목욕 솔=long bath brush, 종이우산=open paper umbrella, 나막신=wooden clog
경단 꼬치=rice dumplings on a skewer, 요구르트=small yogurt drink bottle, 비단잉어=orange and white koi fish, 판다=panda, 국화=yellow chrysanthemum
수영모=swimming cap, 체중계=bathroom scale, 죽순=bamboo shoot, 수도꼭지=water tap, 주먹밥=triangle rice ball
toymaker | 장난감 공장 | wooden toy maker's workshop; raw and half-painted wood, soft primary colours
마트료시카=nesting doll, 오뚝이=roly-poly doll, 캥거루=toy kangaroo, 돛단배=toy sailboat, 풍차=toy windmill
얼룩말=toy zebra, 요람=wooden cradle, 성=toy castle, 불도저=toy bulldozer, 경찰차=toy police car
구급차=toy ambulance, 회전목마=toy carousel, 관람차=toy ferris wheel, 시소=seesaw, 미끄럼틀=playground slide
코알라=toy koala, 낙타=toy camel, 잠수함=toy submarine, 등대=toy lighthouse, 썰매=wooden sled
canal | 비 오는 운하 마을 | canal town in soft rain; pastel houses, stripes, raindrops, grey-blue
빗방울=big blue raindrop, 고깔 표지=orange traffic cone, 소화전=red fire hydrant, 쓰레기통=trash can with a lid, 전차=tram
이젤=painter's easel, 바게트=baguette, 피자=pizza slice, 햄버거=hamburger, 감자튀김=french fries in a box
물총새=kingfisher bird, 롤러스케이트=roller skate, 스케이트보드=skateboard, 자전거 헬멧=bicycle helmet, 토스트=toast with jam
시나몬 롤=cinnamon roll, 장바구니=cloth shopping bag, 표지판=blank round road sign on a pole, 시계탑=clock tower, 분수=small fountain
pottery | 도자기 공방 | pottery workshop; clay red, blue and cream glaze, brush-painted rings
달걀 프라이=fried egg, 조각 케이크=slice of strawberry cake, 소금통=salt shaker, 소방관 모자=firefighter's helmet, 집게=kitchen tongs
해바라기=sunflower, 도마=wooden cutting board with a handle, 커피 그라인더=hand coffee grinder, 복고양이=waving lucky cat, 팬케이크=stack of pancakes
만두=dumpling, 새우튀김=fried shrimp, 물감=paint tube, 색연필=bundle of coloured pencils, 고무장갑=pink rubber glove
오븐 장갑=oven mitt, 스케치북=spiral sketchbook, 사과파이=apple pie, 젓가락=pair of chopsticks, 의자=small wooden chair
'''

PLACE, HIDES = {}, {}  # 풍경: (부르는 이름, 재질과 빛깔) / 풍경: [(이름, 부탁할 때 쓰는 말), ...]
for _l in _LIST.strip().split('\n'):
    if '|' in _l: _n, _k, _e = (v.strip() for v in _l.split('|')); PLACE[_n] = (_k, _e); HIDES[_n] = []; continue
    for _p in _l.split(', '):
        if '=' in _p: HIDES[_n].append(tuple(_p.split('=')))
        else: HIDES[_n][-1] = (HIDES[_n][-1][0], f'{HIDES[_n][-1][1]}, {_p}')
