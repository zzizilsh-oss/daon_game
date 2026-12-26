// tools/dense.py가 만든 파일입니다. 직접 고치지 마세요.
// 물건 자리는 그림마다 boards/이름.json에 25판씩 있다: [번호, x, y, 크기, 기울기, 뒤집기, 앞 물건에 가려지는 곳(가운데에서 잰 반 칸 단위의 다각형들)]
export const SCENES = ["shop","toys","green","harbor","winter","glass","camp","market","library","train","clock","space","bakery","balloon","undersea","windmill","herbs","night","jungle","mill","spa","desert","sheep","post","toymaker","canal","pottery","music","museum","ship"];
export const DEEP = 1.5, EDITION = 2; // 그림 파일이 칸보다 촘촘한 정도, 판의 판본(자리가 달라지면 오른다)
export const THINGS = [["bell","종"],["mushroom","버섯"],["duck","나무 오리"],["key","열쇠"],["mitten","장갑"],["snail","달팽이"],["boat","종이배"],["spoon","숟가락"],["acorn","도토리"],["bird","파랑새"],["glasses","안경"],["candle","촛불"],["harmonica","하모니카"],["top","팽이"],["feather","깃털"],["watch","시계"],["yarn","털실"],["can","물뿌리개"],["pinecone","솔방울"],["lock","자물쇠"],["ladybird","무당벌레"],["comb","머리빗"],["scroll","두루마리"],["shell","소라"]]; // [파일 이름, 부르는 이름]
const ROUND = ["shop","camp","green","market","clock","winter","library","balloon","toys","undersea","sheep","night","museum","jungle","bakery","harbor","train","windmill","space","desert","glass","post","mill","music","ship","herbs","spa","toymaker","canal","pottery"], PER = 25, FIRST = 4; // 나오는 차례, 그림마다 판 수, 판 번호를 번갈아 매긴 처음 그림의 수
const number = (s, i) => (s < FIRST ? i * FIRST + s : s * PER + i);
/** 판 번호(진행 기록)가 어느 그림의 몇째 판인지. 그림이 늘어도 먼저 나간 번호는 바뀌지 않는다. */
export const board = (no) => (no < FIRST * PER ? [SCENES[no % FIRST], Math.floor(no / FIRST)] : [SCENES[Math.floor(no / PER)], no % PER]);
/** 나오는 차례대로 늘어놓은 판 번호. 모든 그림이 한 번씩 나온 뒤에 다시 나온다. */
export const ORDER = Array.from({ length: PER }, (_, i) => ROUND.map((n) => number(SCENES.indexOf(n), i))).flat();
