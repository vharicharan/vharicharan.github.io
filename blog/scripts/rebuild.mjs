// Re-renders every page from docs/posts/*.json. Run after changing src/core.js.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { indexFiles, renderPost, listEntry } from '../src/core.js';

const root = join(import.meta.dirname, '../..');
const read = (p) => JSON.parse(readFileSync(join(root, p), 'utf8'));
const site = read('docs/site.json');
const posts = read('docs/posts.json').map((p) => read(`docs/posts/${p.slug}.json`));
const list = posts.map(listEntry);
const files = indexFiles(site, list);
for (const post of posts) files[`docs/p/${post.slug}/index.html`] = renderPost(site, post, list);
for (const [path, text] of Object.entries(files)) {
  mkdirSync(dirname(join(root, path)), { recursive: true });
  writeFileSync(join(root, path), text);
}
console.log(`rebuilt ${posts.length} articles`);
