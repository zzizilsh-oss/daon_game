#!/usr/bin/env python3
"""'내 도감'에 넣을 파일을 만든다. 만든 파일과 재료는 이 저장소에 넣지 않는다.
사용법: python3 tools/dex_pack.py 재료폴더 나올파일.json
재료폴더/dex.json: {"title": "우리 집 도감", "groups": [{"id": "a", "label": "동물"}],
  "items": [{"name": "토끼", "about": "귀가 길어. 깡충깡충 뛰어.", "group": "a", "picture": "토끼.jpg", "voice": "토끼.mp3", "aboutVoice": "토끼_설명.mp3"}]}
cut은 다른 놀이에도 나올 그림(바탕이 투명한 webp나 png), parts는 이름을 한 글자씩 읽은 소리의 목록이다. cut이 없는 친구는 도감에만 나온다.
그리기와 한붓그리기에 나오려면 cut과 같은 크기의 선 그림(line), 너비 나누기 높이(ratio), 높이를 1로 본 테두리 점(edge: x, y, x, y ...)도 적는다.
모습이 여럿인 친구는 looks에 그림 2~6장을 적는다(예: ["토끼.webp", "토끼2.webp"]). 누르면 한 화면에 함께 나온다.
groups를 적으면 도감 위쪽에 묶음마다 단추가 생긴다. tabs가 true가 아닌 파일은 묶음이 여럿이어도 한 단추로 모인다.
name과 picture 말고는 없어도 된다. 그림은 jpg, png, webp, 소리는 mp3."""
import base64, json, pathlib, sys
from PIL import Image

TYPES = {'.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.mp3': 'audio/mpeg'}


def uri(path): return f'data:{TYPES[path.suffix.lower()]};base64,' + base64.b64encode(path.read_bytes()).decode()


def look(path):
    with Image.open(path) as im: w, h = im.size
    return dict(w=w, h=h, picture=uri(path))


def pack(folder):
    folder = pathlib.Path(folder)
    d = json.loads((folder / 'dex.json').read_text())
    items = [{**a, **{k: uri(folder / a[k]) for k in ('picture', 'cut', 'line', 'voice', 'aboutVoice') if k in a}, **({'parts': [uri(folder / f) for f in a['parts']]} if 'parts' in a else {})} for a in d['items']]
    for a in items:
        if 'looks' in a: a['looks'] = [look(folder / f) for f in a['looks']]
    return dict(kind='calm-play-dex', version=2, title=d['title'], groups=d.get('groups', []), tabs=bool(d.get('groups')), items=items)


if __name__ == '__main__':
    out = pathlib.Path(sys.argv[2])
    p = pack(sys.argv[1]); out.write_text(json.dumps(p, ensure_ascii=False, separators=(',', ':')))
    print(out, len(p['items']), '개', out.stat().st_size // 1024, 'KB')
