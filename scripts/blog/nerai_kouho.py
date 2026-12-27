"""狙いの候補を、検索の数字から拾う（2026-12-19 中元さん「その形で直して下さい」）。

**記事を書く道具は、もう記事がある狙いを新しく書かない**（同じ問いの記事が並ばないように）。
2026-12-27 からは、記事の無い狙いでも、頭に ◎ があるか、実際に検索されている言葉のときだけ書く（blog.py の「待つ回」）。
この道具は、実際に検索された言葉のうち、**答えている記事が無いもの**を並べる。
**狙い.txt に足すかどうかは、中元さんが決める**（ここでは足さない。許認可の線にかかる言葉もあるため）。

打つもの（scripts/blog で）：
    /usr/bin/python3 nerai_kouho.py                 # 直近90日。~/Desktop/フッ軽SNS/狙いの候補.md に書く
    /usr/bin/python3 nerai_kouho.py --hi 28 --out -  # 直近28日。画面に出す

「答えている記事が無い」の決め方（どれか1つ）
- その言葉で出たページが、記事ではない（トップ・料金・自己紹介など）
- 記事は出ているが、いちばん良い順位でも20位より下
かつ、記事の題名に、その言葉（地名・空白を外したもの）の8割以上の文字の並びが入っている記事が無い。
社名で調べた言葉・表示の少ない言葉（既定は90日で10回未満）は並べない。
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import urllib.parse
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blog as m

# ごみ・回収・処分の言葉。フッ軽が自分で集める・処分すると書けない（CLAUDE.md の3）。狙いにするなら書き方を決めてから
_GOMI = re.compile(r"回収|処分|廃棄|捨て|ゴミ|ごみ|粗大|引き取り|引取|買取|買い取")
_SUBSC = re.compile(r"subsc|サブスク|manetaim", re.I)
SUKOSHI_JUNI = 20.0     # これより上（数字が小さい）に記事が出ていれば、答えていると見る
NITA = 0.8


def _kata(s: str) -> str:
    s = re.sub("|".join(map(re.escape, m.AREAS + ["静岡県", "静岡"])), "", s or "")
    return re.sub(r"[\s　・、。！？?!「」【】｜|/〜~のをにへとがはでやもか]", "", s)


def _bi(s: str) -> set[str]:
    return {s[i:i + 2] for i in range(len(s) - 1)}


CHIIKI = sorted(m.CHIMEI, key=len, reverse=True)       # 長い名前から見る（「富士宮」を「富士」と読まない）
_YOSO = re.compile(r"[一-龥ぁ-んァ-ヶ]{1,5}[市町村](?=[\s　]|$)")


def _service(q: str) -> str:
    """見本の1行のサービスの欄：言葉から地名と空白だけ外す（助詞は外さない。「なんでも屋」が「なん屋」になる）"""
    s = re.sub("|".join(map(re.escape, sorted(CHIIKI + ["静岡県"], key=len, reverse=True))), "", q)
    s = re.sub("|".join(re.escape(c[:-1]) for c in CHIIKI if len(c) > 2), "", s)
    return re.sub(r"[\s　]+", " ", s).strip()


def _yoso(q: str) -> bool:
    """一覧に無い、よその市・町の言葉か（富士見市・富士吉田市など。フッ軽の狙いの候補にしない）"""
    return bool(_YOSO.search(re.sub("|".join(map(re.escape, CHIIKI)), "", q)))


def _chiiki(q: str) -> str:
    """見本の1行の市の欄。言葉に市の名前が無ければ、富士市"""
    for a in CHIIKI:
        if m.chimei_aru(a, q):
            return a
    for a in CHIIKI:                  # 「富士宮草刈り」のように、空白なしで続く形（長い名前から見る）
        if a.endswith("市") and a[:-1] in q and "静岡県" not in q:
            return a
    return "富士市"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hi", type=int, default=90, help="何日ぶん見るか")
    ap.add_argument("--min", type=int, default=10, help="この表示回数より少ない言葉は並べない")
    ap.add_argument("--out", default=str(Path.home() / "Desktop" / "フッ軽SNS" / "狙いの候補.md"))
    a = ap.parse_args()
    m.log = lambda s: print(s, file=sys.stderr)

    kagi = m._gsc_kagi()
    if not kagi:
        print("✗ 検索の数字の鍵がありません（~/.fukkaru/analytics-sa.json か GSC_SA_JSON）", file=sys.stderr)
        return 1
    tok = m._gsc_token(kagi)
    end = date.today() - timedelta(days=3)
    start = end - timedelta(days=a.hi - 1)
    rows = m._gsc_query(tok, {"startDate": start.isoformat(), "endDate": end.isoformat(),
                              "dimensions": ["query", "page"], "rowLimit": 25000})

    kotoba: dict[str, dict] = {}
    for r in rows:
        q, page = r["keys"][0], urllib.parse.urlparse(r["keys"][1]).path
        if m._KAISHA_MEI.search(q) or _SUBSC.search(q):
            continue
        k = kotoba.setdefault(q, {"hyoji": 0, "click": 0, "kiji_juni": None, "pages": {}})
        k["hyoji"] += int(r.get("impressions", 0))
        k["click"] += int(r.get("clicks", 0))
        juni = float(r.get("position", 0))
        k["pages"][page] = min(juni, k["pages"].get(page, 999))
        if page.startswith("/blog/") and page != "/blog/":
            k["kiji_juni"] = juni if k["kiji_juni"] is None else min(k["kiji_juni"], juni)

    done = m.existing()
    daimei = [(_bi(_kata(str(x.get("title", "")))), x) for x in done]
    nerai = {_kata(t[0]) for t in m.read_targets()}

    kouho = []
    for q, k in kotoba.items():
        if k["hyoji"] < a.min:
            continue
        if k["kiji_juni"] is not None and k["kiji_juni"] <= SUKOSHI_JUNI:
            continue
        qb = _bi(_kata(q))
        if len(qb) < 2:
            continue
        nita = [x for b, x in daimei if b and len(qb & b) / len(qb) >= NITA]
        if nita:
            continue
        if any(n and (n in _kata(q) or _kata(q) in n) for n in nerai):
            continue           # もう狙い.txt にある言葉
        kouho.append((q, k))
    kouho.sort(key=lambda x: (-x[1]["hyoji"], x[0]))

    # 同じ言葉の並べ替え（「富士市 草刈り」と「草刈り 富士市」）は1つにまとめる
    mita, out = set(), []
    for q, k in kouho:
        if any(p.startswith("/web/") for p in k["pages"]):
            continue           # HP制作の記事（11時の別枠）の言葉。便利屋の狙いではない
        if _yoso(q):
            continue
        key = "".join(sorted(re.split(r"[\s　]+", q.strip())))
        if key in mita:
            continue
        mita.add(key)
        out.append((q, k))

    L = ["# 狙いの候補（検索された言葉のうち、答えている記事が無いもの）",
         "",
         "%s〜%s の Google 検索（サーチコンソール）から、道具が拾いました（%s）。" % (start, end, date.today()),
         "**狙いに足すかどうかは、中元さんが決めてください。**足すときは `scripts/blog/狙い.txt` に「◎サービス:地域:検索語」の形で1行（頭の ◎ が「書いてよい」の印。前の新しい記事から3日あいた回に書きます）。",
         "下の「足すときの1行（見本）」は、そのまま貼る前に、サービスの言い方を直してください（言葉をそのまま使うと、ぎこちない題名になります）。",
         "★ の付いた言葉は、ごみ・回収・処分にかかわります。フッ軽が自分で集める・処分するとは書けないので、狙いにするなら書き方を先に決めます。",
         "",
         "| 言葉 | 表示 | クリック | 出たページ（いちばん良い順位） | 足すときの1行（見本） |",
         "|---|---:|---:|---|---|"]
    for q, k in out[:60]:
        page, juni = min(k["pages"].items(), key=lambda x: x[1])
        top = not page.startswith("/blog/") and juni <= 10
        L.append("| %s%s | %d | %d | `%s`（%.0f位） | %s |" % (
            "★ " if _GOMI.search(q) else "", q, k["hyoji"], k["click"], page, juni,
            "（記事より、このページを直すほうが効く。もう10位以内）" if top
            else "`%s%s:%s:%s`" % (m.NERAI_SHIRUSHI, _service(q)[:20], _chiiki(q), q)))
    if not out:
        L.append("| （ありませんでした） | | | | |")
    L += ["", "（%d 語。表示 %d 回未満・社名・もう記事や狙いがある言葉は並べていません）" % (len(out), a.min)]
    text = "\n".join(L) + "\n"
    if a.out == "-":
        print(text)
    else:
        Path(a.out).write_text(text, encoding="utf-8")
        print("✓ %d 語を書きました：%s" % (len(out), a.out), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
