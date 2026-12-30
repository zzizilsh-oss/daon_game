#!/usr/bin/env python3
"""글자 친구의 그림 파일을 만든다. 만든 파일과 재료는 이 저장소에 넣지 않는다.
사용법: python3 tools/letters_pack.py 재료폴더 나올파일.json
재료폴더/letters.json: {"title": "글자 친구 그림", "items": [{"ch": "ㄱ", "picture": "01.webp"}, ...]}
ch는 기본 자음 14개와 기본 모음 10개. 없는 글자는 앱의 글자 친구가 나온다. 바탕이 비치는 webp나 png가 좋다."""
import json, pathlib, sys
from PIL import Image
from dex_pack import uri


def pack(folder):
    folder = pathlib.Path(folder); d = json.loads((folder / 'letters.json').read_text()); items = []
    for a in d['items']:
        f = folder / a['picture']
        with Image.open(f) as im: w, h = im.size
        items.append(dict(ch=a['ch'], w=w, h=h, picture=uri(f)))
    return dict(kind='calm-play-letters', version=1, title=d['title'], items=items)


if __name__ == '__main__':
    out = pathlib.Path(sys.argv[2]); p = pack(sys.argv[1])
    out.write_text(json.dumps(p, ensure_ascii=False, separators=(',', ':')))
    print(out, len(p['items']), '개', out.stat().st_size // 1024, 'KB')
