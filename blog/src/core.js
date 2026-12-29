// Shared by the in-browser editor and the import script: turns posts into site files.
export const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export const slugify = (s) => String(s).toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '')
  .replace(/['’"“”]/g, '').replace(/[^\p{L}\p{M}\p{N}]+/gu, '-').replace(/^-+|-+$/g, '').slice(0, 80).replace(/-+$/, '') || 'post';

export const prettyDate = (iso) => new Date(iso + 'T00:00:00Z').toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });

const textOf = (html) => html.replace(/<[^>]+>/g, ' ').replace(/&[a-z#0-9]+;/gi, ' ');
export const readingMinutes = (html) => Math.max(1, Math.round(textOf(html).split(/\s+/).filter(Boolean).length / 220));

export const sortPosts = (list) => [...list].sort((a, b) => b.date.localeCompare(a.date) || b.publishedAt.localeCompare(a.publishedAt));

const page = ({ site, root, title, description, body, canonical }) => `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self' 'unsafe-inline'; img-src 'self' https: data:; base-uri 'none'; form-action 'none'">
<title>${esc(title)}</title>
<meta name="description" content="${esc(description)}">
<meta property="og:title" content="${esc(title)}">
<meta property="og:description" content="${esc(description)}">
<link rel="canonical" href="${esc(canonical)}">
<link rel="alternate" type="application/atom+xml" title="${esc(site.title)}" href="${root}feed.xml">
<link rel="stylesheet" href="${root}assets/site.css">
</head>
<body>
<header class="site-head"><a class="site-name" href="${root}">${esc(site.title)}</a></header>
<main>
${body}
</main>
<footer class="site-foot">© ${esc(site.author)} · <a href="${root}feed.xml">Feed</a></footer>
</body>
</html>
`;

export function renderPost(site, post) {
  const body = post.html.replace(/(<img\b[^>]*?\ssrc=")assets\//g, '$1../../assets/')
    .replace(/<table/g, '<div class="table-wrap"><table').replace(/<\/table>/g, '</table></div>');
  return page({
    site, root: '../../', title: post.title, description: post.subtitle || textOf(post.html).trim().slice(0, 160),
    canonical: `${site.url}p/${post.slug}/`,
    body: `<article class="article">
<h1>${esc(post.title)}</h1>
${post.subtitle ? `<p class="subtitle">${esc(post.subtitle)}</p>` : ''}
<p class="meta">${esc(site.author)} · <time datetime="${esc(post.date)}">${prettyDate(post.date)}</time> · ${readingMinutes(post.html)} min read</p>
${body}
</article>`,
  });
}

export function renderIndex(site, list) {
  const items = sortPosts(list).map((p) => `<li><a href="p/${p.slug}/"><h2>${esc(p.title)}</h2>${p.subtitle ? `<p>${esc(p.subtitle)}</p>` : ''}<span class="meta">${prettyDate(p.date)} · ${p.minutes} min read</span></a></li>`).join('\n');
  return page({
    site, root: './', title: site.title, description: site.tagline, canonical: site.url,
    body: `${site.tagline ? `<p class="tagline">${esc(site.tagline)}</p>` : ''}
<ul class="post-list">
${items || '<li>No articles yet.</li>'}
</ul>`,
  });
}

export function renderFeed(site, list) {
  const sorted = sortPosts(list);
  return `<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
<title>${esc(site.title)}</title>
<id>${esc(site.url)}</id>
<link href="${esc(site.url)}"/>
<updated>${sorted[0]?.publishedAt ?? '2026-01-01T00:00:00Z'}</updated>
<author><name>${esc(site.author)}</name></author>
${sorted.map((p) => `<entry><title>${esc(p.title)}</title><id>${esc(site.url)}p/${p.slug}/</id><link href="${esc(site.url)}p/${p.slug}/"/><updated>${p.updatedAt}</updated><summary>${esc(p.subtitle)}</summary></entry>`).join('\n')}
</feed>
`;
}

export const listEntry = (p) => ({ slug: p.slug, title: p.title, subtitle: p.subtitle, date: p.date, publishedAt: p.publishedAt, updatedAt: p.updatedAt, minutes: readingMinutes(p.html), assets: p.assets || [] });

export const indexFiles = (site, list) => ({
  'docs/posts.json': JSON.stringify(sortPosts(list), null, 2) + '\n',
  'docs/index.html': renderIndex(site, list),
  'docs/feed.xml': renderFeed(site, list),
});

// post.html holds images as data: URLs; they are split out into files named by content hash.
export async function publishFiles(site, list, post) {
  const files = {};
  const assets = [];
  let html = post.html;
  for (const [uri, type, b64] of html.matchAll(/data:image\/(png|jpeg|gif|webp|svg\+xml);base64,([A-Za-z0-9+/=]+)/g)) {
    const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
    const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
    const name = [...digest.slice(0, 8)].map((b) => b.toString(16).padStart(2, '0')).join('');
    const path = `assets/${post.slug}/${name}.${{ jpeg: 'jpg', 'svg+xml': 'svg' }[type] || type}`;
    files['docs/' + path] = { base64: b64 };
    if (!assets.includes(path)) assets.push(path);
    html = html.split(uri).join(path);
  }
  const stored = { ...post, html, assets };
  const old = list.find((p) => p.slug === post.slug);
  for (const a of old?.assets || []) if (!assets.includes(a)) files['docs/' + a] = null;
  const next = [...list.filter((p) => p.slug !== post.slug), listEntry(stored)];
  files[`docs/posts/${post.slug}.json`] = JSON.stringify(stored, null, 2) + '\n';
  files[`docs/p/${post.slug}/index.html`] = renderPost(site, stored);
  Object.assign(files, indexFiles(site, next));
  return { files, list: next };
}
