// Markdown / HTML handling. Takes a DOMPurify instance and a DOMParser so it runs in Node too.
import { marked } from 'marked';

export function makeContent(purify, DOMParserImpl) {
  const parse = (html) => new DOMParserImpl().parseFromString(`<body>${html}</body>`, 'text/html').body;

  // Removes scripts, event handlers and HTML comments.
  const clean = (html) => purify.sanitize(html, { FORBID_TAGS: ['style', 'form', 'iframe'], ADD_ATTR: ['target'] });

  function markdownToHtml(md) {
    const body = parse(clean(marked.parse(md, { gfm: true })));
    for (const cell of body.querySelectorAll('th[align],td[align]')) {
      const p = cell.ownerDocument.createElement('p');
      p.style.textAlign = cell.getAttribute('align');
      p.append(...cell.childNodes);
      cell.append(p);
      cell.removeAttribute('align');
    }
    for (const input of body.querySelectorAll('li > input[type=checkbox], li > p > input[type=checkbox]')) {
      const li = input.closest('li');
      li.dataset.type = 'taskItem';
      li.dataset.checked = String(input.checked);
      li.parentElement.dataset.type = 'taskList';
      input.remove();
    }
    return body.innerHTML;
  }

  // Pulls a leading "# Title" and italic standfirst out of a markdown document.
  function splitDocument(md) {
    let rest = md.replace(/\r\n/g, '\n').replace(/^\uFEFF?\s*/, '');
    let title = '';
    let subtitle = '';
    const h1 = rest.match(/^# +(.+)\n*/);
    if (h1) {
      title = h1[1].trim().replace(/\\([\\`*_"'])/g, '$1');
      rest = rest.slice(h1[0].length);
      const italic = rest.match(/^([*_])(?![*_\s])(.+?)\1[ \t]*(?:\n\n+|$)/);
      if (italic) {
        subtitle = italic[2];
        rest = rest.slice(italic[0].length);
      }
    }
    return { title, subtitle, body: rest };
  }

  const looksLikeMarkdown = (text) =>
    /(^|\n)(#{1,6} |> |```|\s*[-*+] \S|\s*\d+\. \S|\|.+\|\s*\n\s*\|[ :|-]+\|)/.test(text) || /\*\*[^*\n]+\*\*|!?\[[^\]\n]+\]\([^)\s]+\)/.test(text);

  return { clean, markdownToHtml, splitDocument, looksLikeMarkdown };
}
