#!/usr/bin/env python3
"""아이패드에 따로 넣는 자료들을 '소스파일' 하나로 묶는다. 만든 파일과 재료는 이 저장소에 넣지 않는다.
사용법: python3 tools/source_pack.py 나올파일.json 자료.json [자료.json ...]
자료는 dex_pack.py, numbers_pack.py 등이 만든 파일이다. 소스파일을 주면 그 안의 자료를 꺼내 쓴다.
같은 종류가 여럿이면 뒤에 적은 것이 남으므로, 전에 만든 소스파일에 새 자료만 덧붙여 갈아 끼울 수 있다."""
import json, pathlib, sys

KIND = 'calm-play-source'


def pack(datas):
    parts = {}
    for d in datas:
        for p in d['parts'] if d.get('kind') == KIND else [d]:
            if not str(p.get('kind', '')).startswith('calm-play-'): raise SystemExit('앱에 넣는 자료가 아닙니다')
            parts[p['kind']] = p
    return dict(kind=KIND, version=1, parts=list(parts.values()))


if __name__ == '__main__':
    if len(sys.argv) < 3: raise SystemExit(__doc__)
    out = pathlib.Path(sys.argv[1])
    p = pack([json.loads(pathlib.Path(f).read_text()) for f in sys.argv[2:]])
    out.write_text(json.dumps(p, ensure_ascii=False, separators=(',', ':')))
    print(out, ', '.join(f"{a.get('title', a['kind'])} {len(a.get('items', []))}" for a in p['parts']), out.stat().st_size // 1024, 'KB')
