// claude plugin validate が通してしまい、配った先で黙って壊れる構成を落とす。

import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { cpSync, existsSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { basename, join } from "node:path";
import { test, type TestContext } from "node:test";
import { parse } from "yaml";

const ROOT = join(import.meta.dirname, "..");

// 規範を常駐させる plugin。ここに無い plugin が規範や hook を持つと、起動していない会話にも効く。
const RESIDENT = ["craft"];

// ここに無いフィールドのうち、version は上げるまで利用者に commit が届かなくなり、
// skills などのコンポーネントの指定は既定の置き場所の走査と食い違う。
const ENTRY_FIELDS = ["name", "source", "strict", "description", "author", "homepage", "repository", "license"];

const read = (...path: string[]) => readFileSync(join(...path), "utf8");
const directories = (path: string) =>
  readdirSync(path, { withFileTypes: true })
    .filter((entry) => entry.isDirectory())
    .map((entry) => join(path, entry.name));

const plugins = directories(join(ROOT, "plugins"));
const skills = plugins.map((plugin) => join(plugin, "skills")).filter((path) => existsSync(path)).flatMap(directories);
const entries = JSON.parse(read(ROOT, ".claude-plugin/marketplace.json")).plugins;

test("マーケットプレイスのエントリと plugins/ が 1 対 1 になる", () => {
  assert.deepEqual(
    entries.map((entry) => `${entry.name} ${entry.source}`).sort(),
    plugins.map((plugin) => `${basename(plugin)} ./plugins/${basename(plugin)}`).sort(),
  );
});

for (const entry of entries) {
  test(`${entry.name}: マーケットプレイスのエントリだけをマニフェストにする`, () => {
    // plugin.json が無いのに strict が既定の true だと、claude.ai・Cowork の同期が拒む(anthropics/claude-code#91933)。
    assert.equal(entry.strict, false);
    assert.deepEqual(Object.keys(entry).filter((field) => !ENTRY_FIELDS.includes(field)), []);
    // version の無い plugin.json は claude plugin validate --strict の警告になる。
    assert.ok(!existsSync(join(ROOT, entry.source, ".claude-plugin/plugin.json")), "plugin.json を置かない");
  });
}

for (const skill of skills) {
  test(`${skill.slice(ROOT.length + 1)}: 明示起動だけの skill として読める`, () => {
    // macOS の既定のファイルシステムは大文字小文字を区別せず、skill.md でも開ける。
    assert.ok(readdirSync(skill).includes("SKILL.md"), "SKILL.md が無い");
    const frontmatter = read(skill, "SKILL.md").match(/^---\n(.*?)\n---\n/s);
    assert.ok(frontmatter, "frontmatter が無い");
    const fields = parse(frontmatter[1]);
    assert.equal(fields.name, basename(skill));
    // https://agentskills.io/specification
    assert.match(fields.name, /^(?=.{1,64}$)[a-z0-9]+(-[a-z0-9]+)*$/);
    assert.match(fields.description, /^.{1,1024}$/s);
    assert.equal(fields["disable-model-invocation"], true);
  });
}

test("規範と hook を持つのは、常駐させる plugin だけ", () => {
  const resident = plugins.filter((plugin) => existsSync(join(plugin, "rules.md")) || existsSync(join(plugin, "hooks")));
  assert.deepEqual(resident.map((plugin) => basename(plugin)), RESIDENT);
});

function install(t: TestContext, plugin: string, rules: string): string {
  // パスに空白を入れ、hook のコマンドの引用符が外れたら落ちるようにする。
  const copy = mkdtempSync(join(tmpdir(), "plugin "));
  t.after(() => rmSync(copy, { recursive: true }));
  cpSync(join(plugin, "hooks"), join(copy, "hooks"), { recursive: true });
  writeFileSync(join(copy, "rules.md"), rules);
  return copy;
}

function hookOutput(plugin: string, event: string, env = {}): string {
  const groups = JSON.parse(read(plugin, "hooks/hooks.json")).hooks[event];
  const command = groups?.[0]?.hooks?.[0]?.command;
  // matcher や async が付くと、規範が届かない会話ができる。hook は 1 つだけなので、丸ごと比べる。
  assert.deepEqual(groups, [{ hooks: [{ type: "command", command }] }]);
  const result = spawnSync("sh", ["-c", command], {
    env: { ...process.env, ...env, CLAUDE_PLUGIN_ROOT: plugin },
    encoding: "utf8",
  });
  assert.equal(result.status, 0, result.stderr);
  return result.stdout;
}

const subagentOutput = (rules: string) => ({
  hookSpecificOutput: { hookEventName: "SubagentStart", additionalContext: rules },
});

for (const name of RESIDENT) {
  const plugin = join(ROOT, "plugins", name);

  test(`${name}: rules.md がセッションと subagent の両方に全文届く`, (t) => {
    const rules = read(plugin, "rules.md");
    // hook の出力の上限。超えると、先頭の preview とファイルのパスに置き換わる。
    assert.ok(rules.length <= 10_000, `rules.md が ${rules.length} 字ある`);
    const installed = install(t, plugin, rules);
    assert.equal(hookOutput(installed, "SessionStart"), rules);
    assert.deepEqual(JSON.parse(hookOutput(installed, "SubagentStart")), subagentOutput(rules));
  });

  // awk は POSIXLY_CORRECT の有無で、gsub の置換文字列のバックスラッシュの解釈を変える。
  for (const env of [{}, { POSIXLY_CORRECT: "1" }]) {
    test(`${name}: subagent への JSON は、エスケープの要る文字も渡す ${JSON.stringify(env)}`, (t) => {
      const rules = '# 規範\n\n- `"引用"` と \\ と\tタブ\n';
      const installed = install(t, plugin, rules);
      assert.deepEqual(JSON.parse(hookOutput(installed, "SubagentStart", env)), subagentOutput(rules));
    });
  }
}
