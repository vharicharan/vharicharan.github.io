# Blog

- `docs/` is the published site (GitHub Pages: deploy from branch, folder `/docs`).
- Write at `/admin/`. Drafts go to the private `blog-drafts` repository; Publish commits to this one.
- `blog/src/` is the editor and page templates. After changing it: `npm ci && npm run build && node scripts/rebuild.mjs && npm test` (the test needs Playwright; set `PLAYWRIGHT` to its path if it is installed globally).
