import React, { useState } from 'react';
import InstagramFeed from './InstagramFeed';
import { ChevronDown, Instagram, Star } from 'lucide-react';
import { BUNRUI, CURAMA, reviews, type Bunrui, type Review } from './kuchikomi';

// 2026-11-21 作り直し（中元さん「口コミを、よりお客様が見やすく」）。
// 前の形は、どの口コミも1行で「…」と切れていて、9件読むのに9回押す必要があった。
// いまの形：本文を主役にして、名前と日付はカードの下にそろえる。本文はそのまま全部見せる。
// 長い口コミだけ、はじめは6行まで見せて「続きを読む」で開く。
// 長いかどうかは文字数で決める（画面の幅を測らない）。トップの前もって組み立てたHTMLと、画面の形がずれないように。
// 行の頭に「。」「、」「ー」が来ないように line-break: strict。text-wrap: pretty は使わない（Safari では段落全体の行をそろえて細く見える。
// 4〜5行の段落の最後が「す。」になるのは日本語ではふつう。/nihongo-kumihan）
const NAGAI = 120;

const ReviewCard: React.FC<{ review: Review; hidden?: boolean }> = ({ review, hidden }) => {
  const nagai = review.text.length > NAGAI;
  const [isOpen, setIsOpen] = useState(false);
  const [replyOpen, setReplyOpen] = useState(false);
  // ボタンと、開く中身を結びつけるための名前。
  const bodyId = `review-${review.id}`;
  const replyId = `review-${review.id}-reply`;

  return (
    // hidden の属性だけだと、flex の指定に負けて隠れない。クラスでも隠す
    <article hidden={hidden} className={`card ${hidden ? 'hidden' : 'flex'} flex-col p-5 [line-break:strict] sm:p-6`}>
      <div className="flex-1">
        {/* 依頼内容の札が無い口コミも、本文の書き出しの高さを横の口コミとそろえる（札の高さぶん取っておく） */}
        <div className="flex min-h-[31px] flex-wrap items-center justify-between gap-2">
          <span className="flex gap-0.5 text-accent" role="img" aria-label="5段階評価のうち5">
            {[0, 1, 2, 3, 4].map((i) => (
              <Star key={i} size={15} fill="currentColor" strokeWidth={0} />
            ))}
          </span>
          {review.service && <span className="chip">{review.service}</span>}
        </div>

        <p
          id={bodyId}
          className={`mt-4 whitespace-pre-wrap text-[15px] leading-[1.9] text-ink-700 ${nagai && !isOpen ? 'line-clamp-6' : ''}`}
        >
          {review.text}
        </p>

        {nagai && (
          <button
            type="button"
            onClick={() => setIsOpen(!isOpen)}
            aria-expanded={isOpen}
            aria-controls={bodyId}
            className="mt-1 inline-flex items-center gap-1 py-2 text-[13px] font-medium text-ink-900 underline underline-offset-2"
          >
            {isOpen ? '閉じる' : '続きを読む'}
            <ChevronDown size={15} aria-hidden="true" className={`transition-transform duration-200 ${isOpen ? 'rotate-180' : ''}`} />
          </button>
        )}

        {review.reply && (
          <div className="mt-3">
            <button
              type="button"
              onClick={() => setReplyOpen(!replyOpen)}
              aria-expanded={replyOpen}
              aria-controls={replyId}
              className="inline-flex items-center gap-1 py-2 text-[13px] font-medium text-ink-600 underline underline-offset-2"
            >
              フッ軽合同会社からの返信
              <ChevronDown size={15} aria-hidden="true" className={`transition-transform duration-200 ${replyOpen ? 'rotate-180' : ''}`} />
            </button>
            {/* 閉じていても中身は置いておく（AIや検索が読めるように）。画面では隠す */}
            <div id={replyId} hidden={!replyOpen} className="mt-2 border-l-2 border-accent pl-4">
              <p className="whitespace-pre-wrap text-[13.5px] leading-[1.9] text-ink-600">{review.reply}</p>
            </div>
          </div>
        )}
      </div>

      <div className="mt-5 flex items-center gap-3 border-t border-hairline pt-4">
        <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-hairline bg-canvas text-[12px] font-semibold text-ink-500" aria-hidden="true">
          {review.author.slice(0, 1)}
        </span>
        <span className="min-w-0 flex-1 text-[14px] font-semibold text-ink-900">{review.author}</span>
        <span className="shrink-0 text-right text-[12px] leading-snug text-ink-500">
          {review.date ?? review.source}
        </span>
      </div>
    </article>
  );
};

// 2026-11-30 中元さん「口コミが大量に増えているから、サービスごとの口コミで分けて、スマートに見られるように」。
// 作業の種類の札で絞り込み、はじめは MISERU 件だけ見せて「もっと見る」で残りを開く。
// 見せていない口コミも、ページの中には置いておく（AIや検索が読めるように）。画面では hidden で隠す。
const MISERU = 6;
type Fuda = { key: 'all' | Bunrui; title: string; kazu: number };
const fudaList: Fuda[] = [
  { key: 'all', title: 'すべて', kazu: reviews.length },
  ...BUNRUI.map((b) => ({ key: b.key, title: b.title, kazu: reviews.filter((r) => r.bunrui === b.key).length })).filter((f) => f.kazu > 1),  // 1件だけの分類（Googleの口コミ）は札にしない。「すべて」で見える
];

const Testimonials: React.FC = () => {
  const [fuda, setFuda] = useState<Fuda['key']>('all');
  const [zenbu, setZenbu] = useState(false);
  const mieru = reviews.filter((r) => fuda === 'all' || r.bunrui === fuda);
  const nokori = mieru.length - MISERU;

  return (
    <section id="testimonials" className="section border-t border-hairline">
      <div className="shell">
        <div className="max-w-2xl">
          <span className="eyebrow">Reviews</span>
          <h2 className="h-section">お客様の声</h2>
          <p className="lede">
            実際にご依頼いただいた方から届いた口コミです。作業の種類で絞り込めます。長い口コミは「続きを読む」で全文が開きます。
          </p>
          <p className="mt-4 flex flex-wrap items-center gap-x-2 gap-y-1 text-[14px] text-ink-700">
            <span className="flex gap-0.5 text-accent" aria-hidden="true">
              {[0, 1, 2, 3, 4].map((i) => (
                <Star key={i} size={15} fill="currentColor" strokeWidth={0} />
              ))}
            </span>
            <span>
              くらしのマーケットの評価 <strong className="text-ink-900">{CURAMA.hoshi}</strong><span className="whitespace-nowrap">（口コミ{CURAMA.kensu}件・{CURAMA.hi}時点）</span>
            </span>
          </p>
        </div>

        {/* 作業の種類の札。押すと、その作業の口コミだけになる */}
        <div className="mt-8 flex flex-wrap gap-2" role="group" aria-label="作業の種類で絞り込む">
          {fudaList.map((f) => {
            const on = f.key === fuda;
            return (
              <button
                key={f.key}
                type="button"
                aria-pressed={on}
                onClick={() => {
                  setFuda(f.key);
                  setZenbu(false);
                }}
                className={`min-h-[44px] rounded border px-3.5 py-2 text-[14px] font-medium transition-colors ${
                  on ? 'border-ink-900 bg-ink-900 text-white' : 'border-hairline bg-surface text-ink-700 hover:border-ink-300'
                }`}
              >
                {f.title}
                <span className={`ml-1.5 tabular-nums ${on ? 'text-white/80' : 'text-ink-500'}`}>{f.kazu}</span>
              </button>
            );
          })}
        </div>

        <div className="mt-6 grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {reviews.map((review) => {
            const i = mieru.indexOf(review);
            return <ReviewCard key={review.id} review={review} hidden={i < 0 || (!zenbu && i >= MISERU)} />;
          })}
        </div>

        {nokori > 0 && (
          <div className="mt-6 text-center">
            <button type="button" onClick={() => setZenbu(!zenbu)} aria-expanded={zenbu} className="btn btn-outline">
              {zenbu ? '閉じる' : `もっと見る（あと${nokori}件）`}
              <ChevronDown size={17} aria-hidden="true" className={`transition-transform duration-200 ${zenbu ? 'rotate-180' : ''}`} />
            </button>
          </div>
        )}

        {/* Instagram の最新実績 */}
        <div className="mt-16 border-t border-hairline pt-12">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
            <div className="max-w-xl">
              <span className="eyebrow">Instagram</span>
              <h3 className="text-[22px] font-bold tracking-tight text-ink-900">
                日々の作業の様子を載せています
              </h3>
              <p className="mt-2 text-[14px] leading-[1.85] text-ink-500">
                作業前と作業後、現場でのやり取りを随時更新しています。最新の実績は当社のInstagramをご覧ください。
              </p>
            </div>
            <a
              href="https://instagram.com/fukkaru.fuji.benriya"
              target="_blank"
              rel="noopener noreferrer"
              className="btn btn-outline shrink-0"
            >
              <Instagram size={17} />
              @fukkaru.fuji.benriya
            </a>
          </div>

          <div className="mt-8">
            <InstagramFeed />
          </div>
        </div>
      </div>
    </section>
  );
};

export default Testimonials;
