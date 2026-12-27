"""待つ回（2026-12-27）の試し。鍵もgitもAIも使わない。

打つもの（scripts/blog で）：/usr/bin/python3 tameshi/matsu.py

見ること
- 条件がそろわない定時の回は、何も書かずに 0 で終わり、理由を残す（効くこと）
- 狙いや記事を指定した回・手で動かした回は、今までどおり通る（効きすぎないこと）
- 許認可の線の直し（①）は、待たずに通る
- 数字が取れないときに、古い順へ進まない
- 書きためた記事は、前の新しい記事から3日で、番号の順に、文を変えずに出る（中身の試しは tameshi/takuwae.py）
"""
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
for k in ("FUKKARU_BLOG_TARGET", "FUKKARU_KAKINAOSHI_SLUG", "GITHUB_ACTIONS"):
    os.environ.pop(k, None)
os.environ.setdefault("FUKKARU_REPO", str(Path(__file__).resolve().parents[3]))      # この試しが入っている倉庫を見る（~/fukkaru-landing とは限らない）
os.environ["FUKKARU_STATE"] = tempfile.mkdtemp()      # 試しの記録を、本物の記録（~/fukkaru/blog/_ログ.txt。管制に出る）に混ぜない
import blog as m

HON = {k: getattr(m, k) for k in dir(m)}        # 本物の中身（すげ替えたあと、毎回ここから戻す）
machigai = 0


def mite(na, deta, nozomi):
    global machigai
    if deta == nozomi:
        print("○", na)
    else:
        machigai += 1
        print("✗", na, "\n     出た:", deta, "／ 望み:", nozomi)


def mae(n):
    return (date.today() - timedelta(days=n)).isoformat()


def kiji(slug, title, hi=60):
    return {"slug": slug, "title": title, "publishDate": mae(hi), "updatedDate": mae(hi), "blocks": []}


NERAI_FILE = Path(tempfile.mkdtemp()) / "狙い.txt"
TAMERU = Path(tempfile.mkdtemp())             # 書きためた記事の置き場（はじめは空。本物の置き場は見ない）


def junbi(**kae):
    """毎回、本物に戻してから、要るところだけすげ替える"""
    for k, v in HON.items():
        if not k.startswith("__"):
            setattr(m, k, v)
    m.kiroku_g = []
    m.log = lambda s: m.kiroku_g.append(s)
    m.MATSU = True
    m.TARGETS = NERAI_FILE
    m.TAKUWAE = TAMERU
    m.nerai_kiji_yomu = lambda: {"物置組立:富士市": ["a1"]}
    m.kensaku_kotoba_zenbu = lambda hi=90: []
    for k, v in kae.items():
        setattr(m, k, v)


def nerai(*gyou):
    NERAI_FILE.write_text("# 説明\n" + "\n".join(gyou) + "\n", encoding="utf-8")


def rows(**k):
    return [{"keys": [q.replace("_", " ")], "impressions": n} for q, n in k.items()]


# ── 市の名前（2026-12-27、GPT の指摘：富士宮市・富士見市・富士吉田市の検索が、富士市に数えられていた） ──
junbi()
GAI = ("外壁の高圧洗浄", "富士市", "外壁 高圧洗浄 富士市")
for q, n in (("富士市 外壁 高圧洗浄", 5), ("富士宮市 外壁 高圧洗浄", 0), ("富士見市 外壁 高圧洗浄", 0), ("富士吉田市 外壁 高圧洗浄", 0),
             ("富士 外壁 高圧洗浄", 5), ("外壁 高圧洗浄 富士", 5), ("富士の外壁 高圧洗浄", 5), ("富士外壁 高圧洗浄", 5), ("静岡県富士市 外壁 高圧洗浄", 5),
             ("静岡 富士 外壁 高圧洗浄", 5), ("外壁高圧洗浄富士市", 5), ("富士宮 外壁 高圧洗浄", 0), ("外壁 高圧洗浄 富士見", 0), ("富士川町 外壁 高圧洗浄", 0),
             ("東富士 外壁 高圧洗浄", 0), ("富士山 外壁 高圧洗浄", 0), ("富士河口湖町 外壁 高圧洗浄", 0), ("富士市 富士宮市 外壁 高圧洗浄", 5), ("富士市 外壁", 0)):
    mite("富士市の狙い ← 「%s」は%d回" % (q, n), m.nerai_hyouji(GAI, [{"keys": [q], "impressions": 5}]), n)
for t_, q, n in ((("草刈り", "静岡市", "静岡市 草刈り"), "静岡 草刈り", 5), (("草刈り", "静岡市", "静岡市 草刈り"), "静岡県 草刈り", 0),
                 (("草刈り", "静岡市", "静岡市 草刈り"), "静岡 富士 草刈り", 0), (("草刈り", "静岡市", "静岡市 草刈り"), "静岡市清水区 草刈り", 5),
                 (("草刈り", "清水町", "清水町 草刈り"), "清水区 草刈り", 0), (("草刈り", "清水町", "清水町 草刈り"), "清水 草刈り", 0),
                 (("草刈り", "清水町", "清水町 草刈り"), "清水町 草刈り", 5), (("草刈り", "伊豆市", "伊豆市 草刈り"), "伊豆の国市 草刈り", 0),
                 (("草刈り", "富士宮市", "富士宮市 草刈り"), "富士宮 草刈り", 5), (("草刈り", "富士宮市", "富士宮市 草刈り"), "富士市 草刈り", 0),
                 (("草刈り", "沼津市", "沼津 草刈り"), "草刈り 沼津市", 5), (("草刈り", "沼津市", "沼津 草刈り"), "沼津 草刈り 業者", 5),
                 (("老人ホームの入居の荷物", "富士市", "老人ホーム 入居 荷物"), "老人ホーム 入居 荷物 リスト", 5)):
    mite("%sの狙い ← 「%s」は%d回" % (t_[1], q, n), m.nerai_hyouji(t_, [{"keys": [q], "impressions": 5}]), n)

# ── 狙い.txt の印（◎） ──
junbi()
nerai("物置組立:富士市", "◎草刈り:沼津市:沼津 草刈り", "◎ 家具の移動 : 富士宮市", "#◎消した行:富士市")
mite("印は外して読む（ほかの道具が、印の付いた名前で動かないように）", m.read_targets(),
     [("物置組立", "富士市"), ("草刈り", "沼津市", "沼津 草刈り"), ("家具の移動", "富士宮市")])
mite("印の付いた行だけを拾う（# の行は見ない）", m.nerai_shirushi(), {("草刈り", "沼津市"), ("家具の移動", "富士宮市")})

# ── 10時・16時（新しい記事） ──
FURUI = [kiji("a1", "富士市で物置組立はどこに頼む？", 60)]
nerai("物置組立:富士市", "外壁の高圧洗浄:富士市:外壁 高圧洗浄 富士市", "家具の移動:沼津市:家具 移動 沼津市")

junbi()
r = m.shinki_erabu(FURUI + [kiji("b", "きのうの記事", 1)])
mite("きのう新しい記事が出ている → 待つ", (r[0], r[1]), ("matsu", "新しい記事がきのう出ています（きのうの記事）。出てから3日あけます。書きためた記事は残り0本"))
junbi(kensaku_kotoba_zenbu=lambda hi=90: rows(**{"沼津_家具_移動_業者": 5}))
mite("6日前 → 検索の数字で選ぶ狙いは、まだ待つ", m.shinki_erabu(FURUI + [kiji("b", "x", 6)]),
     ("matsu", "新しい記事が6日前に出ています（x）。検索の数字で選ぶ狙いは、出てから7日あけます。書きためた記事は残り0本"))
junbi(kensaku_kotoba_zenbu=lambda hi=90: rows(**{"沼津_家具_移動_業者": 5}))
mite("7日前 → 間はあいた。実際に検索されている狙いがあれば書く", m.shinki_erabu(FURUI + [kiji("b", "x", 7)]), ("kaku", "家具の移動", "沼津市"))
mite("　そのとき、狙う検索語も渡す", m.NERAI_GO, "家具 移動 沼津市")
junbi(kensaku_kotoba_zenbu=lambda hi=90: rows(**{"沼津_家具_移動": 4}))
mite("検索の表示が4回 → 届かないので待つ", m.shinki_erabu(FURUI)[0:1], ("matsu",))
junbi(kensaku_kotoba_zenbu=lambda hi=90: rows(**{"沼津市_家具_移動": 6, "富士市_外壁_高圧洗浄": 9}))
mite("2つとも検索されていれば、多いほうを書く", m.shinki_erabu(FURUI), ("kaku", "外壁の高圧洗浄", "富士市"))
junbi(kensaku_kotoba_zenbu=lambda hi=90: rows(**{"富士市_家具_移動": 50, "沼津市_家具": 50}))
mite("地域や言葉が欠けた検索は、数えない", m.shinki_erabu(FURUI)[0:1], ("matsu",))
junbi(kensaku_kotoba_zenbu=lambda hi=90: None)
r = m.shinki_erabu(FURUI)
mite("検索の数字が取れない → 書かない（あて推量で書かない）。理由は「取れません」で始まる", (r[0], r[1].startswith(m.TORENAI)), ("matsu", True))
junbi(kensaku_kotoba_zenbu=lambda hi=90: [])
r = m.shinki_erabu(FURUI)
mite("答えが0件 → 「表示が0回」ではなく、取れなかったことにする", (r[0], r[1].startswith(m.TORENAI), "答えが0件" in r[1]), ("matsu", True, True))
junbi(kensaku_kotoba_zenbu=lambda hi=90: rows(**{"富士市_便利屋": 5}))
r = m.shinki_erabu(FURUI)
mite("数字は取れていて、届かないだけ → 条件待ち（「取れません」と言わない）", (r[0], r[1].startswith(m.TORENAI)), ("matsu", False))


def shirase(riyuu):
    """GitHub で動いたときに出す知らせ（待った回と、数字が取れなかった回を分ける）"""
    junbi()
    os.environ["GITHUB_ACTIONS"] = "true"
    try:
        f = io.StringIO()
        with contextlib.redirect_stdout(f):
            m.matsu(riyuu)
        return f.getvalue().split("::")[1]
    finally:
        os.environ.pop("GITHUB_ACTIONS", None)


mite("待った回の知らせの題", shirase("新しい記事がきのう出ています"), "notice title=待つ回")
mite("数字が取れなかった回は、警告にして、題も分ける", shirase(m.TORENAI + "（理由は1つ上の行）"), "warning title=数字が取れない回")

yobareta = []
nerai("物置組立:富士市", "外壁の高圧洗浄:富士市", "◎家具の移動:沼津市:家具 移動 沼津市")
junbi(kensaku_kotoba_zenbu=lambda hi=90: yobareta.append(1))
mite("◎ の付いた狙いは、検索の数字が無くても書く", (m.shinki_erabu(FURUI), yobareta), (("kaku", "家具の移動", "沼津市"), []))
junbi()
mite("◎ が付いていても、2日前なら待つ", m.shinki_erabu(FURUI + [kiji("b", "x", 2)])[0:1], ("matsu",))
mite("◎ は、3日あけば書く", m.shinki_erabu(FURUI + [kiji("b", "x", 3)]), ("kaku", "家具の移動", "沼津市"))
nerai("◎物置組立:富士市")
junbi()
mite("◎ が付いていても、もう記事がある狙いは書かない", m.shinki_erabu(FURUI),
     ("matsu", "新しく書ける狙いがありません（狙い.txt の行は、どれももう記事があります）。書きためた記事は残り0本"))

# ── 書きためた記事 ──
def tame(namae, slug, hi=0, honbun=None, suuji=(), blocks=None, **soto):
    """書きためた記事を1本、試しの置き場へ置く"""
    a = {"_takuwae": dict({"shirabeta": mae(hi), "dedokoro": ["https://example.com/"], "suuji": list(suuji)}, **soto),
         "slug": slug, "title": "ためしの題 %s" % slug, "metaDescription": "ためしの説明 %s" % slug, "keywords": ["x"], "category": "不用品の運搬",
         "blocks": blocks or [{"type": "lead", "text": "はじめの文です。"}, {"type": "h2", "id": "a", "text": "見出し"},
                              {"type": "p", "text": honbun or "ためしの本文です。"}, {"type": "cta", "text": "写真を送ってください"}]
         + [{"type": "p", "text": "ためしの本文の続きです。" * 30} for _ in range(4)]}
    (TAMERU / namae).write_text(json.dumps(a, ensure_ascii=False), encoding="utf-8")


def kara():
    for f in TAMERU.glob("*"):
        f.unlink()


def erabi(done, **kae):
    """選んだものを、短い形で返す"""
    junbi(**kae)
    r = m.shinki_erabu(done)
    return (r[0], r[1][0].name, r[2]) if r[0] == "takuwae" else r


nerai("物置組立:富士市", "家具の移動:沼津市:家具 移動 沼津市")
tame("20-b.json", "tame-b")
tame("10-a.json", "tame-a")
SAN = FURUI + [kiji("b", "x", 3)]
mite("書きためた記事：3日あけば、番号の小さいほうから出す", erabi(SAN), ("takuwae", "10-a.json", 1))
mite("　2日前なら待つ（残りの本数も伝える）", erabi(FURUI + [kiji("b", "x", 2)]),
     ("matsu", "新しい記事が2日前に出ています（x）。出てから3日あけます。書きためた記事は残り2本"))
mite("　日数は設定で変えられる（7日にすれば、週に1本）", erabi(FURUI + [kiji("b", "x", 6)], TAKUWAE_AIDA=7)[0], "matsu")
mite("　7日にしたとき、7日前なら出す", erabi(FURUI + [kiji("b", "x", 7)], TAKUWAE_AIDA=7), ("takuwae", "10-a.json", 1))
mite("　検索の数字は見に行かない（数字が取れない日も出る）",
     erabi(SAN, kensaku_kotoba_zenbu=lambda hi=90: (_ for _ in ()).throw(AssertionError("見に行った"))), ("takuwae", "10-a.json", 1))
nerai("物置組立:富士市", "◎家具の移動:沼津市:家具 移動 沼津市")
mite("　◎ の狙いが先", erabi(SAN), ("kaku", "家具の移動", "沼津市"))
nerai("物置組立:富士市")
mite("　もう公開した住所は飛ばして、次を出す", erabi(SAN + [kiji("tame-a", "ちがう題", 30)]), ("takuwae", "20-b.json", 1))
mite("　　飛ばした理由を、★ で残す", [x for x in m.kiroku_g if "★" in x][:1], ["  ★ 書きためた記事を飛ばしました：tame-a（slug が既存記事と同じです：tame-a）"])
tame("10-a.json", "tame-a", hi=91)
mite("　調べてから91日 → 出さずに、次を出す", erabi(SAN), ("takuwae", "20-b.json", 1))
tame("10-a.json", "tame-a", hi=90)
mite("　90日なら出す", erabi(SAN), ("takuwae", "10-a.json", 1))
tame("10-a.json", "tame-a", honbun="市に払う手数料は1,240円です。" * 9)
mite("　その記事に書いていない金額があれば、出さない", erabi(SAN), ("takuwae", "20-b.json", 1))
tame("10-a.json", "tame-a", honbun="市に払う手数料は1,240円です。" * 9, suuji=["1,240円"])
mite("　原文で確かめた金額として書いてあれば、出す", erabi(SAN), ("takuwae", "10-a.json", 1))
tame("10-a.json", "tame-a", honbun="不用な梱包材の回収、古い家具の引き取りまでまとめてお任せいただけます。", suuji=["1,240円"])
mite("　線を越えた文は、書きためた記事でも止める", erabi(SAN), ("takuwae", "20-b.json", 1))
(TAMERU / "10-a.json").write_text("{こわれた", encoding="utf-8")
(TAMERU / "05-c.json").write_text('{"slug": "x"}', encoding="utf-8")
mite("　読めないファイルがあっても止まらない", erabi(SAN), ("takuwae", "20-b.json", 0))
kara()
tame("10-a.json", "tame-a", hi=200)
r = erabi(FURUI + [kiji("b", "x", 4)])
mite("　出せるものが1本も無い → 待つ。理由に、出せないわけも書く", (r[0], "書きためた記事は1本ありますが、出せません：tame-a（調べてから90日を過ぎました" in r[1]), ("matsu", True))

MICHI = {"/blog/aru/"}
mite("まだ無いページへのリンクは、文字だけにする（ほかは1文字も変えない）",
     m.takuwae_kiji({"_takuwae": {}, "title": "題", "blocks": [{"type": "p", "text": "[ある](/blog/aru/)と[無い](/blog/nai/)と[市](https://example.com/a)"},
                                                             {"type": "faq", "items": [{"q": "q", "a": "[ある](/blog/aru/#x)。[無い](/blog/nai/#x)"}]},
                                                             {"type": "table", "rows": [["[無い](/blog/nai/)", "1"]]}]}, MICHI),
     {"title": "題", "blocks": [{"type": "p", "text": "[ある](/blog/aru/)と無いと[市](https://example.com/a)"},
                               {"type": "faq", "items": [{"q": "q", "a": "[ある](/blog/aru/#x)。無い"}]}, {"type": "table", "rows": [["無い", "1"]]}]})
junbi()
mite("いまあるページ：記事・早見表・片付けのまとめが入っている",
     {"/blog/fuji-gomi-dashikata/", "/blog/katazuke/", "/blog/hikkoshi-unpan/", "/blog/service/", "/blog/fuji-jari-bouzosheet-benriya/"} - m.blog_michi(), set())

DE = {"type": "note", "title": m.DEDOKORO_DAI, "text": "市のページ"}
junbi(kensaku_juni=lambda: None)
mite("13時の書き直しは、出どころを確かめて書いた記事を選ばない",
     [x["art"]["slug"] for x in m.kakinaoshi_kouho([dict(kiji("futsu", "ふつうの記事", 90), blocks=[{"type": "p", "text": "x"}]),
                                                   dict(kiji("tashika", "確かめた記事", 90), blocks=[{"type": "p", "text": "x"}, DE])], {}, set(), None)], ["futsu"])
kara()

nerai("物置組立:富士市")
junbi()
mite("公開日の無い記事・記事が0本でも止まらない", (m.shinki_erabu([{"slug": "x", "title": "y", "blocks": []}])[0], m.shinki_erabu([])[0]), ("matsu", "matsu"))

# ── Google への聞き直し ──
def kiku(*kekka):
    """1回目から順に、この結果が返ってくるとしたら、何回聞いて、どう終わるか"""
    junbi(KIKINAOSHI=0)
    kaisu = []

    class Kotae:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return b'{"rows": [1]}'

    def hiraku(req, timeout=60):
        k = kekka[len(kaisu)]
        kaisu.append(1)
        if k == "ok":
            return Kotae()
        raise (m.urllib.error.HTTPError("u", k, "x", None, None) if isinstance(k, int) else OSError("つながらない"))
    moto, m.urllib.request.urlopen = m.urllib.request.urlopen, hiraku
    try:
        return m._gsc_query("t", {}), len(kaisu)
    except Exception as e:
        return type(e).__name__, len(kaisu)
    finally:
        m.urllib.request.urlopen = moto


mite("つながらない → 聞き直して取れる", kiku("no", "ok"), ([1], 2))
mite("混んでいる（503・429）→ 2回まで聞き直す", kiku(503, 429, "ok"), ([1], 3))
mite("3回とも駄目 → あきらめる（取れなかったと伝わる）", kiku("no", "no", "no"), ("OSError", 3))
mite("鍵のまちがい（403）→ すぐあきらめる", kiku(403), ("HTTPError", 1))

# ── 入口（main）：待つのは定時の回だけ ──
nerai("物置組立:富士市")


def aruku(mode, matsu, env=None, **kae):
    """main() を通して、AIを呼んだか・何を返したかを見る"""
    yonda = []

    def gen(p):
        yonda.append(1)
        raise RuntimeError("試しなので作らない")
    junbi(MODE=mode, KEY="x", GH_PAT="", MATSU=matsu, gen_text=gen, existing=lambda: FURUI + [kiji("b", "きのうの記事", 1)], **kae)
    for k in ("FUKKARU_BLOG_TARGET", "FUKKARU_KAKINAOSHI_SLUG"):
        os.environ.pop(k, None)
    os.environ.update(env or {})
    try:
        r = m.main()
    finally:
        for k in env or {}:
            os.environ.pop(k, None)
    return r, bool(yonda)


mite("定時の10時：待つ回は、AIを呼ばずに 0 で終わる", aruku("dry", True), (0, False))
mite("　理由が記録に残る", any("この回は待ちます：新しい記事がきのう出ています" in x for x in m.kiroku_g), True)
mite("定時でも、狙いを指定した回は通る（AIを呼ぶ）", aruku("dry", True, {"FUKKARU_BLOG_TARGET": "草刈り:富士市"}), (1, True))
mite("手で動かした回（待つ決まりなし）は、今までの選び方に行く",
     aruku("dry", False, nerai_kaburi_yokeru=lambda done: ("owari", 7)), (7, False))

# 書きためた記事が出る回を、入口から終わりまで通す（置き場・記事の置き場・git・PR は、試しのもの）
def aruku_tame(mode):
    kara()
    tame("10-a.json", "tame-a", e="a sofa", riyuu="市のページを原文で確かめた")
    repo = Path(tempfile.mkdtemp())
    for x in ("content/articles", "content/pillar", "public/blog"):
        (repo / x).mkdir(parents=True)
    (repo / "hero.py").write_text("DAI = []\ndef gen_background(t, d):\n    open(%r, 'w').write(t)\n    return False\ndef make_hero(*a):\n    pass\n"
                                  % str(repo / "e.txt"), encoding="utf-8")
    ugoki = []
    junbi(MODE=mode, KEY="x", GH_PAT="x", MATSU=True, REPO=repo, ARTICLES=repo / "content" / "articles", existing=lambda: SAN,
          TAKUWAE=repo / "takuwae", git=lambda *a: ugoki.append(" ".join(a)), merge_pr=lambda n: ugoki.append("merge"),
          open_pr=lambda b, a, title=None, body=None: (ugoki.append("PR：" + (body or "")), ("u", True, 1))[1],
          gen_text=lambda p: (_ for _ in ()).throw(AssertionError("AIを呼んだ")), STATEDIR=Path(tempfile.mkdtemp()),
          nerai_kiji_tasu=lambda *a: ugoki.append("狙いに記録した"))
    TAMERU.joinpath("10-a.json").rename((repo / "takuwae").mkdir() or repo / "takuwae" / "10-a.json")
    moto = json.loads((repo / "takuwae" / "10-a.json").read_text(encoding="utf-8"))
    os.environ.update({"FUKKARU_HEROIMG": str(repo / "hero.py"), "FUKKARU_BLOG_FORCE": "1"})
    try:
        r = m.main()
    finally:
        os.environ.pop("FUKKARU_HEROIMG"), os.environ.pop("FUKKARU_BLOG_FORCE")
    f = repo / "content" / "articles" / "tame-a.json"
    deta = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    return {"終わり": r, "文がそのまま": all(deta.get(k) == moto[k] for k in ("slug", "title", "metaDescription", "keywords", "category", "blocks")),
            "覚え書きは出さない": "_takuwae" not in deta, "公開日": deta.get("publishDate"), "絵の題材": (repo / "e.txt").read_text(encoding="utf-8"),
            "書きためから外れた": not (repo / "takuwae" / "10-a.json").exists(), "git": [x for x in ugoki if "takuwae" in x or x.startswith(("PR", "merge", "狙い"))]}


mite("書きためた記事が出る回（試し運転）：AIを呼ばず、文はそのまま。書きためは残る", aruku_tame("dry"),
     {"終わり": 0, "文がそのまま": True, "覚え書きは出さない": True, "公開日": mae(0), "絵の題材": "a sofa", "書きためから外れた": False, "git": []})
mite("書きためた記事が出る回（本番）：書きためから外し、出どころをPRに残して、マージする", aruku_tame("on"),
     {"終わり": 0, "文がそのまま": True, "覚え書きは出さない": True, "公開日": mae(0), "絵の題材": "a sofa", "書きためから外れた": True,
      "git": ["add -A takuwae/10-a.json", "PR：" + m.takuwae_setsumei({"_takuwae": {"shirabeta": mae(0), "riyuu": "市のページを原文で確かめた",
                                                                                  "dedokoro": ["https://example.com/"]}}), "merge"]})
mite("　終わりの1本 → 残りが少ないと ★ で残す", [x for x in m.kiroku_g if "残り" in x], ["  ・★ 書きためた記事は残り0本"])
mite("　Mac の見張りが数える言葉「✓ 記事ができました」が出る", any("✓ 記事ができました：" in x for x in m.kiroku_g), True)

# ── 13時（書き直し） ──
KOUHO = {"①": [], "②": [], "③": []}


def kouho_uso(done, kiroku, pr, juni):
    aru = {a["slug"] for a in done}
    out = [k for k in KOUHO["①"] if k["art"]["slug"] in aru]
    if juni:
        out += [k for k in KOUHO["②"] if k["art"]["slug"] in aru]
    return out + [k for k in KOUHO["③"] if k["art"]["slug"] in aru]


def k(slug, kubun):
    return {"art": kiji(slug, slug), "kubun": kubun, "midashi": "m", "riyuu": "r"}


def naoshi(hi=None, midoku=(), click=("mukashi",), soudan=("mukashi",), juni=True, **kae):
    def ng(*a):
        raise RuntimeError("取れない")
    junbi(kakinaoshi_kouho=kouho_uso, kakinaoshi_kiroku=lambda: {},
          kakinaoshi_hi=lambda: {} if hi is None else {"mae": date.today() - timedelta(days=hi)},
          kensaku_midoku=(ng if midoku is None else lambda tok, n: list(midoku)),
          kensaku_click_zenkikan=(ng if click is None else lambda tok: {"/blog/%s/" % s for s in click}),
          soudan_kiji=(ng if soudan is None else lambda d=None: {"/blog/%s/" % s for s in soudan}), **kae)
    r = m.naoshi_matsu([kiji(s, s) for s in ("p", "q", "r", "s")], set(), {"tok": "t", "page": {"/blog/x/": {}} if juni is True else {}} if juni is not False else None)
    return [x["art"]["slug"] for x in r[0]], r[1][:10]


KOUHO.update({"①": [k("p", "①")], "②": [k("q", "②")], "③": [k("s", "③")]})
mite("①（許認可の線の直し）は、きのう書き直していても、数字が無くても通す", naoshi(hi=1, juni=False, midoku=range(30)), (["p"], ""))
KOUHO["①"] = []
mite("書き直しが6日前 → 待つ", naoshi(hi=6), ([], "書き直しが6日前に出"))
mite("7日前 → ②を選ぶ", naoshi(hi=7), (["q"], ""))
mite("検索の数字が取れない → 書き直さない（古い順の③へ進まない）", naoshi(hi=7, juni=False), ([], "検索の数字が取れませ"))
mite("検索の数字の答えが0件 → 取れなかったことにする", naoshi(hi=7, juni=0), ([], "検索の数字が取れませ"))
mite("まだ読まれていない書き直しが10本 → 待つ", naoshi(hi=7, midoku=range(10)), ([], "Google がまだ"))
mite("9本 → 通す", naoshi(hi=7, midoku=range(9)), (["q"], ""))
mite("最後に読んだ日が取れない → 待つ", naoshi(hi=7, midoku=None), ([], "検索の数字が取れませ"))
mite("前にクリックのあった記事は選ばない", naoshi(hi=7, click=("q",)), ([], "検索で上がる見込みが"))
mite("前に相談のあった記事も選ばない", naoshi(hi=7, soudan=("q",)), ([], "検索で上がる見込みが"))
mite("クリックが確かめられない → 待つ", naoshi(hi=7, click=None), ([], "検索の数字が取れませ"))
mite("相談が確かめられない → 待つ", naoshi(hi=7, soudan=None), ([], "検索の数字が取れませ"))
mite("クリックのあった記事が0本と返ってきた → 守る記事が分からないので、書き直さない", naoshi(hi=7, click=()), ([], "検索の数字が取れませ"))
mite("相談のあった記事が0本と返ってきた → 同じ", naoshi(hi=7, soudan=()), ([], "検索の数字が取れませ"))
KOUHO["②"] = []
mite("②が無ければ待つ（③へ進まない）", naoshi(hi=7), ([], "検索で上がる見込みが"))
KOUHO["②"] = [k("q", "②"), k("r", "②")]
mite("候補が2本あれば、順番のまま渡す", naoshi(hi=7), (["q", "r"], ""))


def aruku13(matsu, env=None):
    kaita = []
    junbi(MODE="kakinaoshi-dry", KEY="x", GH_PAT="", MATSU=matsu, existing=lambda: [kiji(s, s) for s in ("p", "q", "r", "s")],
          kakinaoshi_kouho=kouho_uso, kakinaoshi_kiroku=lambda: {}, kensaku_juni=lambda: {"tok": "t", "page": {"/blog/x/": {}}},
          kakinaoshi_hi=lambda: {"mae": date.today()}, kakinaoshi_kaku=lambda s, d: kaita.append(s["art"]["slug"]))
    os.environ.update(env or {})
    try:
        r = m.main()
    finally:
        for x in env or {}:
            os.environ.pop(x, None)
    return r, kaita


mite("定時の13時：今日もう書き直していれば、AIを呼ばずに 0 で終わる", aruku13(True), (0, []))
mite("定時でも、記事を指定した回は通る", aruku13(True, {"FUKKARU_KAKINAOSHI_SLUG": "s"}), (1, ["s"]))
mite("手で動かした回（待つ決まりなし）は、今までどおり2本まで試す", aruku13(False), (1, ["q", "r"]))

# ── 書き直しが本番に入った日・住所のそろえ方 ──
junbi()
hi = m.kakinaoshi_hi()
mite("書き直しの日付は、記録のある記事の全部にある", set(m.kakinaoshi_kiroku()) - set(hi), set())
mite("　本番に入った日は、PRを作った日より前にならない", [s for s, x in m.kakinaoshi_kiroku().items() if hi[s] < m._hi(x)], [])
mite("住所は、終わりの / と ?# をそろえて比べる",
     [m._michi(x) for x in ("https://fukkaru.creo-sumai.jp/blog/a", "/blog/a/", "/blog/a/?x=1#b")], ["/blog/a/"] * 3)

# ── GitHub の知らせ（見張りが読む） ──
junbi()
f = io.StringIO()
os.environ["GITHUB_ACTIONS"] = "true"
with contextlib.redirect_stdout(f):
    r = m.matsu("1行目\n2行目")
os.environ.pop("GITHUB_ACTIONS")
mite("待つ理由は、1行の知らせとして出る（改行で切れない）", (r, f.getvalue()), (0, "::notice title=待つ回::1行目 2行目\n"))

# ── blog.yml：定時の回だけに付いているか ──
yml = (Path(__file__).resolve().parents[3] / ".github" / "workflows" / "blog.yml").read_text(encoding="utf-8")
gyou = [x.strip() for x in yml.splitlines() if x.strip().startswith("FUKKARU_BLOG_MATSU:")]
mite("blog.yml は、定時の回（か、試しで選んだ回）だけに待つ決まりを付けている", gyou,
     ["FUKKARU_BLOG_MATSU: ${{ (github.event_name == 'schedule' || inputs.matsu) && '1' || '0' }}"])
aida = re.findall(r"(?m)^ +FUKKARU_TAKUWAE_AIDA: '(\d+)'$", yml)
mite("blog.yml に、書きためた記事を何日あけて出すかが1つだけ書いてある（1〜14日）", len(aida) == 1 and 1 <= int(aida[0]) <= 14, True)
for v, nozomi in (("3", 3), ("7", 7), ("", 3), ("3日", 3), (" 5 ", 5), ("0", 1), ("なし", 3)):
    r = subprocess.run([sys.executable, "-c", "import blog; print(blog.TAKUWAE_AIDA)"], capture_output=True, text=True,
                       cwd=str(Path(__file__).resolve().parents[1]), env=dict(os.environ, FUKKARU_TAKUWAE_AIDA=v))
    mite("　設定が「%s」のとき、%d日あける" % (v, nozomi), r.stdout.strip().splitlines()[-1:], [str(nozomi)])

print("\nちがったもの 合計:", machigai)
sys.exit(1 if machigai else 0)
