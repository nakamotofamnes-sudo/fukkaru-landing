"""同じ狙いを二度書かない（2026-12-19）の試し。鍵もgitもAIも使わない。

打つもの（scripts/blog で）：/usr/bin/python3 tameshi/nerai_kaburi.py

見ること
- もう記事がある狙いは、新しく書かずに書き直しへ回る（効くこと）
- まだ記事の無い狙いは、今までどおり新しく書く（効きすぎないこと）
- 書き直せる記事が無い狙いは飛ばして、次の狙いへ進む
- 書き直しが通らなければ、次の狙いへ。上限（NERAI_SAGASU）を超えたら止まる
- 狙いの位置：新しく書くときはその狙い、書き直せたときは次の狙いを指す
- いまの狙い.txt と記録で、12/19 10時の狙い（アパート共用部）が書き直しに回る
"""
import os
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
os.environ["FUKKARU_STATE"] = tempfile.mkdtemp()      # 試しの記録を、本物の記録（~/fukkaru/blog/_ログ.txt。管制に出る）に混ぜない
import blog as m

machigai = 0


def mite(na, deta, nozomi):
    global machigai
    if deta == nozomi:
        print("○", na)
    else:
        machigai += 1
        print("✗", na, "\n     出た:", deta, "／ 望み:", nozomi)


def kiji(slug, title):
    return {"slug": slug, "title": title, "publishDate": "2026-09-01", "updatedDate": "2026-09-01", "blocks": []}


DONE = [
    kiji("a1", "富士市で物置組立はどこに頼む？"),
    kiji("a2", "富士市で物置組立、頼む前に決めること"),
    kiji("b1", "富士市のアパート共用部、大家さんが自分でやる？頼む？手間と費用の比較"),
    kiji("c1", "沼津市で家具組立、失敗しないコツ"),
]
KIROKU = {"物置組立:富士市": ["a1", "a2", "kieta"], "家具組立:沼津市": ["c1"]}

# ── nerai_aru_kiji ──
mite("記録のある狙いは、その記事（消えた記事は数えない）",
     [a["slug"] for a in m.nerai_aru_kiji("物置組立", "富士市", DONE, KIROKU)], ["a1", "a2"])
mite("記録の無い狙いでも、題名がほぼ同じ記事があれば、ある",
     [a["slug"] for a in m.nerai_aru_kiji("アパート共用部、大家さんが自分でやるか頼むか（手間と費用）", "富士市", DONE, KIROKU)], ["b1"])
mite("記録の無い狙い・似た記事なし → 無い（新しく書く）",
     m.nerai_aru_kiji("物置のアンカー固定（台風の前に）", "富士市", DONE, KIROKU), [])
mite("短い言葉は似かたで見ない（家具組立は何にでも似る）",
     m.nerai_aru_kiji("家具組立", "富士市", DONE, KIROKU), [])
mite("地域がちがえば別の狙い",
     m.nerai_aru_kiji("アパート共用部、大家さんが自分でやるか頼むか（手間と費用）", "沼津市", DONE, KIROKU), [])


# ── nerai_kaburi_yokeru（道具をすげ替えて試す）──
class Yobi:
    pass


def junbi(targets, cursor, kouho_nashi=(), kaku_dame=()):
    y = Yobi()
    y.dasu = []
    tmp = Path(tempfile.mkdtemp())
    m.CURSOR = tmp / "ichi.txt"
    m.CURSOR.write_text("%d\n" % cursor, encoding="utf-8")
    m.MODE = "on"
    m.GH_PAT = "x"
    m.read_targets = lambda: targets
    m.nerai_kiji_yomu = lambda: KIROKU
    m.kakinaoshi_pr_kiji = lambda: set()
    m.kensaku_juni = lambda: None
    m.kakinaoshi_kiroku = lambda: {}
    m.log = lambda s: None
    m.kakinaoshi_kouho = lambda aru, k, p, j: [
        {"art": a, "kubun": "③", "midashi": "古い順", "riyuu": "古い"} for a in aru if a["slug"] not in kouho_nashi]
    m.kakinaoshi_kaku = lambda s, d: None if s["art"]["slug"] in kaku_dame else (s["art"], s["art"], 0, 1)

    def dasu(art, mae, sentaku, naoshita, kaisu, dry, soeru=()):
        y.dasu.append((art["slug"], sentaku["kubun"], dry, tuple(Path(p).name for p in soeru)))
        return 0
    m.kakinaoshi_dasu = dasu
    return y


T = [("物置組立", "富士市"), ("物置のアンカー固定", "富士市", "物置 アンカー 富士市"), ("家具組立", "沼津市")]

y = junbi(T, 1)
mite("まだ記事の無い狙い → 新しく書く・位置はその狙い", (m.nerai_kaburi_yokeru(DONE), m.CURSOR.read_text().strip(), m.NERAI_GO, y.dasu),
     (("kaku", "物置のアンカー固定", "富士市"), "1", "物置 アンカー 富士市", []))

y = junbi(T, 0)
r = m.nerai_kaburi_yokeru(DONE)
mite("もう記事がある狙い → 書き直し・位置は次の狙い・位置と記録も一緒に残す",
     (r, m.CURSOR.read_text().strip(), y.dasu), (("owari", 0), "1", [("a1", "狙い・③", False, ("ichi.txt", "_ログ.txt"))]))

y = junbi(T, 0, kouho_nashi=("a1", "a2"))
mite("書き直せる記事が無い狙いは飛ばして、次の（記事の無い）狙いを新しく書く",
     (m.nerai_kaburi_yokeru(DONE), m.CURSOR.read_text().strip(), y.dasu), (("kaku", "物置のアンカー固定", "富士市"), "1", []))

y = junbi([("物置組立", "富士市"), ("家具組立", "沼津市")], 0, kaku_dame=("a1",))
mite("1本目が通らなければ、同じ狙いの2本目を書き直す（13時と同じく2本まで）",
     (m.nerai_kaburi_yokeru(DONE), m.CURSOR.read_text().strip(), [d[0] for d in y.dasu]), (("owari", 0), "1", ["a2"]))

y = junbi([("物置組立", "富士市"), ("家具組立", "沼津市")], 0, kaku_dame=("a1", "a2"))
mite("その狙いの2本とも通らなければ、次の狙いを書き直す",
     (m.nerai_kaburi_yokeru(DONE), m.CURSOR.read_text().strip(), [d[0] for d in y.dasu]), (("owari", 0), "0", ["c1"]))
# 位置 0 → 2本目(1)を書き直せたので、次は (1+1)%2 = 0

y = junbi([("物置組立", "富士市"), ("家具組立", "沼津市")] * 3, 0, kaku_dame=("a1", "a2", "c1"))
mite("上限の数だけ試して通らなければ、止まる（AIを呼びすぎない）",
     (m.nerai_kaburi_yokeru(DONE), y.dasu), (("owari", 1), []))

y = junbi([("物置組立", "富士市")], 0, kouho_nashi=("a1", "a2"))
mite("新しく書ける狙いも、書き直せる記事も無ければ、何もせず ✗ で終わる（黙って終わらない）",
     (m.nerai_kaburi_yokeru(DONE), y.dasu), (("owari", 1), []))

m.MODE = "dry"
y = junbi(T, 0)
m.MODE = "dry"
r = m.nerai_kaburi_yokeru(DONE)
mite("試し運転では、位置を動かさず、gitに触らない形で書き直す",
     (r, m.CURSOR.read_text().strip(), [d[2] for d in y.dasu]), (("owari", 0), "0", [True]))

# ── いまの狙い.txt と記録 ──
import importlib
importlib.reload(m)
kiroku = m.nerai_kiji_yomu()
done = m.existing()
mite("12/19 10時の狙い（アパートの草刈り・共用部）は、もう記事があるので書き直しに回る",
     bool(m.nerai_aru_kiji("アパートの草刈り・共用部の掃除を、大家さんが自分でやるか頼むか（手間と費用の比べ方）", "富士市", done, kiroku)), True)
nashi = [t for t in m.read_targets() if not m.nerai_aru_kiji(t[0], t[1], done, kiroku)]
print("  （いまの狙い %d 行のうち、まだ記事の無い狙い：%d 行%s）"
      % (len(m.read_targets()), len(nashi), "".join("\n     ・%s × %s" % (t[0], t[1]) for t in nashi)))
kieta = sorted({s for v in kiroku.values() for s in v} - {a["slug"] for a in done})
mite("記録の記事は、全部いまもある", kieta, [])

print("\nちがったもの 合計:", machigai)
sys.exit(1 if machigai else 0)
