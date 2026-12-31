import React from 'react';
import { ChevronRight } from 'lucide-react';

// 作業の実例（写真）。2026-11-30 中元さん「作業写真追加フォルダの新しい写真で、HPを強化して」。
// 写真は1枚ずつ原寸で見て、顔・表札・番地・車のナンバーが写っていないものだけ（位置情報も消してある）。
// 置き場は public/jisseki/。960px・4:3。下の方にある節なので、全部あとから読み込む（loading="lazy"）。
// 古い小屋の写真（11/30）：建物の解体には解体工事業の登録が要る（他県の公式ページ。静岡県は未確認）。フッ軽は登録を持っていない。
// 中元さん「うまく濁して出して」。**「解体」とは書かず、片付けの実例として出す。**料金表にも解体の行は足さない。
type Rei = {
  shigoto: string;
  title: string;
  caption: string;
  mae?: { src: string; alt: string; label: string };
  ato: { src: string; alt: string; label: string };
  link?: string;
};

const REI: Rei[] = [
  // 12/31 中元さん「抜根についての現場の写真撮ってきたのでhpで使える箇所があれば」。2枚とも作業の途中。
  // 同日「抜いた写真は撮れなかったので抜いた程で調整して下さい」→ 文は「抜きました」。写真の札は写っている工程のまま（「作業後」とは書かない）。
  // 三本脚の台の写真は、うしろの家と車のナンバーをぼかして記事だけに使った
  {
    shigoto: '抜根',
    title: '庭の切り株を抜きました',
    caption: '切り株のまわりの土をスコップで掘り、根が見えてきたところで帯とチェーンをかけ、引き上げて抜きました。',
    mae: { src: '/jisseki/bakkon-horu.jpg', alt: '切り株のまわりの土を、スコップで掘っているところ', label: 'まわりを掘る' },
    ato: { src: '/jisseki/bakkon-obi.jpg', alt: 'まわりを掘った切り株に帯を回し、フックでチェーンにつないだところ', label: 'チェーンをかける' },
    link: '/blog/kusakari/',
  },
  // 12/23 中元さん「老人ホームの施設間移動と家具の組み立てを行った。HPで必要な箇所あれば更新」。
  // 居室の全体の写真は使わない（トイレ・壁の表が写る）。家具だけに寄せた。棚の写真は、横の飾りをぼかしてある
  {
    shigoto: '施設の引越し',
    title: '老人ホームから別の施設へ',
    caption: '居室の家具をシートと毛布で包み、ベルトで留めてから、移る先の施設まで運びました。',
    ato: { src: '/jisseki/shisetsu-hikkoshi.jpg', alt: '施設の居室で、家具をやわらかいシートと青い毛布で包み、ベルトで留めたところ', label: '運ぶ前' },
    link: '/blog/roujin-home-hikkoshi-nimotsu-benriya/',
  },
  {
    shigoto: '家具の組み立て',
    title: '背の高いキッチン収納',
    caption: '板と金具の状態から、扉と引き出しのついた収納棚を組み立てました。',
    mae: { src: '/jisseki/tana-mae.jpg', alt: '組み立て前。床に並べた棚の板と、袋に入った金具、説明書', label: '組み立て前' },
    ato: { src: '/jisseki/tana-ato.jpg', alt: '組み立て後。木目の扉がついた、背の高い収納棚', label: '組み立て後' },
    link: '/blog/kagu-kumitate/',
  },
  // 12/7 中元さん「やったやつも載せれるところあれば」。物置は口コミ（id 56）をいただいた現場。箱の伝票はぼかし、足元は切った
  {
    shigoto: '物置の組み立て',
    title: 'ブロックの土台から物置を組み立て',
    caption: '砂利を掘ってブロックを据え、その上に土台の枠を組んでから、物置を組み立てました。',
    mae: { src: '/jisseki/monooki2-mae.jpg', alt: '組み立て前。砂利を掘ってブロックを並べ、物置の土台の枠と柱を立てたところ', label: '組み立て中' },
    ato: { src: '/jisseki/monooki2-ato.jpg', alt: '組み立て後。砂利の上に、窓と両開きの扉がついた物置が立っている', label: '組み立て後' },
    link: '/blog/monooki/',
  },
  {
    shigoto: '家具の組み立て',
    title: '子ども用の学習デスク',
    caption: '箱2つで届いた、高さを変えられる子ども用のデスクを組み立てました。棚と引き出しもつけています。',
    mae: { src: '/jisseki/desk-hako.jpg', alt: '組み立て前。床に置いた、デスクの入った箱が2つ', label: '届いた箱' },
    ato: { src: '/jisseki/desk-ato.jpg', alt: '組み立て後。窓ぎわに置いた、棚つきの白い子ども用デスク', label: '組み立て後' },
    link: '/blog/kagu-kumitate/',
  },
  // 12/7 中元さん「トラックのやつはズームしてものだけ積んでいるのがわかるように」。黒い軽バンは写らない所まで寄せた
  {
    shigoto: '運搬',
    title: '雨の日の運搬',
    caption: '雨の日は、荷物をシートで覆い、ベルトで固定して運びます。',
    ato: { src: '/jisseki/unpan-ame.jpg', alt: 'トラックの荷台。荷物を青いシートで覆い、ベルトで固定している', label: '積み込み' },
    link: '/blog/hikkoshi-unpan/',
  },
  {
    shigoto: '草刈り',
    title: 'カーポートの下と家のまわり',
    caption: '背丈ほどに伸びた草を、カーポートの柱のまわりや家の壁ぎわまで刈り取りました。',
    // 12/1 中元さん：前の1枚目（家と塀のあいだの通路・防草シート）は載せる許可をいただけていなかったので差し替え。「お庭と通路の草」も外した
    mae: { src: '/jisseki/kusa-mae.jpg', alt: '作業前。カーポートの下に、草が背丈ほど伸びている', label: '作業前' },
    ato: { src: '/jisseki/kusa-ato.jpg', alt: '作業後。同じカーポートの下の草を刈り取り、土が見えている', label: '作業後' },
    link: '/blog/kusakari/',
  },
  {
    shigoto: '物置の組み立て',
    title: '砂利の上に物置を設置',
    caption: '土台を水平に組んでから、物置を組み立てました。扉がきちんと閉まるかまで確かめます。',
    mae: { src: '/jisseki/monooki-mae.jpg', alt: '組み立て前。砂利の上に物置の土台の枠を置いたところ', label: '組み立て前' },
    ato: { src: '/jisseki/monooki-ato.jpg', alt: '組み立て後。砂利の上にスチールの物置が立っている', label: '組み立て後' },
    link: '/blog/monooki/',
  },
  {
    shigoto: '物置の解体',
    title: '古い物置の解体',
    caption: '家の脇の古い物置を解体して、場所を空けました。',
    mae: { src: '/jisseki/monooki-tekkyo-mae.jpg', alt: '解体前。家とブロック塀のあいだに古い物置がある', label: '解体前' },
    ato: { src: '/jisseki/monooki-tekkyo-ato.jpg', alt: '解体後。物置があった場所が空いている', label: '解体後' },
    link: '/blog/monooki/',
  },
  {
    shigoto: '駐車場のライン引き',
    title: '駐車場の白線を引き直し',
    caption: 'テープで幅を決めてから、白線を引きました。区画の番号も書き入れます。アスファルトにも、れんが敷きにも引けます。',
    // 11/30 中元さん「軽バンは写さないように」。作業中の写真（軽バンが写っていた）を、区画の番号の写真に替えた
    mae: { src: '/jisseki/line-bangou.jpg', alt: 'アスファルトの駐車場に書き入れた、区画の番号の「1」', label: '区画の番号' },
    ato: { src: '/jisseki/line-ato.jpg', alt: '仕上がり。れんが敷きの駐車場に引いた白い線', label: '白線' },
  },
  {
    shigoto: '片付け',
    title: '古い小屋のまわりの片付け',
    caption: '木とトタンの古い小屋。中に残っていた物や傷んだ木材を、袋や束にまとめて片付けました。長く手が入っていない場所も、写真を見てご相談に乗ります。',
    ato: { src: '/jisseki/koya-katazuke.jpg', alt: '古い小屋の前。傷んだ木材やトタンを袋にまとめているところ', label: '作業中' },
    link: '/blog/katazuke/',
  },
  {
    shigoto: '家具・家電の運搬',
    title: '掛川市から茨城県まで',
    caption: 'テレビとテレビ台を、掛川市から茨城県のお宅まで運び、お部屋に置くところまでお受けしました。遠くへの運搬もご相談ください。',
    mae: { src: '/jisseki/unpan-mae.jpg', alt: '運ぶ前。掛川市のお部屋に置かれたテレビとテレビ台', label: '運ぶ前' },
    ato: { src: '/jisseki/unpan-ato.jpg', alt: '運んだ先。茨城県のお宅の和室に置いたテレビとテレビ台', label: '運んだ先' },
    link: '/blog/hikkoshi-unpan/',
  },
  {
    shigoto: '家具の組み立て',
    title: 'L字のデスク',
    caption: '引き出しと、動かせる袖机のついたデスクを組み立てました。',
    ato: { src: '/jisseki/kagu-desk.jpg', alt: '組み立てが終わったL字のデスク。引き出しと、動かせる袖机がついている', label: '組み立て後' },
    link: '/blog/kagu-kumitate/',
  },
];

const Shashin: React.FC<{ p: { src: string; alt: string; label: string } }> = ({ p }) => (
  <figure className="relative overflow-hidden rounded border border-hairline bg-canvas">
    <img src={p.src} alt={p.alt} width={960} height={720} loading="lazy" decoding="async" className="block aspect-[4/3] w-full object-cover" />
    <figcaption className="absolute left-2 top-2 rounded bg-ink-900 px-2 py-0.5 text-[12px] font-semibold text-white">{p.label}</figcaption>
  </figure>
);

const Jisseki: React.FC = () => (
  <section id="jisseki" className="section border-t border-hairline">
    <div className="shell">
      <div className="max-w-2xl">
        <span className="eyebrow">Works</span>
        <h2 className="h-section">作業の実例</h2>
        <p className="lede">最近お受けした作業の写真です。似たお困りごとがあれば、写真を送っていただくだけでお見積りします。</p>
      </div>

      <div className="mt-10 grid gap-5 md:grid-cols-2 lg:mt-12">
        {REI.map((r) => (
          <article key={r.title} className="card flex flex-col p-4 sm:p-5">
            <div className={`grid gap-2 ${r.mae ? 'grid-cols-2' : 'grid-cols-1'}`}>
              {r.mae && <Shashin p={r.mae} />}
              <Shashin p={r.ato} />
            </div>
            <div className="mt-4 flex-1">
              <span className="chip">{r.shigoto}</span>
              <h3 className="mt-2 text-[17px] font-semibold tracking-tight text-ink-900">{r.title}</h3>
              <p className="mt-1.5 text-[14px] leading-[1.85] text-ink-600">{r.caption}</p>
            </div>
            {r.link && (
              <a href={r.link} className="mt-3 inline-flex items-center gap-0.5 self-start py-1 text-[13px] font-medium text-ink-900 underline underline-offset-2">
                {r.shigoto}について、くわしく
                <ChevronRight size={14} aria-hidden="true" />
              </a>
            )}
          </article>
        ))}
      </div>
    </div>
  </section>
);

export default Jisseki;
