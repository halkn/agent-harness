#!/usr/bin/env node
// HTML＋SVG資料の表示を5通りで撮り、構造・重なり・文字の大きさ・コントラスト・テーマの切り替えを検査する。
// 使い方: 作業ディレクトリにコピーしてから node check.js page.html（スクリーンショットは作業ディレクトリに書く）
let chromium;
try {
  ({ chromium } = require('playwright'));
} catch (e) {
  // 未導入を検査の失敗（終了コード1）と区別し、確認を飛ばしたことを呼び出し側が伝えられるようにする。
  console.error('Playwright が見つからない: ' + e.message);
  process.exit(2);
}
const path = require('path');

// 幅1000はPC、390はスマートフォンを想定。
// theme は Claude の画面がルート要素に付ける data-theme（null は付けない場合）。
const cases = [
  { name: '1000-light', w: 1000, scheme: 'light', theme: null },
  { name: '390-light', w: 390, scheme: 'light', theme: null },
  { name: '1000-dark', w: 1000, scheme: 'dark', theme: null },
  { name: '1000-osdark-themelight', w: 1000, scheme: 'dark', theme: 'light' },
  { name: '1000-oslight-themedark', w: 1000, scheme: 'light', theme: 'dark' },
];

// 配色の比較に使う値。body と SVG 内の図形・文字の計算済みの色を集める。
function colorSignature() {
  const cs = (el) => getComputedStyle(el);
  const out = [cs(document.body).color, cs(document.body).backgroundColor, cs(document.documentElement).colorScheme];
  document.querySelectorAll('svg text, svg rect, svg path, svg line, svg polygon').forEach((el) => {
    const s = cs(el);
    out.push(`${s.fill}|${s.stroke}`);
  });
  return out.join(';');
}

function structureIssues() {
  const out = [];
  const bg = getComputedStyle(document.body).backgroundColor;
  if (bg === 'rgba(0, 0, 0, 0)' || bg === 'transparent') out.push('body の背景色が透明');
  document.querySelectorAll('svg').forEach((svg, si) => {
    const n = `図${si + 1}`;
    const fig = svg.closest('figure');
    const cap = fig && fig.querySelector('figcaption');
    const capText = cap ? cap.textContent.trim() : '';
    const label = (svg.getAttribute('aria-label') || '').trim();
    if (!fig) out.push(`${n}: figure で包まれていない`);
    else if (!capText) out.push(`${n}: figcaption がない、または空`);
    if (svg.getAttribute('role') !== 'img') out.push(`${n}: role="img" がない`);
    if (!label) out.push(`${n}: aria-label がない、または空`);
    else if (capText && label !== capText) out.push(`${n}: aria-label と figcaption の文が一致しない`);
    if (svg.querySelector('style, script, foreignObject')) out.push(`${n}: SVG の中に style・script・foreignObject がある`);
  });
  return out;
}

function layoutIssues() {
  const out = [];
  document.querySelectorAll('svg').forEach((svg, si) => {
    const vb = svg.viewBox.baseVal;
    const ts = [...svg.querySelectorAll('text')].map((t) => ({ t: t.textContent.trim(), b: t.getBBox() }));
    ts.forEach(({ t, b }) => {
      if (vb && vb.width && (b.x < vb.x || b.y < vb.y || b.x + b.width > vb.x + vb.width || b.y + b.height > vb.y + vb.height)) out.push(`図${si + 1}: はみ出し「${t}」`);
    });
    for (let i = 0; i < ts.length; i++) for (let j = i + 1; j < ts.length; j++) {
      const a = ts[i].b, c = ts[j].b;
      if (a.x < c.x + c.width && c.x < a.x + a.width && a.y < c.y + c.height && c.y < a.y + a.height) out.push(`図${si + 1}: 重なり「${ts[i].t}」「${ts[j].t}」`);
    }
  });
  return out;
}

// 表示上の文字サイズ。viewBox が縮小されて表示されるときの倍率を掛ける。
function textSizeIssues() {
  const out = [];
  document.querySelectorAll('svg').forEach((svg, si) => {
    const vb = svg.viewBox.baseVal;
    const scale = vb && vb.width ? svg.getBoundingClientRect().width / vb.width : 1;
    svg.querySelectorAll('text').forEach((t) => {
      const px = parseFloat(getComputedStyle(t).fontSize) * scale;
      if (px < 14) out.push(`図${si + 1}: 文字が小さい（表示上 ${px.toFixed(1)}px、14px 未満）「${t.textContent.trim()}」`);
    });
  });
  return out;
}

// 文字は背景と 4.5:1 以上、線・枠線は背景と 3:1 以上。
// 背景は、その要素を内側に含み DOM で先に現れる図形の塗りを重ねて求め、無ければ body の背景色とする。
// 塗りだけの図形（棒グラフの棒など）は検査しない。
function contrastIssues() {
  const out = [];
  const parse = (s) => {
    const m = /^rgba?\((.+)\)$/.exec((s || '').trim());
    if (!m) return null;
    const v = m[1].split(/[\s,/]+/).filter(Boolean).map(Number);
    return v.length >= 3 && v.every((x) => !Number.isNaN(x)) ? { r: v[0], g: v[1], b: v[2], a: v.length > 3 ? v[3] : 1 } : null;
  };
  const over = (f, b) => ({ r: f.r * f.a + b.r * (1 - f.a), g: f.g * f.a + b.g * (1 - f.a), b: f.b * f.a + b.b * (1 - f.a), a: 1 });
  const lum = (c) => {
    const t = [c.r, c.g, c.b].map((x) => { const v = x / 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
    return 0.2126 * t[0] + 0.7152 * t[1] + 0.0722 * t[2];
  };
  const ratio = (a, b) => { const [hi, lo] = [lum(a), lum(b)].sort((x, y) => y - x); return (hi + 0.05) / (lo + 0.05); };
  const page = parse(getComputedStyle(document.body).backgroundColor);
  const pageBg = page && page.a === 1 ? page : { r: 255, g: 255, b: 255, a: 1 };
  document.querySelectorAll('svg').forEach((svg, si) => {
    const n = `図${si + 1}`;
    const vb = svg.viewBox.baseVal;
    const shapes = [...svg.querySelectorAll('rect, circle, ellipse, polygon, path')];
    const inside = (a, b) => a.x <= b.x + 0.5 && a.y <= b.y + 0.5 && a.x + a.width >= b.x + b.width - 0.5 && a.y + a.height >= b.y + b.height - 0.5;
    const bgOf = (el) => {
      const box = el.getBBox();
      let bg = pageBg;
      for (const s of shapes) {
        if (s === el || !(s.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING)) continue;
        const f = parse(getComputedStyle(s).fill);
        if (f && f.a > 0 && inside(s.getBBox(), box)) bg = over(f, bg);
      }
      return bg;
    };
    svg.querySelectorAll('text').forEach((t) => {
      const fg = parse(getComputedStyle(t).fill);
      if (!fg) { out.push(`${n}: 文字の色を解析できない「${t.textContent.trim()}」`); return; }
      const bg = bgOf(t);
      const r = ratio(over(fg, bg), bg);
      if (r < 4.5) out.push(`${n}: 文字のコントラスト ${r.toFixed(2)}:1（4.5:1 未満）「${t.textContent.trim()}」`);
    });
    svg.querySelectorAll('line, polyline, path, rect, circle, ellipse, polygon').forEach((el) => {
      const cs = getComputedStyle(el);
      const stroke = parseFloat(cs.strokeWidth) > 0 ? parse(cs.stroke) : null;
      if (!stroke || stroke.a === 0) return;
      const b = el.getBBox();
      if (vb && b.width >= vb.width - 1 && b.height >= vb.height - 1) return;
      const bg = bgOf(el);
      const r = ratio(over(stroke, bg), bg);
      if (r < 3) out.push(`${n}: 線・枠線のコントラスト ${r.toFixed(2)}:1（3:1 未満）<${el.tagName}>`);
    });
  });
  return out;
}

(async () => {
  const file = process.argv[2];
  const b = await chromium.launch();
  const sig = {};
  const issues = [];
  for (const c of cases) {
    const p = await b.newPage({ viewport: { width: c.w, height: 900 }, colorScheme: c.scheme });
    await p.goto('file://' + path.resolve(file));
    if (c.theme) await p.evaluate((t) => document.documentElement.setAttribute('data-theme', t), c.theme);
    await p.waitForTimeout(800);
    await p.screenshot({ path: `shot-${c.name}-page.png`, fullPage: true });
    const figs = await p.$$('figure');
    for (let i = 0; i < figs.length; i++) await figs[i].screenshot({ path: `shot-${c.name}-fig${i + 1}.png` });
    sig[c.name] = await p.evaluate(colorSignature);
    if (c.name === '1000-light' || c.name === '1000-dark') {
      issues.push(...(await p.evaluate(contrastIssues)).map((m) => `[${c.name}] ${m}`));
    }
    if (c.name === '1000-light' || c.name === '390-light') {
      issues.push(...(await p.evaluate(textSizeIssues)).map((m) => `[${c.name}] ${m}`));
    }
    if (c.name === '1000-light') {
      issues.push(...(await p.evaluate(layoutIssues)), ...(await p.evaluate(structureIssues)));
    }
    if (c.name === '1000-dark') {
      const scheme = await p.evaluate(() => getComputedStyle(document.documentElement).colorScheme);
      if (!scheme.includes('dark')) issues.push('ダーク表示で color-scheme が dark になっていない');
    }
    await p.close();
  }
  await b.close();
  // data-theme の指定が OS の設定より優先されているかを、配色の一致で確かめる
  if (sig['1000-dark'] === sig['1000-light']) issues.push('ダーク用の配色が定義されていない（ライトと同じ色）');
  if (sig['1000-osdark-themelight'] !== sig['1000-light']) issues.push('data-theme="light" のとき、OS がダークだとライトの配色にならない');
  if (sig['1000-oslight-themedark'] !== sig['1000-dark']) issues.push('data-theme="dark" のとき、OS がライトだとダークの配色にならない');
  console.log(issues.length ? issues.join('\n') : '問題: 0件');
  process.exitCode = issues.length ? 1 : 0;
})();
