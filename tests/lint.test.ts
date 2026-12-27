// 外部のコマンドで見る検査。1 行が 1 つの検査になる。

import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { existsSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

const ROOT = join(import.meta.dirname, "..");
// plugin.json の無い plugin を渡すと、claude はこの 3 つだけを読み、どれも無いと manifest が無いとして落ちる。
const VALIDATED = ["skills", "agents", "commands"];
const PLUGINS = readdirSync(join(ROOT, "plugins")).filter((name) =>
  VALIDATED.some((directory) => existsSync(join(ROOT, "plugins", name, directory))),
);

const COMMANDS = [
  "rumdl check .",
  // --markdown が無いと Markdown の frontmatter を見ない。ryl format は構文エラーを飛ばして 0 で終わる。
  "ryl check --markdown .",
  "ryl format --check --markdown .",
  // マーケットプレイスの検証は plugin の中の skill を見ないので、plugin ごとにも回す。
  "claude plugin validate --strict .",
  ...PLUGINS.map((name) => `claude plugin validate --strict plugins/${name}`),
];

for (const command of COMMANDS) {
  test(command, () => {
    const [file, ...args] = command.split(" ");
    const env = { ...process.env, CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC: "1" };
    const result = spawnSync(file, args, { cwd: ROOT, env, encoding: "utf8" });
    assert.ifError(result.error);
    assert.equal(result.status, 0, `\n${result.stdout}${result.stderr}`);
  });
}
