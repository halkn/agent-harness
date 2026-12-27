// studio の表示の検査を、ブラウザの代わりの playwright-cli で確かめる。実際のブラウザでの測定は見ない。

import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test, type TestContext } from "node:test";

const SKILL = join(import.meta.dirname, "../plugins/studio/skills/create");
const SCRIPT = join(SKILL, "scripts/check-display.py");
// PATH を代わりの playwright-cli だけにして回すので、python3 は実体のパスで呼ぶ。
const PYTHON = execFileSync("python3", ["-c", "import sys; print(sys.executable)"], { encoding: "utf8" }).trim();

const FAKE = `#!${process.execPath}
const fs = require("node:fs");
const { FAKE_LOG: log, FAKE_MODE: mode } = process.env;
const args = process.argv.slice(2).filter((arg) => !arg.startsWith("-s="));
fs.appendFileSync(log, JSON.stringify(args) + "\\n");
const fail = (message) => { console.error(message); process.exit(1); };
if (mode === "no-browser" && args[0] === "open") fail("browser is not installed");
if (args.some((arg) => arg.startsWith("file:"))) console.log('### Error\\nAccess to "file:" protocol is blocked.');
if (mode === "no-shots" && args[0] === "screenshot") fail("cannot write");
if (args[0] === "--raw" && args[1] === "eval") {
  const calls = fs.readFileSync(log, "utf8").trim().split("\\n").map((line) => JSON.parse(line));
  const last = (name) => calls.findLast((call) => call[0] === name)[1];
  const width = Number(last("resize"));
  const wide = mode === "overflow" && width === 360;
  console.log(mode === "garbage" ? "no result" : JSON.stringify({
    viewport: mode === "stuck" ? 1280 : width,
    width,
    scroll: wide ? 500 : width,
    dark: last("set-color-scheme") === "dark",
    over: wide ? ["table right=500"] : [],
  }));
}
`;

function setup(t: TestContext) {
  const dir = mkdtempSync(join(tmpdir(), "check-display-"));
  t.after(() => rmSync(dir, { recursive: true }));
  const bin = join(dir, "bin");
  const log = join(dir, "log");
  const page = join(dir, "page.html");
  mkdirSync(bin);
  writeFileSync(page, "<p>x</p>");
  return {
    dir,
    page,
    calls: (): string[][] => readFileSync(log, "utf8").trim().split("\n").map((line) => JSON.parse(line)),
    // mode が null なら playwright-cli を置かない。
    run(mode: string | null = "ok", args = [page]) {
      if (mode !== null) writeFileSync(join(bin, "playwright-cli"), FAKE, { mode: 0o755 });
      const env = { ...process.env, PATH: bin, FAKE_LOG: log, FAKE_MODE: mode ?? "" };
      return spawnSync(PYTHON, [SCRIPT, ...args], { env, encoding: "utf8" });
    },
  };
}

const count = (text: string, part: string) => text.split(part).length - 1;

test("はみ出しが無ければ、4 通りとも OK で 0 を返す", (t) => {
  const result = setup(t).run();
  assert.equal(result.status, 0, result.stderr);
  assert.equal(count(result.stdout, "OK"), 4);
});

test("ページの中身をそのままブラウザに渡す", (t) => {
  const { page, run, calls } = setup(t);
  const html = '<p title="a">`${x}` \\ 日本語</p>\n';
  writeFileSync(page, html);
  assert.equal(run().status, 0);
  const code = calls().find((call) => call.includes("run-code"))?.at(-1);
  assert.equal(JSON.parse(code?.match(/setContent\((.*)\)$/)?.[1] ?? "null"), html);
});

test("スクリーンショットを撮れなくても、検査の結果は返す", (t) => {
  const { dir, page, run } = setup(t);
  const result = run("no-shots", ["--shots", join(dir, "shots"), page]);
  assert.equal(result.status, 0);
  assert.match(result.stderr, /スクリーンショット/);
});

test("はみ出したら、幅と要素を示して 1 を返す", (t) => {
  const result = setup(t).run("overflow");
  assert.equal(result.status, 1);
  assert.equal(count(result.stdout, "NG 360px"), 2);
  assert.match(result.stdout, /table right=500/);
});

for (const mode of [null, "no-browser", "garbage", "stuck"]) {
  test(`確かめられないときは、失敗でなく未確認の 3 を返す: ${mode ?? "playwright-cli が無い"}`, (t) => {
    const result = setup(t).run(mode);
    assert.equal(result.status, 3);
    assert.match(result.stderr, /未確認/);
  });
}

test("ファイルが無ければ 2 を返す", (t) => {
  const { dir, run } = setup(t);
  assert.equal(run("ok", [join(dir, "none.html")]).status, 2);
});

test("途中で失敗してもブラウザを閉じる", (t) => {
  const { run, calls } = setup(t);
  run("garbage");
  assert.deepEqual(calls().at(-1), ["close"]);
});

const EXAMPLE = readFileSync(join(SKILL, "examples/decision/decision.html"), "utf8");

test("作例は今の base.css を使っている", () => {
  assert.ok(EXAMPLE.includes(readFileSync(join(SKILL, "assets/base.css"), "utf8").trim()));
});

test("作例の 2 つの図は、共通の要素を同じ位置に置く", () => {
  const figures = [...EXAMPLE.matchAll(/<svg viewBox="0 0 360 374".*?<\/svg>/gs)].map(([figure]) =>
    [...figure.matchAll(/data-node="([^"]+)" transform="translate\(([^)]+)\)"/g)].map(([, node, at]) => `${node} ${at}`),
  );
  assert.equal(figures.length, 2);
  const [before, after] = figures;
  assert.equal(before.length, 5);
  assert.deepEqual(before.filter((node) => !after.includes(node)), []);
});
