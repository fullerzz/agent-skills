import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createMarkdownRenderer } from 'vitepress';
import { docsNotices } from './docs-notices.mjs';

const root = new URL('../', import.meta.url);
const read = (path) => readFileSync(new URL(path, root), 'utf8');
const markdown = await createMarkdownRenderer(fileURLToPath(root));
const headingIds = (source) => new Set(
  [...markdown.render(source).matchAll(/<h[1-6]\b[^>]*\bid="([^"]+)"/g)].map((match) => match[1]),
);

test('reference anchors must be rendered headings, not prose or fenced examples', () => {
  assert.deepEqual(headingIds('## Real {#real}\n\nProse {#prose}\n\n```md\n## Fake {#fake}\n```'), new Set(['real']));
});

test('every installed skill and routed playbook has a user reference anchor', () => {
  const workflow = headingIds(read('docs/reference/workflow-skills.md'));
  const principles = headingIds(read('docs/reference/principles.md'));
  const playbooks = headingIds(read('docs/reference/playbooks.md'));
  for (const entry of readdirSync(fileURLToPath(new URL('skills/', root)), { withFileTypes: true })) {
    if (!entry.isDirectory()) continue;
    if (!existsSync(new URL(`skills/${entry.name}/SKILL.md`, root))) continue;
    const page = entry.name.startsWith('principle-') ? principles : workflow;
    assert.ok(page.has(entry.name), `Missing skill reference: ${entry.name}`);
  }
  for (const file of readdirSync(fileURLToPath(new URL('skills/z-mode/playbooks/', root)))) {
    if (!file.endsWith('.md')) continue;
    const id = `playbook-${file.slice(0, -3)}`;
    assert.ok(playbooks.has(id), `Missing playbook reference: ${id}`);
  }
});

test('published docs ship license texts and the personal-use policy without an edit invitation', () => {
  execFileSync(process.execPath, [fileURLToPath(new URL('node_modules/vitepress/bin/vitepress.js', root)), 'build', 'docs'], {
    cwd: fileURLToPath(root),
    encoding: 'utf8',
    env: { ...process.env, DOCS_BASE: '/' },
  });
  const notices = read('docs/.vitepress/dist/third-party-notices.txt');
  for (const source of [
    'LICENSE',
    'skills/ketchup/references/HUMANLAYER-LICENSE.txt',
    'skills/pr/references/MATT-POCOCK-LICENSE.txt',
    'node_modules/@fontsource/ibm-plex-mono/LICENSE',
    'node_modules/@fontsource-variable/schibsted-grotesk/LICENSE',
    'node_modules/vitepress/LICENSE',
  ]) {
    assert.ok(notices.includes(read(source).trim()), `Missing full notice: ${source}`);
  }
  assert.ok(notices.includes('@vue/runtime-core@'), 'Missing Vue runtime notice');
  const home = read('docs/.vitepress/dist/index.html');
  const noticeLink = home.match(/<footer\b[\s\S]*?<a href="([^"]+)">License notices<\/a>/)?.[1];
  assert.ok(noticeLink, 'Missing footer notice download link');
  for (const route of ['/', '/guide/', '/hosts/codex']) {
    assert.equal(new URL(noticeLink, `https://docs.example${route}`).pathname, '/third-party-notices.txt');
  }
  for (const content of [read('README.md'), home]) {
    assert.ok(content.includes('do not accept external issues or pull requests'));
    assert.ok(content.includes('do not provide user support'));
  }
  assert.ok(!read('docs/.vitepress/dist/guide/index.html').includes('Edit this page on GitHub'));
});

test('Pages builds keep navigation, assets, and notices under the repository subpath', () => {
  const base = '/agent-skills/';
  execFileSync(process.execPath, [fileURLToPath(new URL('node_modules/vitepress/bin/vitepress.js', root)), 'build', 'docs'], {
    cwd: fileURLToPath(root),
    encoding: 'utf8',
    env: { ...process.env, DOCS_BASE: base },
  });
  const dist = new URL('docs/.vitepress/dist/', root);
  const rendered = name => readFileSync(new URL(`${name}.html`, dist), 'utf8');
  for (const [page, anchor, callers] of [
    ['archive/obsidian-validation', 'obsidian-mvp', ['hosts/codex', 'hosts/claude-code', 'hosts/hermes', 'guide/04-long-work']],
    ['guide/01-setup', 'obsidian-recovery', ['guide/04-long-work', 'reference/workflow-skills']],
    ['guide/01-setup', 'obsidian-removal', ['reference/workflow-skills']],
    ['guide/04-long-work', 'continue-in-another-host', ['index']],
  ]) {
    assert.ok(rendered(page).includes(`id="${anchor}"`), `Missing ${page}#${anchor}`);
    for (const caller of callers) {
      const from = new URL(`${base}${caller}`, 'https://docs.example');
      const links = [...rendered(caller).matchAll(/href="([^"]+)"/g)].map(([, href]) => new URL(href, from).href);
      const target = new URL(`${base}${page}#${anchor}`, from);
      assert.ok(links.includes(target.href), `${caller} must link to ${target.href}`);
    }
  }
  for (const file of readdirSync(dist, { recursive: true }).filter(file => file.endsWith('.html'))) {
    const html = readFileSync(new URL(file, dist), 'utf8');
    for (const [, url] of html.matchAll(/(?:href|src)="(\/[^\"]*)"/g)) {
      if (url.startsWith('//')) continue;
      assert.ok(url.startsWith(base), `${file} escapes Pages base: ${url}`);
      const target = decodeURIComponent(url.slice(base.length).split(/[?#]/)[0]);
      assert.ok(
        [target, `${target}.html`, `${target}/index.html`].some(candidate => existsSync(new URL(candidate, dist))),
        `${file} links to missing output: ${url}`,
      );
    }
    assert.ok(html.includes(`href="${base}logo.svg"`), `${file} has no favicon`);
    if (file === 'index.html') assert.ok(html.includes(`href="${base}third-party-notices.txt"`));
  }
});

test('notice generation refuses missing and empty license texts, including loaded CSS', () => {
  const fixture = mkdtempSync(path.join(os.tmpdir(), 'docs notices '));
  try {
    const directory = path.join(fixture, 'node_modules', 'fixture-font');
    mkdirSync(directory, { recursive: true });
    writeFileSync(path.join(directory, 'package.json'), JSON.stringify({ name: 'fixture-font', version: '1.0.0' }));
    const context = {
      getModuleIds: () => [path.join(directory, 'font.css')],
      getModuleInfo: () => ({ isIncluded: false }),
    };
    const generate = () => docsNotices().generateBundle.call(context);
    assert.throws(generate, /Missing license text for fixture-font@1.0.0/);
    writeFileSync(path.join(directory, 'LICENSE'), '');
    assert.throws(generate, /Empty license text for fixture-font@1.0.0/);
  } finally {
    rmSync(fixture, { recursive: true, force: true });
  }
});
