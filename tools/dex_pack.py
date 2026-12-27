#!/usr/bin/env python3
"""'내 도감'에 넣을 파일을 만든다. 만든 파일과 재료는 이 저장소에 넣지 않는다.
사용법: python3 tools/dex_pack.py 재료폴더 나올파일.json
재료폴더/dex.json: {"title": "우리 집 도감", "groups": [{"id": "a", "label": "동물"}],
  "items": [{"name": "토끼", "about": "귀가 길어. 깡충깡충 뛰어.", "group": "a", "picture": "토끼.jpg", "voice": "토끼.mp3", "aboutVoice": "토끼_설명.mp3"}]}
name과 picture 말고는 없어도 된다. 그림은 jpg, png, webp, 소리는 mp3."""
import base64, json, pathlib, sys

TYPES = {'.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.mp3': 'audio/mpeg'}


def uri(path): return f'data:{TYPES[path.suffix.lower()]};base64,' + base64.b64encode(path.read_bytes()).decode()


def pack(folder):
    folder = pathlib.Path(folder)
    d = json.loads((folder / 'dex.json').read_text())
    items = [{**a, **{k: uri(folder / a[k]) for k in ('picture', 'voice', 'aboutVoice') if k in a}} for a in d['items']]
    return dict(kind='calm-play-dex', version=1, title=d['title'], groups=d.get('groups', []), items=items)


if __name__ == '__main__':
    out = pathlib.Path(sys.argv[2])
    p = pack(sys.argv[1]); out.write_text(json.dumps(p, ensure_ascii=False, separators=(',', ':')))
    print(out, len(p['items']), '개', out.stat().st_size // 1024, 'KB')
