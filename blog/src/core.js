// Shared by the in-browser editor and the import script: turns posts into site files.
export const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export const slugify = (s) => String(s).toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '')
  .replace(/['’"“”]/g, '').replace(/[^\p{L}\p{M}\p{N}]+/gu, '-').replace(/^-+|-+$/g, '').slice(0, 80).replace(/-+$/, '') || 'post';

export const prettyDate = (iso) => new Date(iso + 'T00:00:00Z').toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });

const textOf = (html) => html.replace(/<[^>]+>/g, ' ').replace(/&[a-z#0-9]+;/gi, ' ');
export const readingMinutes = (html) => Math.max(1, Math.round(textOf(html).split(/\s+/).filter(Boolean).length / 220));

export const sortPosts = (list) => [...list].sort((a, b) => b.date.localeCompare(a.date) || b.publishedAt.localeCompare(a.publishedAt));

const page = ({ site, root, title, description, body, canonical, wide }) => `<!doctype html>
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
<body${wide ? ' class="wide"' : ''}>
<header class="site-head"><a class="site-name" href="${root}">${esc(site.title)}</a><nav><a href="${root}">Writing</a><a href="${root}archive/">Index</a></nav></header>
<main>
${body}
</main>
<footer class="site-foot">© ${esc(site.author)} · <a href="${root}feed.xml">Feed</a></footer>
</body>
</html>
`;

const monthOf = (iso) => new Date(iso + 'T00:00:00Z').toLocaleDateString('en-GB', { month: 'long', year: 'numeric', timeZone: 'UTC' });
const kicker = (p) => [p.topic, p.series && (p.part ? `${p.series}, part ${p.part}` : p.series)].filter(Boolean).map(esc).join(' · ');

// Gives every section heading an anchor and returns the contents list.
function withContents(html) {
  const used = new Set();
  const entries = [];
  const body = html.replace(/<h2([^>]*)>([\s\S]*?)<\/h2>/g, (m, attrs, inner) => {
    const label = inner.replace(/<[^>]+>/g, '').trim();
    if (!label) return m;
    const base = slugify(label.replace(/&[a-z#0-9]+;/gi, ' '));
    let id = base;
    for (let n = 2; used.has(id); n++) id = `${base}-${n}`;
    used.add(id);
    if (label !== 'Sources') entries.push(`<li><a href="#${id}">${label}</a></li>`);
    return `<h2 id="${id}"${attrs}>${inner}</h2>`;
  });
  const toc = entries.length >= 3 ? `<nav class="toc" aria-label="In this article"><p class="kicker">In this article</p><ol>${entries.join('')}</ol></nav>` : '';
  return { body, toc };
}

export function renderPost(site, post) {
  const { body, toc } = withContents(post.html.replace(/(<img\b[^>]*?\ssrc=")assets\//g, '$1../../assets/')
    .replace(/<table/g, '<div class="table-wrap"><table').replace(/<\/table>/g, '</table></div>'));
  const brief = post.brief?.length ? `<section class="brief"><p class="kicker">In brief</p><ul>${post.brief.map((b) => `<li>${esc(b)}</li>`).join('')}</ul></section>` : '';
  return page({
    site, root: '../../', title: post.title, description: post.summary || post.subtitle || textOf(post.html).trim().slice(0, 160),
    canonical: `${site.url}p/${post.slug}/`,
    body: `<article class="article">
${kicker(post) ? `<p class="kicker">${kicker(post)}</p>` : ''}
<h1>${esc(post.title)}</h1>
${post.subtitle ? `<p class="subtitle">${esc(post.subtitle)}</p>` : ''}
<p class="meta">${esc(site.author)} · <time datetime="${esc(post.date)}">${prettyDate(post.date)}</time> · ${readingMinutes(post.html)} min read</p>
${brief}
${toc}
${body}
</article>`,
  });
}

const groupBy = (list, key) => {
  const groups = new Map();
  for (const p of list) if (key(p)) groups.set(key(p), [...(groups.get(key(p)) || []), p]);
  return groups;
};

const indexGroups = (list) => {
  const sorted = sortPosts(list);
  const series = groupBy(sorted, (p) => p.series);
  for (const members of series.values()) members.sort((a, b) => (a.part || 0) - (b.part || 0));
  return [['Series', 'series', series], ['Topics', 'topic', groupBy(sorted, (p) => p.topic)], ['Archive', 'month', groupBy(sorted, (p) => monthOf(p.date))]]
    .filter(([, , groups]) => groups.size);
};

export function renderIndex(site, list) {
  const items = sortPosts(list).map((p) => `<li${p.cover ? ' class="has-cover"' : ''}><a href="p/${p.slug}/">${p.cover ? `<span class="cover"><img src="${esc(p.cover)}" alt=""></span>` : ''}<span>${kicker(p) ? `<span class="kicker">${kicker(p)}</span>` : ''}<h2>${esc(p.title)}</h2><p>${esc(p.summary || p.subtitle)}</p><span class="meta">${prettyDate(p.date)} · ${p.minutes} min read</span></span></a></li>`).join('\n');
  const overview = indexGroups(list).map(([label, kind, groups]) => `<div><p class="kicker">${label}</p>${[...groups].map(([name, members]) => `<a href="archive/#${kind}-${slugify(name)}">${esc(name)} (${members.length})</a>`).join('')}</div>`).join('');
  return page({
    site, root: './', title: site.title, description: site.tagline, canonical: site.url, wide: true,
    body: `${site.tagline ? `<p class="tagline">${esc(site.tagline)}</p>` : ''}
<ul class="post-list">
${items || '<li>No articles yet.</li>'}
</ul>
${overview ? `<nav class="overview" aria-label="Index">${overview}</nav>` : ''}`,
  });
}

export function renderArchive(site, list) {
  const sections = indexGroups(list).map(([label, kind, groups]) => `<section><p class="kicker">${label}</p>${[...groups].map(([name, members]) => `<h2 id="${kind}-${slugify(name)}">${esc(name)}</h2><ul>${members.map((p) => `<li><a href="../p/${p.slug}/">${esc(p.title)}</a><span class="meta">${prettyDate(p.date)}</span></li>`).join('')}</ul>`).join('')}</section>`).join('\n');
  return page({ site, root: '../', title: `Index · ${site.title}`, description: `All writing on ${site.title}`, canonical: `${site.url}archive/`, body: `<div class="archive"><h1>Index</h1>\n${sections || '<p>No articles yet.</p>'}</div>` });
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
${sorted.map((p) => `<entry><title>${esc(p.title)}</title><id>${esc(site.url)}p/${p.slug}/</id><link href="${esc(site.url)}p/${p.slug}/"/><updated>${p.updatedAt}</updated><summary>${esc(p.summary || p.subtitle)}</summary></entry>`).join('\n')}
</feed>
`;
}

export const listEntry = (p) => ({ slug: p.slug, title: p.title, subtitle: p.subtitle, summary: p.summary || '', topic: p.topic || '', series: p.series || '', part: p.part || null, cover: p.cover || '', date: p.date, publishedAt: p.publishedAt, updatedAt: p.updatedAt, minutes: readingMinutes(p.html), assets: p.assets || [] });

export const indexFiles = (site, list) => ({
  'docs/posts.json': JSON.stringify(sortPosts(list), null, 2) + '\n',
  'docs/index.html': renderIndex(site, list),
  'docs/archive/index.html': renderArchive(site, list),
  'docs/feed.xml': renderFeed(site, list),
});

// post.html holds images as data: URLs; they are split out into files named by content hash.
export async function publishFiles(site, list, post) {
  const files = {};
  const assets = [];
  let html = post.html;
  let cover = post.cover || '';
  for (const [uri, type, b64] of `${html} ${cover}`.matchAll(/data:image\/(png|jpeg|gif|webp|svg\+xml);base64,([A-Za-z0-9+/=]+)/g)) {
    const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
    const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', bytes));
    const name = [...digest.slice(0, 8)].map((b) => b.toString(16).padStart(2, '0')).join('');
    const path = `assets/${post.slug}/${name}.${{ jpeg: 'jpg', 'svg+xml': 'svg' }[type] || type}`;
    files['docs/' + path] = { base64: b64 };
    if (!assets.includes(path)) assets.push(path);
    html = html.split(uri).join(path);
    cover = cover.split(uri).join(path);
  }
  const stored = { ...post, html, cover, assets };
  const old = list.find((p) => p.slug === post.slug);
  for (const a of old?.assets || []) if (!assets.includes(a)) files['docs/' + a] = null;
  const next = [...list.filter((p) => p.slug !== post.slug), listEntry(stored)];
  files[`docs/posts/${post.slug}.json`] = JSON.stringify(stored, null, 2) + '\n';
  files[`docs/p/${post.slug}/index.html`] = renderPost(site, stored);
  Object.assign(files, indexFiles(site, next));
  return { files, list: next };
}
