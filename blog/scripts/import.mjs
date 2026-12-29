// One-off import of markdown files into the published site: node scripts/import.mjs a.md b.md ...
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join, basename } from 'node:path';
import { JSDOM } from 'jsdom';
import createDOMPurify from 'dompurify';
import { makeContent } from '../src/content.js';
import { publishFiles, slugify } from '../src/core.js';

const root = join(import.meta.dirname, '../..');
const { window } = new JSDOM('');
const content = makeContent(createDOMPurify(window), window.DOMParser);
const site = JSON.parse(readFileSync(join(root, 'docs/site.json'), 'utf8'));
const AUTHOR_NOTE = 'the author works in the technology industry. The views here are personal, and the article draws only on public sources.';

const docs = process.argv.slice(2).map((file) => {
  let md = readFileSync(file, 'utf8').replace(/<!--[\s\S]*?-->/g, '').trimEnd() + '\n';
  if (!md.includes('the author works in the technology industry')) md = md.replace('*Disclosure: ', `*Disclosure: ${AUTHOR_NOTE} `);
  const parts = content.splitDocument(md);
  // Uploaded files carry an 8-hex upload prefix.
  const name = basename(file).replace(/^[0-9a-f]{8}-/, '');
  return { ...parts, name, slug: slugify(parts.title) };
});

let list = [];
const base = Date.parse('2026-12-29T12:00:00Z');
for (const [i, doc] of docs.entries()) {
  let body = doc.body;
  for (const other of docs) body = body.split(`](${other.name})`).join(`](../${other.slug}/)`);
  const at = new Date(base - i * 60000).toISOString(); // first file listed first
  const post = { title: doc.title, subtitle: doc.subtitle, date: '2026-12-29', slug: doc.slug, publishedAt: at, updatedAt: at, html: content.markdownToHtml(body) };
  const result = await publishFiles(site, list, post);
  list = result.list;
  for (const [path, value] of Object.entries(result.files)) {
    if (value === null) continue;
    mkdirSync(dirname(join(root, path)), { recursive: true });
    writeFileSync(join(root, path), value.base64 ? Buffer.from(value.base64, 'base64') : value);
  }
  console.log('published', post.slug);
}
