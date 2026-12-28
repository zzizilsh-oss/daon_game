#!/usr/bin/env python3
"""놀이에 놀러 올 친구들의 자료를 만든다(docs/js/family.js가 읽음). 만든 파일과 재료는 이 저장소에 넣지 않는다.
사용법: python3 tools/family_pack.py 재료폴더 나올파일.json
재료폴더/family.json: {"title": "우리 친구들", "items": [{"name": "토끼", "cut": "토끼.webp", "voice": "토끼.mp3", "parts": ["토.mp3", "끼.mp3"]}]}
cut은 바탕이 투명한 webp나 png, voice는 이름, parts는 이름을 한 글자씩 읽은 소리다. voice와 parts는 없어도 된다.
이름이 두세 글자이고 쌍자음이 없으면 초성 찾기에, 받침 없는 두 글자이면 글자 합치기에도 나온다.
만든 자료는 tools/source_pack.py로 소스파일에 담는다."""
import json, pathlib, sys
from dex_pack import uri


def pack(folder):
    folder = pathlib.Path(folder)
    d = json.loads((folder / 'family.json').read_text())
    items = [{**a, **{k: uri(folder / a[k]) for k in ('cut', 'voice') if k in a}, **({'parts': [uri(folder / f) for f in a['parts']]} if 'parts' in a else {})} for a in d['items']]
    return dict(kind='calm-play-family', version=1, title=d['title'], items=items)


if __name__ == '__main__':
    out = pathlib.Path(sys.argv[2])
    p = pack(sys.argv[1]); out.write_text(json.dumps(p, ensure_ascii=False, separators=(',', ':')))
    print(out, len(p['items']), '개', out.stat().st_size // 1024, 'KB')
