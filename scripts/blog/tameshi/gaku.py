#!/usr/bin/env python3
"""公開中の記事・柱で、仕事に付いた額が料金表（components/Services.tsx）と合わない文を出す（読むだけ・鍵もgitも使わない）。

使い方：FUKKARU_REPO=<倉庫> /usr/bin/python3 tameshi/gaku.py
料金を変えたとき・記事の額をまとめて確かめたいときに。判定は blog.py の gaku_naosu と同じ（別に持たない）。

--hiroku を付けると、そのあとに「1つの額の前に、額のちがう仕事が並んでいる文」を広く出す（例：引越しと、家具1点の運搬を、まとめて 15,000円〜）。
機械では決められない文と空振りも混ざるので、**数えるだけで ✗ にしない。1文ずつ読む。**
2026-12-27、GPT の指摘をこの探し方で追ったら、はじめ6本に見えたものが13本あった（段落だけでなく、題名・説明文・表・質問と答えまで見る）。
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
if '--hiroku' in sys.argv:
    # 仕事の言葉 → 料金表の題。額は料金表から読む（ここに額を書かない）。2つの題を並べたものは、どちらの額でもよい
    HYOU = m._gaku_hyou()
    SHIGOTO = [(r'(?:家具|ベッド|デスク|机|棚|ソファ)[^。、｜]{0,8}?の?組み?立て?', ['家具・デスクの組み立て']), (r'家具[^。、｜]{0,3}?の?移動|模様替え', ['家具の移動・模様替え', '家具・デスクの組み立て']),
               (r'(?:家具|家電|冷蔵庫|洗濯機|ベッド)[^。、｜]{0,6}?の?(?:運搬|輸送|配送)', ['家具・家電の運搬']),
               (r'(?:軽|単身の?|お)?引っ?越し(?!の?(?:前|とき|際|手伝い|後|先|元|業者|シーズン|作業))', ['軽引越し']),
               (r'物置[^。、｜]{0,8}?の?(?:設置|解体|移設|移動|組み?立て?)', ['物置の設置・解体']), (r'アンカー', ['物置のアンカー固定']), (r'草むしり|草取り', ['草むしり（手作業）']),
               (r'不用品[^。、｜]{0,3}?の?(?:運搬|運び出し)', ['不用品の運搬・まだ使えるものの引き取り'])]
    AU = [(re.compile(r), {HYOU[d] for d in dai if d in HYOU}) for r, dai in SHIGOTO]
    YEN = re.compile(r'(?<![\d,])(\d{1,3}(?:,\d{3})+)円')
    RYOKIN = set(HYOU.values())

    def katamari(a):
        """題名・説明文・段落・表の行・質問と答えの単位"""
        yield a.get('title', '')
        yield a.get('metaDescription', '')
        for b in a.get('blocks') or []:
            for r in b.get('rows') or []:
                yield '｜'.join(map(str, r))
            for x in b.get('items') or []:
                yield x if isinstance(x, str) else 'Q %s A %s' % (x.get('q', ''), x.get('a', ''))
            yield ' '.join(str(b.get(k) or '') for k in ('title', 'heading', 'text', 'sub'))
    k = 0
    for f in FILES:
        a = json.load(open(f, encoding='utf-8'))
        for t in katamari(a):
            for b in re.split(r'(?<=[。！？\n])', t):
                mae = 0
                for y in YEN.finditer(b):
                    c, mae = b[mae:y.start()], y.end()
                    chigau = [r.pattern[:14] for r, g in AU if g and r.search(c) and y.group(1) not in g]
                    if chigau and y.group(1) in RYOKIN:
                        k += 1
                        print('・', os.path.basename(f)[:-5], '｜', y.group(0), '←', b.strip()[:180])
    print('読んで確かめる文 %d（✗ ではありません）' % k)
sys.exit(1 if n else 0)
