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
  {
    shigoto: '草刈り・防草シート',
    title: '家と塀のあいだの通路',
    caption: '人の背丈ほどに伸びた草を刈り、地面をならしてから防草シートを敷きました。ピンで留めて、端は壁ぎわまで。',
    mae: { src: '/jisseki/bousou-mae.jpg', alt: '作業前。家とコンクリートの塀のあいだの通路に、草が人の背丈ほど伸びている', label: '作業前' },
    ato: { src: '/jisseki/bousou-ato.jpg', alt: '作業後。同じ通路に防草シートを敷き、ピンで留めたところ', label: '作業後' },
    link: '/blog/kusakari/',
  },
  {
    shigoto: '草刈り',
    title: 'お庭と通路の草',
    caption: '花壇から通路まで伸びていた草を刈り取り、すっきりさせました。刈った草は袋にまとめます。',
    mae: { src: '/jisseki/niwa-mae.jpg', alt: '作業前。家の前の花壇と通路に草が伸びている', label: '作業前' },
    ato: { src: '/jisseki/niwa-ato.jpg', alt: '作業後。草を刈り取って土が見え、通路のれんがも見えている', label: '作業後' },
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
  },
  {
    shigoto: '家具・家電の運搬',
    title: '掛川市から茨城県まで',
    caption: 'テレビとテレビ台を、掛川市から茨城県のお宅まで運び、お部屋に置くところまでお受けしました。遠くへの運搬もご相談ください。',
    mae: { src: '/jisseki/unpan-mae.jpg', alt: '運ぶ前。掛川市のお部屋に置かれたテレビとテレビ台', label: '運ぶ前' },
    ato: { src: '/jisseki/unpan-ato.jpg', alt: '運んだ先。茨城県のお宅の和室に置いたテレビとテレビ台', label: '運んだ先' },
    link: '/blog/fuji-unpan-kaitori-guide/',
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
