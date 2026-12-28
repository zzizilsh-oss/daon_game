#!/usr/bin/env python3
"""숫자 친구의 그림 파일을 만든다. 만든 파일과 재료는 이 저장소에 넣지 않는다.
사용법: python3 tools/numbers_pack.py 재료폴더 나올파일.json
재료폴더/numbers.json: {"title": "숫자 친구 그림", "items": [{"n": 4, "picture": "4.webp"}, ...]}
n은 0부터 20까지. 한 숫자에 그림이 여럿이면 앞의 것이 놀이에 나오고, 숫자를 다 쓰면 모두 나온다. 바탕이 비치는 webp나 png가 좋다."""
import json, pathlib, sys
from PIL import Image
from dex_pack import uri


def pack(folder):
    folder = pathlib.Path(folder); d = json.loads((folder / 'numbers.json').read_text()); items = []
    for a in d['items']:
        f = folder / a['picture']
        with Image.open(f) as im: w, h = im.size
        items.append(dict(n=a['n'], w=w, h=h, picture=uri(f)))
    return dict(kind='calm-play-numbers', version=1, title=d['title'], items=items)


if __name__ == '__main__':
    out = pathlib.Path(sys.argv[2]); p = pack(sys.argv[1])
    out.write_text(json.dumps(p, ensure_ascii=False, separators=(',', ':')))
    print(out, len(p['items']), '개', out.stat().st_size // 1024, 'KB')
