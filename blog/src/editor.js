import { Editor, Extension } from '@tiptap/core';
import StarterKit from '@tiptap/starter-kit';
import Image from '@tiptap/extension-image';
import { TableKit } from '@tiptap/extension-table';
import TextAlign from '@tiptap/extension-text-align';
import { TaskList, TaskItem } from '@tiptap/extension-list';
import { Plugin } from '@tiptap/pm/state';
import DOMPurify from 'dompurify';
import { makeContent } from './content.js';
import { makeGitHub } from './github.js';
import { slugify, esc, sortPosts, publishFiles, indexFiles, seriesFiles, renderPost, prettyDate, TONES } from './core.js';

const content = makeContent(DOMPurify, DOMParser);
const $ = (id) => document.getElementById(id);
const DEFAULT = { repo: 'vharicharan/vharicharan.github.io', branch: 'claude/epic-bardeen-297d1f', drafts: 'vharicharan/blog-drafts' };
const store = {
  get config() { return JSON.parse(localStorage.getItem('blog.config') || 'null'); },
  set config(v) { v ? localStorage.setItem('blog.config', JSON.stringify(v)) : localStorage.removeItem('blog.config'); },
};

/* ---------- local safety copy (IndexedDB) ---------- */
const idb = new Promise((resolve, reject) => {
  const req = indexedDB.open('blog-editor', 1);
  req.onupgradeneeded = () => req.result.createObjectStore('drafts');
  req.onsuccess = () => resolve(req.result);
  req.onerror = () => reject(req.error);
});
async function local(op, key, value) {
  const db = await idb;
  return new Promise((resolve, reject) => {
    const s = db.transaction('drafts', 'readwrite').objectStore('drafts');
    const req = op === 'put' ? s.put(value, key) : op === 'keys' ? s.getAllKeys() : s[op](key);
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

/* ---------- state ---------- */
let gh, cfg, site;
let published = [];
let drafts = []; // {id, sha}
let current = null; // {id, sha, slug, publishedAt, version, savedVersion}
let cover = ''; // header image as a data: URL
let timer, firstDirtyAt = 0, saving = Promise.resolve(), loading = false;

const status = (text, kind = '') => { $('status').textContent = text; $('status').className = kind; };
const fail = (e) => { console.error(e); status(e.status === 401 ? 'Token rejected or expired: press Disconnect and set up again' : `Problem: ${e.message}`, 'bad'); };
const today = () => new Date().toLocaleDateString('en-CA');

/* ---------- editor ---------- */
const BlogImage = Image.extend({
  addAttributes() {
    return {
      ...this.parent(),
      align: { default: 'center', parseHTML: (el) => el.getAttribute('data-align') || 'center', renderHTML: (a) => ({ 'data-align': a.align }) },
      size: { default: '100', parseHTML: (el) => el.getAttribute('data-size') || '100', renderHTML: (a) => ({ 'data-size': a.size }) },
    };
  },
});

const PasteMarkdown = Extension.create({
  name: 'pasteMarkdown',
  priority: 1000,
  addProseMirrorPlugins() {
    const editor = this.editor;
    return [new Plugin({
      props: {
        handlePaste(view, event) {
          const data = event.clipboardData;
          const images = [...(data?.files || [])].filter((f) => f.type.startsWith('image/'));
          if (images.length) { addImages(images); return true; }
          const text = data?.getData('text/plain') || '';
          const html = data?.getData('text/html') || '';
          if (!text || editor.isActive('codeBlock') || !content.looksLikeMarkdown(text)) return false;
          // Real rich text (from a web page or Word) keeps its own formatting.
          if (/<(h[1-6]|table|ul|ol|strong|b|em|blockquote|a)\b/i.test(html)) return false;
          insertMarkdown(text);
          return true;
        },
        handleDrop(view, event) {
          const images = [...(event.dataTransfer?.files || [])].filter((f) => f.type.startsWith('image/'));
          if (!images.length) return false;
          event.preventDefault();
          addImages(images);
          return true;
        },
      },
    })];
  },
});

const editor = new Editor({
  element: $('editor'),
  extensions: [
    StarterKit.configure({ heading: { levels: [1, 2, 3, 4] }, link: { openOnClick: false, HTMLAttributes: { target: null, rel: 'noopener' } } }),
    BlogImage.configure({ allowBase64: true }),
    TableKit.configure({ table: { resizable: false } }),
    TextAlign.configure({ types: ['heading', 'paragraph'] }),
    TaskList,
    TaskItem.configure({ nested: true }),
    PasteMarkdown,
  ],
  editorProps: { attributes: { class: 'article', 'aria-label': 'Article text' } },
  onUpdate: () => changed(),
  onTransaction: () => refreshToolbar(),
});

const isEmptyDoc = () => editor.isEmpty && !$('title').value.trim();

function insertMarkdown(md, { replace = false } = {}) {
  let body = md;
  if (replace || isEmptyDoc()) {
    const parts = content.splitDocument(md);
    if (parts.title) { $('title').value = parts.title; $('subtitle').value = parts.subtitle; body = parts.body; }
    replace = true;
  }
  const html = content.markdownToHtml(body);
  replace ? editor.commands.setContent(html, { emitUpdate: false }) : editor.commands.insertContent(html);
  changed();
}

async function toDataUrl(file) {
  const read = (blob) => new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(r.result); r.onerror = () => rej(r.error); r.readAsDataURL(blob); });
  if (/gif|svg/.test(file.type)) return read(file);
  const bmp = await createImageBitmap(file);
  const scale = Math.min(1, 1600 / Math.max(bmp.width, bmp.height));
  const canvas = Object.assign(document.createElement('canvas'), { width: Math.round(bmp.width * scale), height: Math.round(bmp.height * scale) });
  canvas.getContext('2d').drawImage(bmp, 0, 0, canvas.width, canvas.height);
  return canvas.toDataURL('image/webp', 0.86);
}

async function addImages(files) {
  try {
    for (const file of files) {
      const src = await toDataUrl(file);
      const alt = prompt('Describe this image (read aloud to people who cannot see it):', '') || '';
      editor.chain().focus().insertContent([{ type: 'image', attrs: { src, alt } }, { type: 'paragraph' }]).run();
    }
  } catch (e) { fail(e); }
}

/* ---------- toolbar ---------- */
const chain = () => editor.chain().focus();
const inTable = () => editor.isActive('table');
const inImage = () => editor.isActive('image');
const setImage = (attrs) => chain().updateAttributes('image', attrs).run();
const align = (value) => (inImage() && value !== 'justify' ? setImage({ align: value }) : chain().setTextAlign(value).run());
const groups = [
  [['↶', 'Undo', () => chain().undo().run()], ['↷', 'Redo', () => chain().redo().run()]],
  [['B', 'Bold (Ctrl+B)', () => chain().toggleBold().run(), 'bold'], ['I', 'Italic (Ctrl+I)', () => chain().toggleItalic().run(), 'italic'], ['U', 'Underline (Ctrl+U)', () => chain().toggleUnderline().run(), 'underline'], ['S', 'Strikethrough', () => chain().toggleStrike().run(), 'strike'], ['<>', 'Inline code', () => chain().toggleCode().run(), 'code']],
  [['• List', 'Bulleted list', () => chain().toggleBulletList().run(), 'bulletList'], ['1. List', 'Numbered list', () => chain().toggleOrderedList().run(), 'orderedList'], ['☑ List', 'Checklist', () => chain().toggleTaskList().run(), 'taskList'], ['❝', 'Quote', () => chain().toggleBlockquote().run(), 'blockquote'], ['{ }', 'Code block', () => chain().toggleCodeBlock().run(), 'codeBlock'], ['―', 'Divider', () => chain().setHorizontalRule().run()]],
  [['⇤', 'Align left', () => align('left')], ['↔', 'Centre', () => align('center')], ['⇥', 'Align right', () => align('right')], ['☰', 'Justify', () => align('justify')]],
  [['Link', 'Add or remove a link', () => {
    const url = prompt('Link address (leave empty to remove):', editor.getAttributes('link').href || 'https://');
    if (url === null) return;
    if (!url || url === 'https://') chain().extendMarkRange('link').unsetLink().run();
    else if (editor.state.selection.empty && !editor.isActive('link')) chain().insertContent({ type: 'text', text: url, marks: [{ type: 'link', attrs: { href: url } }] }).run();
    else chain().extendMarkRange('link').setLink({ href: url }).run();
  }, 'link'],
  ['Image', 'Insert image', () => $('image-file').click()],
  ['Table', 'Insert table', () => chain().insertTable({ rows: 3, cols: 3, withHeaderRow: true }).run()],
  ['Import .md', 'Replace this article with a Markdown file', () => $('md-file').click()]],
];
const contextual = [
  [inTable, [['+ Row', 'Add row below', () => chain().addRowAfter().run()], ['− Row', 'Delete row', () => chain().deleteRow().run()], ['+ Column', 'Add column right', () => chain().addColumnAfter().run()], ['− Column', 'Delete column', () => chain().deleteColumn().run()], ['Header', 'Toggle header row', () => chain().toggleHeaderRow().run()], ['Merge/split', 'Merge or split cells', () => chain().mergeOrSplit().run()], ['Delete table', 'Delete table', () => chain().deleteTable().run()]]],
  [inImage, [...['25', '50', '75', '100'].map((s) => [`${s}%`, `Image width ${s}%`, () => setImage({ size: s })]), ['Description', 'Edit image description', () => { const alt = prompt('Image description:', editor.getAttributes('image').alt || ''); if (alt !== null) setImage({ alt }); }], ['Remove', 'Remove image', () => chain().deleteSelection().run()]]],
];

const buttons = [];
function makeGroup(items) {
  const group = document.createElement('span');
  group.className = 'group';
  for (const [label, title, run, mark] of items) {
    const b = Object.assign(document.createElement('button'), { type: 'button', textContent: label, title });
    b.setAttribute('aria-label', title);
    b.onmousedown = (e) => e.preventDefault();
    b.onclick = run;
    if (mark) buttons.push([b, mark]);
    group.append(b);
  }
  return group;
}
const styleSelect = document.createElement('select');
styleSelect.setAttribute('aria-label', 'Text style');
styleSelect.innerHTML = '<option value="0">Normal text</option><option value="2">Heading</option><option value="3">Subheading</option><option value="4">Minor heading</option><option value="1">Heading 1</option>';
styleSelect.onchange = () => (styleSelect.value === '0' ? chain().setParagraph().run() : chain().setHeading({ level: Number(styleSelect.value) }).run());
$('toolbar').append(styleSelect, ...groups.map(makeGroup));
const contextBars = contextual.map(([when, items]) => { const g = makeGroup(items); $('toolbar').append(g); return [when, g]; });

function refreshToolbar() {
  if (!editor) return;
  for (const [b, mark] of buttons) b.classList.toggle('on', editor.isActive(mark));
  for (const [when, g] of contextBars || []) g.hidden = !when();
  styleSelect.value = String(editor.getAttributes('heading').level || 0);
}

$('image-file').onchange = (e) => { addImages([...e.target.files]); e.target.value = ''; };
$('md-file').onchange = async (e) => {
  const file = e.target.files[0];
  e.target.value = '';
  if (file && (isEmptyDoc() || confirm(`Replace the whole article with ${file.name}?`))) insertMarkdown(await file.text(), { replace: true });
};

/* ---------- saving drafts ---------- */
const snapshot = () => ({
  title: $('title').value.trim(), subtitle: $('subtitle').value.trim(), date: $('date').value || today(),
  slug: current.slug || slugify($('slug').value || $('title').value), publishedAt: current.publishedAt || null,
  summary: $('summary').value.trim(), brief: $('brief').value.split('\n').map((l) => l.trim()).filter(Boolean),
  topic: $('topic').value.trim(), series: $('series').value.trim(), part: Number($('part').value) || null, cover, tone: Number($('tone').value),
  html: editor.getHTML(), updatedAt: new Date().toISOString(),
});

function changed() {
  if (loading || !current) return;
  current.version++;
  if (!current.slug) $('slug').placeholder = slugify($('title').value);
  status('Saving…');
  const doc = snapshot();
  local('put', current.id, { doc, sha: current.sha, dirty: true }).catch(() => status('This browser cannot keep a safety copy', 'bad'));
  firstDirtyAt ||= Date.now();
  clearTimeout(timer);
  timer = setTimeout(save, Math.max(0, Math.min(3000, firstDirtyAt + 20000 - Date.now())));
}

function save() {
  clearTimeout(timer);
  const target = current;
  if (!target || target.version === target.savedVersion) return saving;
  const doc = snapshot();
  const version = target.version;
  firstDirtyAt = 0;
  saving = saving.then(async () => {
    const path = `drafts/${target.id}.json`;
    try {
      target.sha = await gh.write(cfg.drafts, path, JSON.stringify(doc), target.sha, `Draft: ${doc.title || 'untitled'}`);
    } catch (e) {
      if (e.status !== 409 && e.status !== 422) throw e;
      if (!confirm('This draft was also changed on another device or tab.\n\nOK: keep what is on this screen.\nCancel: discard it and load the other version.')) {
        await local('delete', target.id);
        current = null;
        await refreshList();
        return openPost(target.id);
      }
      const remote = await gh.read(cfg.drafts, path);
      target.sha = await gh.write(cfg.drafts, path, JSON.stringify(doc), remote?.sha, `Draft: ${doc.title || 'untitled'}`);
    }
    target.savedVersion = version;
    const known = drafts.find((d) => d.id === target.id);
    known ? Object.assign(known, { sha: target.sha }) : drafts.push({ id: target.id, sha: target.sha });
    titles[target.id] = doc.title;
    if (target.version === version) {
      await local('put', target.id, { doc, sha: target.sha, dirty: false });
      status('Draft saved (not live until you publish)', 'good');
    }
    drawList();
  }).catch((e) => { fail(e); status(`Not saved to GitHub yet (${e.message}). Kept in this browser; retrying.`, 'bad'); clearTimeout(timer); timer = setTimeout(save, 15000); });
  return saving;
}

/* ---------- list and open ---------- */
const titles = {};
function drawList() {
  const ids = new Set(drafts.map((d) => d.id));
  const row = (id, title, note) => `<li><button type="button" data-id="${esc(id)}" class="${current?.id === id ? 'on' : ''}"><b>${esc(title || 'Untitled')}</b><small>${esc(note)}</small></button></li>`;
  const fresh = drafts.filter((d) => !published.some((p) => p.slug === d.id)).map((d) => row(d.id, titles[d.id], 'Draft'));
  const live = sortPosts(published).map((p) => row(p.slug, p.title, ids.has(p.slug) ? 'Live · has unpublished changes' : `Live · ${prettyDate(p.date)}`));
  $('posts').innerHTML = [...fresh, ...live].join('') || '<li class="empty">Nothing yet. Press “New article”.</li>';
}

async function refreshList() {
  const index = await gh.read(cfg.repo, 'docs/posts.json', cfg.branch);
  published = index ? JSON.parse(index.text) : [];
  const dir = (await gh.read(cfg.drafts, 'drafts')) || [];
  drafts = dir.filter((f) => f.name.endsWith('.json')).map((f) => ({ id: f.name.slice(0, -5), sha: f.sha }));
  for (const id of await local('keys')) if (!drafts.some((d) => d.id === id)) {
    const copy = await local('get', id);
    if (copy?.dirty) drafts.push({ id, sha: null });
    else await local('delete', id);
  }
  for (const d of drafts) {
    const copy = await local('get', d.id);
    if (copy) titles[d.id] = copy.doc.title;
    else if (d.sha) {
      const doc = JSON.parse((await gh.read(cfg.drafts, `drafts/${d.id}.json`)).text);
      titles[d.id] = doc.title;
    }
  }
  drawList();
}

function countSummary() {
  const n = $('summary').value.split(/\s+/).filter(Boolean).length;
  $('summary-count').textContent = `(${n} ${n === 1 ? 'word' : 'words'}${n && n < 50 ? ', too short' : n > 100 ? ', too long' : ''})`;
  $('summary-count').className = n && (n < 50 || n > 100) ? 'off' : '';
}
$('summary').addEventListener('input', countSummary);

function setCover(src) {
  cover = src || '';
  $('cover-preview').hidden = $('cover-remove').hidden = !cover;
  if (cover) $('cover-preview').src = cover;
  else $('cover-preview').removeAttribute('src');
}
$('tone').replaceChildren(...TONES.map((name, i) => new Option(name, String(i))));
$('tone').onchange = changed;
$('topic').addEventListener('change', () => {
  const same = published.find((p) => p.topic && p.topic === $('topic').value.trim());
  if (same) { $('tone').value = String(same.tone ?? 0); changed(); }
});
$('cover-pick').onclick = () => $('cover-file').click();
$('cover-remove').onclick = () => { setCover(''); changed(); };
$('cover-file').onchange = async (e) => {
  const file = e.target.files[0];
  e.target.value = '';
  if (!file) return;
  try { setCover(await toDataUrl(file)); changed(); } catch (err) { fail(err); }
};

// Published pages keep images as files; the editor holds them inline so republishing is lossless.
async function assetUrl(path) {
  const file = await gh.read(cfg.repo, 'docs/' + path, cfg.branch, { raw: true });
  if (!file) return path;
  const ext = path.split('.').pop();
  return `data:image/${{ jpg: 'jpeg', svg: 'svg+xml' }[ext] || ext};base64,${file.base64}`;
}

async function inlineImages(html) {
  for (const path of new Set([...html.matchAll(/src="(assets\/[^"]+)"/g)].map((m) => m[1]))) {
    html = html.split(`src="${path}"`).join(`src="${await assetUrl(path)}"`);
  }
  return html;
}

const storedPost = (ref) => async (slug) => JSON.parse((await gh.read(cfg.repo, `docs/posts/${slug}.json`, ref)).text);

async function readLive(slug) {
  const file = await gh.read(cfg.repo, `docs/posts/${slug}.json`, cfg.branch);
  if (!file) return null;
  const doc = JSON.parse(file.text);
  doc.html = await inlineImages(doc.html);
  if (doc.cover) doc.cover = await assetUrl(doc.cover);
  return doc;
}

async function openPost(id) {
  try {
    await save();
    status('Opening…');
    const copy = await local('get', id);
    const remote = drafts.find((d) => d.id === id)?.sha ? await gh.read(cfg.drafts, `drafts/${id}.json`) : null;
    let doc, sha = remote?.sha ?? null, dirty = false;
    if (copy?.dirty) { doc = copy.doc; sha = copy.sha; dirty = true; }
    else if (remote) doc = JSON.parse(remote.text);
    else {
      doc = (await readLive(id)) || { title: '', subtitle: '', date: today(), html: '' };
    }
    const live = published.find((p) => p.slug === id);
    // Drafts saved before these fields existed must not wipe them from the live article.
    if (live && doc.summary === undefined) {
      const { summary = '', brief = [], topic = '', series = '', part = null, cover: image = '' } = (await readLive(id)) || {};
      doc = { ...doc, summary, brief, topic, series, part, cover: image };
    }
    loading = true;
    current = { id, sha, slug: live?.slug || null, publishedAt: live?.publishedAt || null, version: dirty ? 1 : 0, savedVersion: 0 };
    $('title').value = doc.title;
    $('subtitle').value = doc.subtitle || '';
    $('date').value = doc.date;
    $('summary').value = doc.summary || '';
    countSummary();
    $('brief').value = (doc.brief || []).join('\n');
    $('topic').value = doc.topic || '';
    $('series').value = doc.series || '';
    $('part').value = doc.part || '';
    const unused = TONES.findIndex((_, i) => !published.some((p) => p.tone === i));
    $('tone').value = String(doc.tone ?? live?.tone ?? Math.max(0, unused));
    setCover(/^data:image\//.test(doc.cover || '') ? doc.cover : '');
    for (const key of ['topic', 'series']) $(key + 's').replaceChildren(...[...new Set(published.map((p) => p[key]).filter(Boolean))].map((v) => new Option(v)));
    $('slug').value = live ? live.slug : '';
    $('slug').disabled = !!live;
    $('slug').placeholder = slugify(doc.title);
    editor.commands.setContent(content.clean(doc.html), { emitUpdate: false });
    loading = false;
    $('work').hidden = false;
    $('unpublish').hidden = !live;
    $('view').hidden = !live;
    if (live) $('view').href = `${site.url}p/${live.slug}/`;
    $('publish').textContent = live ? 'Update live article' : 'Publish';
    status(live && !remote && !dirty ? 'Live article. Edits are saved as a draft until you update.' : 'Draft', '');
    drawList();
    if (dirty) save();
  } catch (e) { loading = false; fail(e); }
}

async function dropDraft(id) {
  const file = await gh.read(cfg.drafts, `drafts/${id}.json`);
  if (file) await gh.remove(cfg.drafts, `drafts/${id}.json`, file.sha, 'Remove draft');
  await local('delete', id);
}

const loadSite = async () => JSON.parse((await gh.read(cfg.repo, 'docs/site.json', cfg.branch)).text);

async function busy(label, work) {
  document.body.classList.add('busy');
  status(label);
  try { await work(); } catch (e) { fail(e); } finally { document.body.classList.remove('busy'); }
}

$('publish').onclick = () => busy('Publishing…', async () => {
  if (!$('title').value.trim()) return status('Give the article a title first', 'bad');
  clearTimeout(timer);
  await saving;
  const target = current;
  const now = new Date().toISOString();
  const post = { ...snapshot(), html: content.clean(editor.getHTML()), publishedAt: target.publishedAt || now, updatedAt: now };
  if (!target.slug) {
    for (let base = post.slug, n = 2; published.some((p) => p.slug === post.slug); n++) post.slug = `${base}-${n}`;
  }
  let next;
  await gh.commit(cfg.repo, cfg.branch, `Publish: ${post.title}`, async (head) => {
    const index = await gh.read(cfg.repo, 'docs/posts.json', head);
    const result = await publishFiles(site, index ? JSON.parse(index.text) : [], post, storedPost(head));
    next = result.list;
    return result.files;
  });
  published = next;
  await dropDraft(target.id);
  drafts = drafts.filter((d) => d.id !== target.id);
  current = null;
  await openPost(post.slug);
  status('Published. The live site updates in a minute or two.', 'good');
});

$('unpublish').onclick = () => confirm('Take this article off the site? It will be kept as a private draft.') && busy('Unpublishing…', async () => {
  const slug = current.slug;
  current.version++;
  await save();
  if (current.version !== current.savedVersion) throw new Error('Could not save a draft copy, so nothing was removed');
  await gh.commit(cfg.repo, cfg.branch, `Unpublish: ${slug}`, async (head) => {
    const list = JSON.parse((await gh.read(cfg.repo, 'docs/posts.json', head)).text);
    const gone = list.find((p) => p.slug === slug);
    const rest = list.filter((p) => p.slug !== slug);
    published = rest;
    return { [`docs/posts/${slug}.json`]: null, [`docs/p/${slug}/index.html`]: null, ...Object.fromEntries((gone?.assets || []).map((a) => ['docs/' + a, null])), ...indexFiles(site, rest), ...(await seriesFiles(site, rest, [gone?.series], slug, storedPost(head))) };
  });
  current = null;
  await openPost(slug);
  status('Removed from the site. Kept as a draft.', 'good');
});

$('discard').onclick = () => confirm(current.slug ? 'Throw away your unpublished changes and go back to the live version?' : 'Delete this draft for good?') && busy('Discarding…', async () => {
  clearTimeout(timer);
  await saving;
  const { id, slug } = current;
  current = null;
  await dropDraft(id);
  drafts = drafts.filter((d) => d.id !== id);
  if (slug) await openPost(slug);
  else { $('work').hidden = true; drawList(); status('Draft deleted', 'good'); }
});

$('preview').onclick = () => {
  const post = { ...snapshot(), html: content.clean(editor.getHTML()) };
  const doc = new DOMParser().parseFromString(renderPost(site, post, [...published.filter((p) => p.slug !== post.slug), post]), 'text/html');
  $('preview-title').textContent = post.title || 'Untitled';
  $('preview-body').replaceChildren(document.adoptNode(doc.querySelector('article')));
  $('preview-box').showModal();
};
$('preview-close').onclick = () => $('preview-box').close();

$('settings').onclick = () => {
  for (const key of ['title', 'author', 'tagline']) $('set-' + key).value = site[key] || '';
  $('settings-box').showModal();
};
$('settings-box').onclose = () => $('settings-box').returnValue === 'save' && busy('Updating the whole site…', async () => {
  const next = { ...site };
  for (const key of ['title', 'author', 'tagline']) next[key] = $('set-' + key).value.trim();
  await gh.commit(cfg.repo, cfg.branch, 'Update site settings', async (head) => {
    const index = await gh.read(cfg.repo, 'docs/posts.json', head);
    const list = index ? JSON.parse(index.text) : [];
    const files = { 'docs/site.json': JSON.stringify(next, null, 2) + '\n', ...indexFiles(next, list) };
    for (const p of list) files[`docs/p/${p.slug}/index.html`] = renderPost(next, await storedPost(head)(p.slug), list);
    return files;
  });
  site = next;
  status('Site updated', 'good');
});

$('new').onclick = async () => {
  await openPost('new-' + Date.now().toString(36));
  $('title').focus();
};
$('posts').onclick = (e) => { const b = e.target.closest('button[data-id]'); if (b) openPost(b.dataset.id); };
for (const id of ['title', 'subtitle', 'date', 'slug', 'summary', 'brief', 'topic', 'series', 'part']) $(id).addEventListener('input', changed);
$('disconnect').onclick = async () => {
  await save();
  if (!confirm('Remove the access token from this browser?')) return;
  store.config = null;
  location.reload();
};
addEventListener('beforeunload', (e) => { if (current && current.version !== current.savedVersion) { e.preventDefault(); save(); } });
document.addEventListener('visibilitychange', () => document.hidden && save());

/* ---------- connect ---------- */
async function connect(config) {
  const client = makeGitHub(config.token);
  const need = async (repo, label) => {
    let info;
    try { info = await client.api('GET', `/repos/${repo}`); }
    catch (e) { throw new Error(e.status === 404 ? `The token cannot see the ${label} repository “${repo}”. Check that it exists and is selected in the token.` : e.status === 401 ? 'GitHub rejected the token. Copy it again in full.' : e.message); }
    if (!info.permissions?.push) throw new Error(`The token cannot write to ${repo}. Set “Contents” to “Read and write”.`);
    return info;
  };
  await need(config.repo, 'site');
  if (!(await need(config.drafts, 'drafts')).private) throw new Error(`${config.drafts} is public, so drafts would be visible to anyone. Make it private.`);
  gh = client;
  cfg = config;
  site = await loadSite().catch(() => { throw new Error(`No blog found on branch “${config.branch}”.`); });
  await refreshList();
  $('setup').hidden = true;
  $('app').hidden = false;
  status('Connected', 'good');
}

$('setup-form').onsubmit = async (e) => {
  e.preventDefault();
  const config = { token: $('token').value.trim(), repo: $('repo').value.trim(), branch: $('branch').value.trim(), drafts: $('drafts').value.trim() };
  $('setup-error').textContent = 'Checking…';
  try {
    await connect(config);
    store.config = config;
    $('token').value = '';
    $('setup-error').textContent = '';
  } catch (err) { $('setup-error').textContent = err.message; }
};

for (const key of ['repo', 'branch', 'drafts']) $(key).value = DEFAULT[key];
refreshToolbar();
if (store.config) connect(store.config).catch((e) => { $('setup').hidden = false; $('setup-error').textContent = e.message; for (const key of ['repo', 'branch', 'drafts']) $(key).value = store.config[key]; });
else $('setup').hidden = false;
