#!/usr/bin/env python3
"""변신하는 친구의 그림 파일을 만든다. 만든 파일과 재료는 이 저장소에 넣지 않는다.
사용법: python3 tools/changers_pack.py 재료폴더 나올파일.json
재료폴더/changers.json: {"title": "변신 친구", "items": [{"name": "이름", "about": "변신하면 자동차가 돼.", "looks": ["01a.webp", "01b.webp"], "voice": "01.mp3", "aboutVoice": "01c.mp3"}, ...]}
looks는 1~6장이고 첫 그림이 도감 목록에 나온다. about, voice, aboutVoice는 없어도 된다. 바탕이 비치는 webp나 png가 좋다."""
import json, pathlib, sys
from PIL import Image
from dex_pack import uri


def pack(folder):
    folder = pathlib.Path(folder); d = json.loads((folder / 'changers.json').read_text()); items = []
    for a in d['items']:
        looks = []
        for f in a['looks']:
            with Image.open(folder / f) as im: w, h = im.size
            looks.append(dict(w=w, h=h, picture=uri(folder / f)))
        items.append({**{k: a[k] for k in ('name', 'about') if a.get(k)}, 'looks': looks, **{k: uri(folder / a[k]) for k in ('voice', 'aboutVoice') if a.get(k)}})
    return dict(kind='calm-play-changers', version=1, title=d['title'], items=items)


if __name__ == '__main__':
    out = pathlib.Path(sys.argv[2]); p = pack(sys.argv[1])
    out.write_text(json.dumps(p, ensure_ascii=False, separators=(',', ':')))
    print(out, len(p['items']), '명', sum(len(a['looks']) for a in p['items']), '장', out.stat().st_size // 1024, 'KB')
