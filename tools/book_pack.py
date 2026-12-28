#!/usr/bin/env python3
"""'색칠하기'에 넣을 그림책 자료를 만든다. 만든 파일과 재료는 이 저장소에 넣지 않는다.
사용법: python3 tools/book_pack.py 재료폴더 나올파일.json
재료폴더/book.json: {"title": "우리 그림책", "items": [{"name": "토끼", "w": 500, "h": 640, "line": "M0 0L9 9Z", "edge": "M0 0L500 0L500 640Z", "place": "snow",
  "paint": "토끼.webp", "voice": {"start": "토끼_시작.mp3", "done": "토끼_끝.mp3"}}]}
line은 검은 선(짝홀 채우기), edge는 다 칠한 뒤 오려 낼 바깥 모양이고 둘 다 M, L, C, Z만 쓴 SVG 길이다. w와 h는 길의 좌표 크기, paint는 선 아래에 깔 색 그림,
place는 다 칠한 뒤 놀러 갈 곳(snow 눈밭, sea 바다)이다. voice는 칠하기 시작할 때와 다 칠했을 때 하는 말이고 없어도 된다."""
import json, pathlib, sys
from dex_pack import uri


def pack(folder):
    folder = pathlib.Path(folder)
    d = json.loads((folder / 'book.json').read_text())
    items = [{**b, 'paint': uri(folder / b['paint']), **({'voice': {k: uri(folder / v) for k, v in b['voice'].items()}} if 'voice' in b else {})} for b in d['items']]
    return dict(kind='calm-play-book', version=1, title=d['title'], items=items)


if __name__ == '__main__':
    out = pathlib.Path(sys.argv[2])
    p = pack(sys.argv[1]); out.write_text(json.dumps(p, ensure_ascii=False, separators=(',', ':')))
    print(out, len(p['items']), '장', out.stat().st_size // 1024, 'KB')
