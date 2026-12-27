#!/usr/bin/env python3
"""公開中の記事・柱で、仕事に付いた額が料金表（components/Services.tsx）と合わない文を出す（読むだけ・鍵もgitも使わない）。

使い方：FUKKARU_REPO=<倉庫> /usr/bin/python3 tameshi/gaku.py
料金を変えたとき・記事の額をまとめて確かめたいときに。判定は blog.py の gaku_naosu と同じ（別に持たない）。
"""
import copy
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import blog as m


def moji(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, list):
        for y in x:
            yield from moji(y)
    elif isinstance(x, dict):
        for y in x.values():
            yield from moji(y)


n = 0
FILES = sorted(glob.glob(str(m.REPO / 'content' / 'articles' / '*.json')) + glob.glob(str(m.REPO / 'content' / 'pillar' / '*.json')))
for f in FILES:
    a = json.load(open(f, encoding='utf-8'))
    for t in moji(a):
        for b in re.split(r'(?<=[。！？\n])', t):
            if m.gaku_naosu(b) != b:
                n += 1
                print('✗', os.path.basename(f)[:-5], '｜', b.strip()[:200], '\n    → 料金表では：', m.gaku_naosu(b).strip()[:200])
    for b in a.get('blocks') or []:
        c = copy.deepcopy(b)
        m.gaku_hyou_naosu([c])
        if c != b:
            n += 1
            print('✗', os.path.basename(f)[:-5], '｜表：', [r for r, q in zip(b['rows'], c['rows']) if r != q])
print('見た記事 %d 本／料金表と合わない所 %d' % (len(FILES), n))
sys.exit(1 if n else 0)
