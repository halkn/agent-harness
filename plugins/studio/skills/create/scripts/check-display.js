// check-display.sh が playwright-cli の run-code に渡す関数。1 つの関数の式として読まれるので、末尾に ; を付けない。
// run-code の中では Node の API(require・Buffer など)を使えない。
// 戻り値は「終了コード/stdout/stderr」。出力は encodeURIComponent で包み、シェルが JSON を解かずに読めるようにする。
async (page, { html, shots }) => {
  // スクロールできる枠(.table など)や svg の中の要素は、ページをはみ出させないので除く。
  // overflow: hidden は、はみ出しを隠して読めなくするだけなので除く理由にしない。
  const measure = () => {
    const width = document.documentElement.clientWidth;
    const clipped = el => {
      for (let p = el.parentElement; p && p !== document.body; p = p.parentElement)
        if (['auto', 'scroll'].includes(getComputedStyle(p).overflowX)) return true;
      return Boolean(el.ownerSVGElement);
    };
    const over = [...document.body.querySelectorAll('*')]
      .filter(el => el.getBoundingClientRect().right > width + 1 && !clipped(el))
      .map(el => {
        const name = el.id ? '#' + el.id : el.classList.length ? '.' + el.classList[0] : '';
        return el.tagName.toLowerCase() + name + ' right=' + Math.round(el.getBoundingClientRect().right);
      });
    return {
      viewport: innerWidth, width, scroll: document.documentElement.scrollWidth,
      dark: matchMedia('(prefers-color-scheme: dark)').matches, over: over.slice(0, 5),
    };
  };

  const out = [];
  const err = [];
  let status = 0;
  try {
    await page.setContent(html);
    for (const width of [360, 1280]) {
      for (const scheme of ['light', 'dark']) {
        await page.setViewportSize({ width, height: 900 });
        await page.emulateMedia({ colorScheme: scheme });
        const result = await page.evaluate(measure);
        if (result.viewport !== width || result.dark !== (scheme === 'dark'))
          throw new Error(`指定した表示にならない: 幅 ${result.viewport}px・dark=${result.dark}`);
        if (shots) {
          const path = `${shots}-${width}-${scheme}.png`;
          await page.screenshot({ path, fullPage: true })
            .catch(e => err.push(`スクリーンショットを撮れない: ${path}: ${e.message}`));
        }
        if (result.scroll > result.width || result.over.length) {
          status = 1;
          out.push(`NG ${width}px ${scheme}: 横にはみ出す: ${result.over.join(', ') || `scrollWidth=${result.scroll}`}`);
        } else {
          out.push(`OK ${width}px ${scheme}`);
        }
      }
    }
  } catch (e) {
    status = 3;
    err.push(`未確認: 表示を確かめられない: ${e.message}`);
  }
  const pack = lines => encodeURIComponent(lines.map(line => line + '\n').join(''));
  return `${status}/${pack(out)}/${pack(err)}`;
}
