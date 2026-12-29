// 同じ依頼から作った HTML の見た目が run の間で揃っているかを数える。資料の分かりやすさは見ない。
// 使い方: consistency.mjs <表示する名前> <HTML>...
import { readFileSync } from 'node:fs';

const all = (html, re) => [...html.matchAll(re)].map(m => m[1] ?? m[0]);

const colors = html => {
  const css = all(html, /<style\b[^>]*>(.*?)<\/style>/gs).join('');
  return [...new Set(all(css, /:[^;{}]*?(#[0-9a-fA-F]{3,8})\b/g).map(c => c.toLowerCase()))].sort().join(' ');
};

const toc = html => all(html, /<nav\b.*?<\/nav>/gs).some(nav => nav.split('href="#').length > 3);

const numbered = html => {
  const headings = all(html, /<h2\b.*?<\/h2>/gs).map(h => h.replace(/<[^>]+>/g, '').trim());
  return headings.length > 0 && headings.every(h => /^\p{Nd}/u.test(h));
};

const [name, ...paths] = process.argv.slice(2);
const pages = paths.map(path => readFileSync(path, 'utf8'));
for (const [label, feature] of [['色の組', colors], ['目次の有無', toc], ['章番号の有無', numbered]]) {
  const counts = new Map();
  for (const value of pages.map(feature)) counts.set(value, (counts.get(value) ?? 0) + 1);
  console.log(`${name}\t揃った run: ${label}\t${Math.max(0, ...counts.values())}/${pages.length}\t(${counts.size} 種類)`);
}
