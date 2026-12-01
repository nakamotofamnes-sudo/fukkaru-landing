// 記事の自動書き直しから独立させた、確認済みの作業写真と制作動画。
import fs from 'node:fs';

const media = JSON.parse(fs.readFileSync(new URL('../content/article-media.json', import.meta.url), 'utf8'));
const photos = new Map();
for (const { articles, ...block } of media.photos) {
  const sources = photoSources(block);
  if (!sources.length) throw new Error(`記事の作業写真の種類を確認してください：${block.type}`);
  for (const src of sources) {
    if (!/^\/(?:blog|jisseki)\/[a-z0-9-]+\.(?:jpg|webp)$/.test(src) ||
        !fs.existsSync(new URL(`../public${src}`, import.meta.url))) {
      throw new Error(`記事の作業写真を確認してください：${src}`);
    }
  }
  for (const [slug, heading] of articles) {
    if (photos.has(slug)) throw new Error(`記事の作業写真が重複しています：${slug}`);
    photos.set(slug, { heading, block });
  }
}

const videos = new Map(media.skipYouTube.map((slug) => [slug, null]));
for (const { kiji, ...video } of media.videos) {
  if (!/^[A-Za-z0-9_-]{11}$/.test(video.youtube) || !video.title || !video.uploadDate) {
    throw new Error(`記事の制作動画を確認してください：${video.no}`);
  }
  for (const slug of kiji) {
    if (videos.has(slug)) throw new Error(`記事の制作動画が重複しています：${slug}`);
    videos.set(slug, video);
  }
}

function photoSources(block) {
  if (block.type === 'photo') return [block.src];
  if (block.type === 'ba') return [block.before, block.after];
  return [];
}

export function articlePhoto(slug, blocks = []) {
  const photo = photos.get(slug);
  if (!photo) return null;
  const inArticle = new Set(blocks.flatMap(photoSources));
  return photoSources(photo.block).some((src) => inArticle.has(src)) ? null : photo;
}

export function articleVideo(slug) {
  return videos.get(slug);
}

export function renderPhoto(block, esc, captionText) {
  if (!block.src) return '';
  const cap = block.caption ? `<figcaption>${captionText(block.caption)}</figcaption>` : '';
  return `<figure class="photo"><img src="${esc(block.src)}" alt="${esc(block.alt || block.need || '')}" loading="lazy" decoding="async">${cap}</figure>`;
}

export function renderBA(block, esc, captionText) {
  if (!block.before || !block.after) return '';
  const cap = block.caption ? `<figcaption>${captionText(block.caption)}</figcaption>` : '';
  return `<figure class="ba">
  <div class="ba-pair">
    <div><span>${esc(block.beforeLabel || 'Before')}</span><img src="${esc(block.before)}" alt="${esc(block.beforeAlt || '作業前')}" loading="lazy" decoding="async"></div>
    <div><span>${esc(block.afterLabel || 'After')}</span><img src="${esc(block.after)}" alt="${esc(block.afterAlt || '作業後')}" loading="lazy" decoding="async"></div>
  </div>${cap}</figure>`;
}
