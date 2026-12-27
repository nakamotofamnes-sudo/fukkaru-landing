"""書きためた記事（scripts/blog/takuwae/）の試し。鍵もgitもAIも使わない。

打つもの（scripts/blog で）：/usr/bin/python3 tameshi/takuwae.py

記事を足したら・直したら、必ず走らせる。**ここで落ちる記事は、出す日になってから飛ばされる。**
見ること
- 出す日の弁（check）を、いちばん厳しい形で通る（題名・説明文の型かぶり・許認可・他社の名前・使ってよい部品）
- 金額・人数などの数は、料金表にあるか、その記事に「原文で確かめた数」として書いてあるものだけ
- 機械の直し（seikei）を当てても、文が変わらない（＝決まりに合わない言い方が残っていない）
- 出どころの注記と、確かめた日がある。サイトの中のリンクは、相手がある（書きためどうしは、先に出るものへだけ）
- 書きためどうし・もうある記事と、住所や題名の型がかぶらない
"""
import copy
import json
import os
import re
import sys
import tempfile
from datetime import date
from pathlib import Path
sys.dont_write_bytecode = True
KOKO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOKO))
os.environ.setdefault("FUKKARU_REPO", str(KOKO.parents[1]))
os.environ["FUKKARU_STATE"] = tempfile.mkdtemp()
import blog as m
m.log = lambda s: None
machigai = 0


def dame(slug, *x):
    global machigai
    machigai += 1
    print("✗", slug, *x)


def moji(a):
    """記事の中の文字を全部（表・箇条書き・質問と答えまで）"""
    if isinstance(a, str):
        return [a]
    if isinstance(a, dict):
        return [y for v in a.values() for y in moji(v)]
    return [y for v in a for y in moji(v)] if isinstance(a, list) else []


def hiraku(a):
    """段落の分け方だけがちがうときに、同じと見るための形（字だけをつなげる）"""
    naka = [{k: v for k, v in b.items() if k not in ("type", "id")} for b in a.get("blocks") or []]
    return re.sub(r"\s+", "", "".join(moji(naka))) + "|" + a["title"] + "|" + a["metaDescription"]


done = m.existing()
michi = m.blog_michi()
files = sorted(m.TAKUWAE.glob("*.json"))
yomeru = m.takuwae_ichiran()
if len(files) != len(yomeru):
    dame("読めないファイルがあります", [f.name for f in files if f not in [x[0] for x in yomeru]])
dashita = []
for f, d in yomeru:
    s, t = str(d.get("slug")), d["_takuwae"]
    mae = machigai
    if not re.fullmatch(r"\d{2,3}-%s\.json" % re.escape(s), f.name):
        dame(s, "ファイル名は「番号-住所.json」にする：", f.name)
    a = m.takuwae_kiji(d, michi | {"/blog/%s/" % x["slug"] for x in dashita})
    # 1. 弁。長さと h3 は、AIに書かせるときの決まりなので、終わりの回の基準（1,000字）で見る
    ng = [x for x in m.check(copy.deepcopy(a), done + dashita, 1, 4, yurusu=t.get("suuji") or []) if "h3 ブロック" not in x and "本文が短すぎます" not in x]
    ng += [x for x in m.check(copy.deepcopy(a), done + dashita, m.ATTEMPTS, m.ATTEMPTS, yurusu=t.get("suuji") or []) if x not in ng]
    for x in ng:
        dame(s, "弁：", x)
    # 2. 使っていない「通してよい数」を残さない（ほかの記事に写したときに、弁がゆるむ）
    zen = "".join(moji({k: v for k, v in a.items()}))
    for x in t.get("suuji") or []:
        if x not in zen:
            dame(s, "通してよい数に書いてあるが、記事に無い：", x)
    # 3. 機械の直しで、文が変わらないか
    b = copy.deepcopy(a)
    m.seikei(b)
    for g in (m.kaishu_naosu, m.line_kingaku_nuku, m.kakko_naosu):
        g(b)
    if hiraku(a) != hiraku(b):
        x, y = hiraku(a), hiraku(b)
        i = next((i for i in range(min(len(x), len(y))) if x[i] != y[i]), min(len(x), len(y)))
        dame(s, "機械の直しで文が変わる：「%s」→「%s」" % (x[max(0, i - 20):i + 50], y[max(0, i - 20):i + 50]))
    # 4. 出どころ
    if not m.dedokoro_kiji(a):
        dame(s, "終わりに「%s」の注記がありません" % m.DEDOKORO_DAI)
    hi = m._hi(t.get("shirabeta"))
    if not hi or hi > date.today():
        dame(s, "調べた日が変です：", t.get("shirabeta"))
    elif "%d年%d月%d日に確認" % (hi.year, hi.month, hi.day) not in zen:
        dame(s, "注記に、調べた日（%s）が書かれていません" % hi)
    soto = set(re.findall(r"\]\((https?://[^)\s]+)\)", zen))
    if not soto or set(t.get("dedokoro") or []) != soto:
        dame(s, "出どころの一覧と、記事の中のリンクがちがいます：", sorted(soto ^ set(t.get("dedokoro") or []))[:3])
    if not str(t.get("e") or "").isascii() or "no people" not in str(t.get("e")):
        dame(s, "絵の題材（e）は、英語で、人が出ない形にする")
    # 5. サイトの中のリンク
    for x in re.findall(r"\]\((/[^)\s]*)\)", "".join(moji({k: v for k, v in d.items() if k != "_takuwae"}))):
        if x.split("#")[0] not in michi | {"/blog/%s/" % y["slug"] for y in dashita}:
            dame(s, "リンクの相手がありません（あとから出る記事へのリンクは、出すときに文字だけになります）：", x)
    # 6. 題名に金額・一覧で切れる長さ
    if not 20 <= len(d["title"]) <= 45:
        dame(s, "題名は20〜45字：%d字" % len(d["title"]))
    if not 80 <= len(d["metaDescription"]) <= 130:
        dame(s, "説明文は80〜130字：%d字" % len(d["metaDescription"]))
    dashita.append(a)
    if machigai == mae:
        print("○ %s（%d字・%s）" % (s, sum(len(b.get("text") or "") for b in a["blocks"]), d["title"]))
print("\n書きためた記事 %d 本／ちがったもの 合計: %d" % (len(yomeru), machigai))
sys.exit(1 if machigai else 0)
