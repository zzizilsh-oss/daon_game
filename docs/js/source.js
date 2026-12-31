// 소스파일: 어른이 따로 넣는 자료(그림, 이름, 소리)를 한데 모은 파일. 한 번 넣으면 안에 든 것이 모두 들어간다.
// 모양은 { kind: 'calm-play-source', version: 1, parts: [자료, 자료, ...] }이고, 자료 하나하나는 저마다 kind가 있다. tools/source_pack.py가 만든다.
// 소스파일은 통째로 갈아 끼운다. 전에 넣은 자료 가운데 새 소스파일에 없는 것은 빠진다.
import { dexPack, hasPack, readPack, loadPack, keepPack, dropPack } from './dex.js';
import { bookPack, hasBook, readBook, loadBook, keepBook, dropBook } from './book.js';
import { familyPack, hasFamily, readFamily, loadFamily, keepFamily, dropFamily } from './family.js';
import { numberPack, hasNumbers, readNumbers, loadNumbers, keepNumbers, dropNumbers } from './blocks.js';
import { letterPack, hasLetters, readLetters, loadLetters, keepLetters, dropLetters } from './letters.js';
import { changerPack, hasChangers, readChangers, loadChangers, keepChangers, dropChangers } from './changers.js';

const KIND = 'calm-play-source', LIMIT = 200e6;
/**
 * 앱이 아는 자료. 새 자료는 여기에 한 줄을 더한다. 저장 자리는 자료마다 따로 둔다.
 * now 지금 들어 있는 것({ title, items } 또는 null), has 넣어 두었는지, load 저장한 것을 읽기, read(글) 맞는지 보고 틀리면 오류, keep(글) 저장, drop 빼기
 */
export const PARTS = [
  { kind: 'calm-play-dex', now: dexPack, has: hasPack, load: loadPack, read: readPack, keep: (str) => keepPack(new Blob([str])), drop: dropPack },
  { kind: 'calm-play-numbers', now: numberPack, has: hasNumbers, load: loadNumbers, read: readNumbers, keep: keepNumbers, drop: dropNumbers },
  { kind: 'calm-play-letters', now: letterPack, has: hasLetters, load: loadLetters, read: readLetters, keep: keepLetters, drop: dropLetters },
  { kind: 'calm-play-changers', now: changerPack, has: hasChangers, load: loadChangers, read: readChangers, keep: keepChangers, drop: dropChangers },
  { kind: 'calm-play-book', now: bookPack, has: hasBook, load: loadBook, read: readBook, keep: keepBook, drop: dropBook },
  { kind: 'calm-play-family', now: familyPack, has: hasFamily, load: loadFamily, read: readFamily, keep: keepFamily, drop: dropFamily },
];
const known = (kind) => PARTS.find((p) => p.kind === kind);
/** 들어 있는 자료들 */
export const inside = () => PARTS.map((p) => p.now()).filter(Boolean);

/**
 * 소스파일을 이 기기에 넣는다. 저장하기 전에 모두 살펴보아, 하나라도 틀리면 아무것도 바꾸지 않고 오류를 던진다.
 * 자료 하나만 든 파일도 받으며, 그때는 그 자료만 바꾼다. 이 앱이 아직 모르는 자료의 수를 돌려준다.
 */
export async function keepSource(file) {
  if (file.size > LIMIT) throw new Error('파일이 너무 커요');
  let all;
  try { all = JSON.parse(await file.text()); } catch { throw new Error('소스파일이 아니에요'); }
  const whole = all?.kind === KIND;
  if (whole ? all.version !== 1 || !Array.isArray(all.parts) || new Set(all.parts.map((p) => p?.kind)).size !== all.parts.length : !known(all?.kind)) throw new Error('소스파일이 아니에요');
  const list = whole ? all.parts : [all], ready = list.filter((p) => known(p?.kind)).map((p) => ({ part: known(p.kind), str: JSON.stringify(p) }));
  if (!ready.length) throw new Error('넣을 자료가 없어요');
  for (const { part, str } of ready) part.read(str);
  for (const { part, str } of ready) await part.keep(str);
  if (whole) for (const p of PARTS) if (p.has() && !ready.some((r) => r.part === p)) await p.drop();
  return list.length - ready.length;
}
export async function dropSource() { for (const p of PARTS) if (p.has() || p.now()) await p.drop(); }
