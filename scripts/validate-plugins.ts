// マーケットプレイスと各 plugin を claude plugin validate --strict で検証する。
// マーケットプレイスの検証は skill を見ないので、plugin ごとにも回す。
import { spawnSync } from "node:child_process";
import { existsSync, readdirSync } from "node:fs";
import { join } from "node:path";

// plugin.json の無いディレクトリでは、この 3 つがどれも無いと manifest が無いとしてエラーになる。
const VALIDATED = ["skills", "agents", "commands"];

const plugins = readdirSync("plugins", { withFileTypes: true })
  .filter((entry) => entry.isDirectory())
  .map((entry) => join("plugins", entry.name))
  .filter((dir) => VALIDATED.some((name) => existsSync(join(dir, name))));

let failed = false;
for (const target of [".", ...plugins]) {
  const { status, error } = spawnSync("npx", ["--no-install", "claude", "plugin", "validate", "--strict", target], {
    stdio: "inherit",
    env: { ...process.env, CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC: "1" },
  });
  if (error) console.error(`${target}: claude を起動できない: ${error.message}`);
  if (status !== 0) failed = true;
}
process.exit(failed ? 1 : 0);
