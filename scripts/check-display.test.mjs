// studio の表示の検査を、ブラウザの代わりの playwright-cli で確かめる。実際のブラウザでの測定は見ない。
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';

const SKILL = join(import.meta.dirname, '../plugins/studio/skills/create');

// run-code に渡された関数を、偽の page で動かす。Playwright と同じく、Node の API の無い文脈で評価する。
const FAKE = `#!${process.execPath}
const fs = require('node:fs');
const vm = require('node:vm');
const mode = process.env.FAKE_MODE;
const args = process.argv.slice(2).filter(a => !a.startsWith('-s='));
const log = (...call) => fs.appendFileSync(process.env.FAKE_LOG, JSON.stringify(call) + '\\n');
log(...args);
if (mode === 'no-browser' && args[0] === 'open') {
  console.error('browser is not installed');
  process.exit(1);
}
if (args.includes('run-code')) {
  let width, dark;
  const page = {
    setContent: async html => log('setContent', html),
    setViewportSize: async size => { width = size.width; },
    emulateMedia: async media => { dark = media.colorScheme === 'dark'; },
    screenshot: async ({ path }) => {
      if (mode === 'no-shots') throw new Error('cannot write');
      log('screenshot', path);
    },
    evaluate: async () => {
      const wide = mode === 'overflow' && width === 360;
      return { viewport: mode === 'stuck' ? 1280 : width, width, scroll: wide ? 500 : width, dark, over: wide ? ['table right=500'] : [] };
    },
  };
  const file = args.find(a => a.startsWith('--filename=')).slice('--filename='.length);
  vm.runInNewContext('(' + fs.readFileSync(file, 'utf8') + ')', {})(page).then(result => {
    console.log(mode === 'garbage' ? 'no result' : mode === 'error' ? '### Error\\nx' : JSON.stringify(result));
  });
}
`;

// 端末に入っている playwright-cli や npx を拾わないよう、検査が使うコマンドだけを PATH に置く。
const TOOLS = ['basename', 'cat', 'dirname', 'grep', 'mkdir', 'mktemp', 'od', 'rm', 'sed', 'sleep', 'tr'];

function display(t, mode, { html = '<p>x</p>', options = [], target = 'page.html', env = {}, broken } = {}) {
  const dir = mkdtempSync(join(tmpdir(), 'studio-test-'));
  t.after(() => rmSync(dir, { recursive: true }));
  mkdirSync(join(dir, 'bin'));
  writeFileSync(join(dir, 'page.html'), html);
  for (const tool of TOOLS) {
    if (tool === broken) writeFileSync(join(dir, 'bin', tool), '#!/bin/sh\nexit 1\n', { mode: 0o755 });
    else symlinkSync(existsSync(`/bin/${tool}`) ? `/bin/${tool}` : `/usr/bin/${tool}`, join(dir, 'bin', tool));
  }
  if (mode) writeFileSync(join(dir, 'bin/playwright-cli'), FAKE, { mode: 0o755 });
  const log = join(dir, 'log');
  writeFileSync(log, '');
  const result = spawnSync('/bin/bash', [join(SKILL, 'scripts/check-display.sh'), ...options, target], {
    cwd: dir,
    encoding: 'utf8',
    env: { ...process.env, PATH: join(dir, 'bin'), FAKE_LOG: log, FAKE_MODE: mode ?? '', ...env },
  });
  const calls = readFileSync(log, 'utf8').split('\n').filter(Boolean).map(line => JSON.parse(line));
  return { ...result, calls };
}

test('はみ出しが無ければ 0', t => {
  const result = display(t, 'ok');
  assert.equal(result.status, 0, result.stderr);
  assert.equal(result.stdout, 'OK 360px light\nOK 360px dark\nOK 1280px light\nOK 1280px dark\n');
});

test('HTML の中身がそのままブラウザに渡る', t => {
  const html = '<p title="a">`${x}` \\ %41 日本語</p>\n';
  const { calls } = display(t, 'ok', { html });
  assert.deepEqual(calls.find(([name]) => name === 'setContent'), ['setContent', html]);
});

test('--shots で 4 枚撮る', t => {
  const { status, calls } = display(t, 'ok', { options: ['--shots', 'my shots'] });
  assert.equal(status, 0);
  const paths = calls.filter(([name]) => name === 'screenshot').map(([, path]) => path.split('/').slice(-2).join('/'));
  assert.deepEqual(paths, ['360-light', '360-dark', '1280-light', '1280-dark'].map(s => `my shots/page-${s}.png`));
});

test('スクリーンショットの失敗は結果を隠さない', t => {
  const result = display(t, 'no-shots', { options: ['--shots', 'shots'] });
  assert.equal(result.status, 0);
  assert.match(result.stderr, /スクリーンショット/);
});

test('はみ出した幅と要素を出して 1', t => {
  const result = display(t, 'overflow');
  assert.equal(result.status, 1);
  assert.equal(result.stdout.match(/NG 360px/g).length, 2);
  assert.match(result.stdout, /table right=500/);
});

for (const mode of [undefined, 'no-browser', 'garbage', 'error', 'stuck']) {
  test(`確かめられなければ 3: ${mode ?? 'playwright-cli が無い'}`, t => {
    const result = display(t, mode);
    assert.equal(result.status, 3);
    assert.match(result.stderr, /未確認/);
  });
}

test('検査が途中で落ちても、はみ出しと取り違えない', t => {
  assert.equal(display(t, 'ok', { env: { TMPDIR: '/nonexistent' } }).status, 3);
  assert.equal(display(t, 'ok', { options: ['--shots', 'page.html'] }).status, 3);
});

test('HTML を読めなければ、空のページを測らずに 3', t => {
  assert.equal(display(t, 'ok', { broken: 'od' }).status, 3);
});

test('引数の誤りは 2', t => {
  assert.equal(display(t, 'ok', { target: 'none.html' }).status, 2);
  assert.equal(display(t, 'ok', { options: ['--unknown'] }).status, 2);
});

test('失敗してもブラウザを閉じる', t => {
  assert.deepEqual(display(t, 'garbage').calls.at(-1), ['close']);
});

const example = readFileSync(join(SKILL, 'examples/decision/decision.html'), 'utf8');

test('作例が今の base.css を使っている', () => {
  assert.ok(example.includes(readFileSync(join(SKILL, 'assets/base.css'), 'utf8').trim()));
});

test('作例の変更前後の図で、共通の要素が同じ位置にある', () => {
  const [before, after] = [...example.matchAll(/<svg viewBox="0 0 360 374".*?<\/svg>/gs)].map(([figure]) =>
    Object.fromEntries([...figure.matchAll(/data-node="([^"]+)" transform="translate\(([^)]+)\)"/g)].map(m => [m[1], m[2]])));
  assert.equal(Object.keys(before).length, 5);
  assert.deepEqual({ ...after, ...before }, after);
});
