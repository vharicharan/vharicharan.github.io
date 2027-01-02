// End to end: the real editor in Chromium against an in-memory stand-in for the GitHub API.
import { createRequire } from 'node:module';
import { createServer } from 'node:http';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { join, extname } from 'node:path';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT || 'playwright');

const docs = join(import.meta.dirname, '../../docs');
const walk = (d) => readdirSync(d).flatMap((n) => (statSync(join(d, n)).isDirectory() ? walk(join(d, n)) : [join(d, n)]));
const sha = (buf) => createHash('sha1').update(buf).digest('hex');
const SITE = 'vharicharan/vharicharan.github.io';
const DRAFTS = 'vharicharan/blog-drafts';
const repos = { [SITE]: new Map(walk(docs).map((f) => ['docs/' + f.slice(docs.length + 1), readFileSync(f)])), [DRAFTS]: new Map() };
const published = JSON.parse(repos[SITE].get('docs/posts.json')).length;
const blobs = new Map(), trees = new Map(), commits = new Map();
let head = 'c0';

function fake(route) {
  const req = route.request();
  const url = new URL(req.url());
  const [, owner, name, ...rest] = url.pathname.slice(1).split('/');
  const repo = `${owner}/${name}`;
  const files = repos[repo];
  const body = req.postData() ? JSON.parse(req.postData()) : null;
  const send = (json, status = 200) => route.fulfill({ status, json, headers: { 'access-control-allow-origin': '*' } });
  if (req.method() === 'OPTIONS') return route.fulfill({ status: 204, headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*' } });
  if (!files) return send({ message: 'Not Found' }, 404);
  if (!rest.length) return send({ private: repo === DRAFTS, permissions: { push: true } });
  if (rest[0] === 'contents') {
    const path = decodeURIComponent(rest.slice(1).join('/'));
    const file = files.get(path);
    if (req.method() === 'GET') {
      if (file) return send({ sha: sha(file), size: file.length, content: file.toString('base64') });
      const kids = [...files].filter(([p]) => p.startsWith(path + '/')).map(([p, v]) => ({ name: p.slice(path.length + 1), sha: sha(v) }));
      return kids.length ? send(kids) : send({ message: 'Not Found' }, 404);
    }
    if (file && body.sha !== sha(file)) return send({ message: 'sha mismatch' }, 409);
    if (req.method() === 'DELETE') { files.delete(path); return send({}); }
    const next = Buffer.from(body.content, 'base64');
    files.set(path, next);
    return send({ content: { sha: sha(next) } });
  }
  const what = rest.slice(1).join('/');
  if (what.startsWith('ref/') ) return send({ object: { sha: head } });
  if (what.startsWith('commits/')) return send({ tree: { sha: 'base' } });
  if (what === 'blobs') { const b = Buffer.from(body.content, 'base64'); blobs.set(sha(b), b); return send({ sha: sha(b) }); }
  if (what === 'trees') { const id = 't' + trees.size; trees.set(id, body.tree); return send({ sha: id }); }
  if (what === 'commits') { const id = 'c' + (commits.size + 1); commits.set(id, body.tree); return send({ sha: id }); }
  if (what.startsWith('refs/')) {
    for (const e of trees.get(commits.get(body.sha))) e.sha === null ? files.delete(e.path) : files.set(e.path, blobs.get(e.sha));
    head = body.sha;
    return send({});
  }
  return send({ message: 'unhandled ' + what }, 500);
}

const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.xml': 'application/xml', '.woff2': 'font/woff2' };
const server = createServer((req, res) => {
  let path = decodeURIComponent(req.url.split('?')[0]).slice(1);
  if (path === '' || path.endsWith('/')) path += 'index.html';
  const file = repos[SITE].get('docs/' + path);
  res.writeHead(file ? 200 : 404, { 'content-type': types[extname(path)] || 'application/octet-stream' });
  res.end(file || 'nope');
}).listen(0);
const base = `http://localhost:${server.address().port}/`;

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
const errors = [];
page.on('pageerror', (e) => errors.push(e.message));
page.on('console', (m) => m.type() === 'error' && !/status of 404/.test(m.text()) && errors.push(m.text()));
page.on('dialog', (d) => d.accept(d.type() === 'prompt' ? 'A test picture' : undefined));
await page.route('https://api.github.com/**', fake);
const status = (re) => page.waitForFunction((s) => new RegExp(s).test(document.getElementById('status').textContent), re.source);
const shots = process.env.SHOTS;

await page.goto(base + 'admin/');
await page.fill('#token', 'github_pat_test');
if (shots) await page.screenshot({ path: `${shots}/setup.png`, fullPage: true });
await page.click('#setup-form button');
await page.waitForSelector('#app:not([hidden])');
assert.equal(await page.locator('#posts button').count(), published);

// Paste markdown into an empty article.
await page.click('#new');
await page.waitForSelector('#work:not([hidden])');
const md = `# Torture Test\n\n*A subtitle here*\n\n## Heading two\n\nSome **bold**, _italic_, ~~struck~~, \`code\` and [a link](https://example.com).\n\n- one\n- two\n  - nested\n\n1. first\n2. second\n\n- [x] done\n- [ ] not done\n\n| Left | Centre | Right |\n|:---|:---:|---:|\n| a | b | c |\n\n> quoted\n\n\`\`\`js\nconst x = '<!-- kept -->';\n\`\`\`\n\n<!-- SECRET KIT -->\n\n<div onclick="window.pwned=1" onmouseover="window.pwned=1">hostile</div>\n\n<script>window.pwned=1</script>\n\nதமிழ் உரை\n`;
const paste = (text) => page.evaluate((t) => {
  const data = new DataTransfer();
  data.setData('text/plain', t);
  document.querySelector('.tiptap').dispatchEvent(new ClipboardEvent('paste', { clipboardData: data, bubbles: true, cancelable: true }));
}, text);
await page.click('.tiptap');
await paste(md);
assert.equal(await page.inputValue('#title'), 'Torture Test');
assert.equal(await page.inputValue('#subtitle'), 'A subtitle here');
for (const sel of ['h2', 'strong', 'em', 's', 'p code', 'a[href="https://example.com"]', 'ul ul li', 'ol li', 'ul[data-type="taskList"] li[data-checked="true"]', 'table th', 'blockquote', 'pre code']) assert.ok(await page.locator('.tiptap ' + sel).count(), 'missing ' + sel);
assert.equal(await page.locator('.tiptap td p').nth(2).evaluate((e) => e.style.textAlign), 'right');
assert.equal(await page.evaluate(() => window.pwned), undefined);

// Listing fields and header image.
await page.click('.listing summary');
await page.fill('#summary', 'Short one');
assert.match(await page.textContent('#summary-count'), /2 words, too short/);
await page.fill('#brief', 'First point\nSecond point');
await page.fill('#topic', 'Testing');
await page.fill('#series', 'A human reviewed it');
await page.fill('#part', '3');
assert.equal(await page.inputValue('#tone'), '3', 'a new topic should get the first unused colour');
const cover = Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2 1"><path d="M0 0h2"/></svg>');
await page.setInputFiles('#cover-file', { name: 'c.svg', mimeType: 'image/svg+xml', buffer: cover });
await page.waitForSelector('#cover-preview:not([hidden])');

// Image, alignment and width.
await page.click('.tiptap > p:last-child');
await page.keyboard.press('End');
await page.keyboard.press('Enter');
const png = await page.evaluate(() => { const c = Object.assign(document.createElement('canvas'), { width: 400, height: 200 }); c.getContext('2d').fillRect(0, 0, 400, 200); return c.toDataURL().split(',')[1]; });
await page.setInputFiles('#image-file', { name: 'a.png', mimeType: 'image/png', buffer: Buffer.from(png, 'base64') });
await page.click('.tiptap img[alt="A test picture"]');
await page.click('button[aria-label="Image width 50%"]');
await page.click('button[aria-label="Align left"]');

// Autosave goes to the private repo only.
await status(/Draft saved/);
assert.equal(repos[DRAFTS].size, 1);
assert.ok(![...repos[SITE].keys()].some((k) => k.includes('torture')), 'draft leaked to site');
await page.reload();
await page.waitForSelector('#app:not([hidden])');
await page.click('#posts button:has-text("Torture Test")');
await status(/Draft/);
if (shots) await page.screenshot({ path: `${shots}/editor.png` });

await page.click('#publish');
await status(/Published/);
assert.equal(repos[DRAFTS].size, 0);
const html = repos[SITE].get('docs/p/torture-test/index.html').toString();
assert.match(html, /data-align="left"/);
assert.match(html, /data-size="50"/);
assert.match(html, /\.\.\/\.\.\/assets\/torture-test\/[0-9a-f]{16}\.webp/);
assert.match(html, /&lt;!-- kept --&gt;/);
assert.doesNotMatch(html, /SECRET|onclick|pwned=1/);
assert.equal(JSON.parse(repos[SITE].get('docs/posts.json')).length, published + 1);
assert.match(html, /In brief[\s\S]*First point/);
assert.match(html, /<body class="post tone-3">/);
const partOne = () => repos[SITE].get('docs/p/a-human-reviewed-it-is-easy-to-say-and-hard-to-check/index.html').toString();
assert.match(partOne(), /Part 1 of 3/);
assert.match(repos[SITE].get('docs/index.html').toString(), /assets\/torture-test\/[0-9a-f]{16}\.svg[\s\S]*Short one/);
assert.match(repos[SITE].get('docs/archive/index.html').toString(), /id="topic-testing"/);

// Editing a live article does not change the site until Update is pressed.
await page.click('.tiptap h2');
await page.keyboard.press('End');
await page.keyboard.type(' edited');
await status(/Draft saved/);
assert.doesNotMatch(repos[SITE].get('docs/p/torture-test/index.html').toString(), /Heading two edited/);
await page.click('#publish');
await status(/Published/);
assert.match(repos[SITE].get('docs/p/torture-test/index.html').toString(), /Heading two edited/);
assert.equal([...repos[SITE].keys()].filter((k) => k.startsWith('docs/assets/torture-test/')).length, 2);
assert.equal(await page.inputValue('#brief'), 'First point\nSecond point');

const reader = await browser.newPage({ viewport: { width: 1280, height: 900 } });
reader.on('pageerror', (e) => errors.push(e.message));
await reader.goto(base + 'p/torture-test/');
assert.ok(await reader.locator('article img').evaluate((i) => i.complete && i.naturalWidth > 0));
await reader.goto(base);
await reader.waitForLoadState('load');
assert.deepEqual(await reader.locator('.cover img').evaluateAll((all) => all.filter((i) => !i.naturalWidth).map((i) => i.src)), []);
if (shots) {
  await reader.screenshot({ path: `${shots}/torture.png`, fullPage: true });
  await reader.goto(base);
  await reader.screenshot({ path: `${shots}/home.png` });
  await reader.goto(base + 'archive/');
  await reader.screenshot({ path: `${shots}/archive.png` });
  await reader.setViewportSize({ width: 390, height: 844 });
  await reader.goto(base);
  await reader.screenshot({ path: `${shots}/phone.png` });
  await reader.setViewportSize({ width: 1280, height: 900 });
  await reader.goto(base + 'p/who-checks-the-room-where-ai-learns-to-hack/');
  await reader.screenshot({ path: `${shots}/article.png` });
}

await page.click('#posts button:has-text("Receipt")');
await status(/Live article/);
assert.equal(await page.inputValue('#series'), 'A human reviewed it');
await page.click('#publish');
await status(/Published/);
const receipt = JSON.parse(repos[SITE].get('docs/posts/every-ai-decision-about-you-should-come-with-a-receipt.json'));
assert.equal(receipt.part, 2);
assert.equal(receipt.tone, 0);
assert.ok(repos[SITE].has('docs/' + receipt.cover));
await page.click('#posts button:has-text("Torture Test")');
await status(/Live article/);

await page.click('#unpublish');
await status(/Removed/);
assert.ok(![...repos[SITE].keys()].some((k) => k.includes('torture')));
assert.equal(repos[DRAFTS].size, 1);
assert.match(partOne(), /Part 1 of 2/);

assert.deepEqual(errors, []);
console.log('all checks passed');
await browser.close();
server.close();
