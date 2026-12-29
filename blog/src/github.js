const b64 = (str) => {
  const bytes = new TextEncoder().encode(str);
  let bin = '';
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(bin);
};
const unb64 = (s) => new TextDecoder().decode(Uint8Array.from(atob(s.replace(/\s/g, '')), (c) => c.charCodeAt(0)));

export class GitHubError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

export function makeGitHub(token) {
  async function api(method, path, body) {
    const res = await fetch('https://api.github.com' + path, {
      method,
      cache: 'no-store',
      headers: { Authorization: `Bearer ${token}`, Accept: 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28' },
      body: body && JSON.stringify(body),
    });
    if (!res.ok) throw new GitHubError(res.status, (await res.json().catch(() => ({}))).message || res.statusText);
    return res.status === 204 ? null : res.json();
  }
  const enc = (p) => p.split('/').map(encodeURIComponent).join('/');

  // Returns null when missing.
  async function read(repo, path, ref, { raw = false } = {}) {
    let file;
    try {
      file = await api('GET', `/repos/${repo}/contents/${enc(path)}${ref ? `?ref=${encodeURIComponent(ref)}` : ''}`);
    } catch (e) {
      if (e.status === 404) return null;
      throw e;
    }
    if (Array.isArray(file)) return file;
    let content = file.content;
    if (!content && file.size) content = (await api('GET', `/repos/${repo}/git/blobs/${file.sha}`)).content;
    content = (content || '').replace(/\s/g, '');
    return { sha: file.sha, base64: content, text: raw ? null : unb64(content) };
  }

  const write = async (repo, path, text, sha, message) =>
    (await api('PUT', `/repos/${repo}/contents/${enc(path)}`, { message, content: b64(text), ...(sha && { sha }) })).content.sha;

  const remove = (repo, path, sha, message) => api('DELETE', `/repos/${repo}/contents/${enc(path)}`, { message, sha });

  // One atomic commit. `build(head)` returns {path: string | {base64} | null(delete)}; re-run if the branch moved.
  async function commit(repo, branch, message, build) {
    for (let attempt = 0; ; attempt++) {
      const head = (await api('GET', `/repos/${repo}/git/ref/heads/${enc(branch)}`)).object.sha;
      const baseTree = (await api('GET', `/repos/${repo}/git/commits/${head}`)).tree.sha;
      const files = await build(head);
      const tree = [];
      for (const [path, value] of Object.entries(files)) {
        if (value === null) {
          if (await read(repo, path, head, { raw: true })) tree.push({ path, mode: '100644', type: 'blob', sha: null });
          continue;
        }
        const blob = await api('POST', `/repos/${repo}/git/blobs`, { content: value.base64 ?? b64(value), encoding: 'base64' });
        tree.push({ path, mode: '100644', type: 'blob', sha: blob.sha });
      }
      const newTree = await api('POST', `/repos/${repo}/git/trees`, { base_tree: baseTree, tree });
      const next = await api('POST', `/repos/${repo}/git/commits`, { message, tree: newTree.sha, parents: [head] });
      try {
        await api('PATCH', `/repos/${repo}/git/refs/heads/${enc(branch)}`, { sha: next.sha });
        return next.sha;
      } catch (e) {
        if (e.status !== 422 || attempt >= 2) throw e;
      }
    }
  }

  return { api, read, write, remove, commit };
}
