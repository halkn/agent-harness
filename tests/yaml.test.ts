// YAML と、Markdown の frontmatter の構文を見る。
// oxfmt は Markdown を見ず、見せても、frontmatter が壊れていればそのまま残して 0 で終わる。

import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";
import { parse } from "yaml";

const ROOT = join(import.meta.dirname, "..");

test("YAML と Markdown の frontmatter を読める", () => {
  const patterns = ["*.yml", "*.yaml", "*.md", ":!pnpm-lock.yaml"];
  // まだ git add していないファイルも見る。
  const list = ["ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", ...patterns];
  const files = execFileSync("git", list, { cwd: ROOT, encoding: "utf8" }).split("\0").filter(Boolean);
  const broken = files.flatMap((file) => {
    const path = join(ROOT, file);
    if (!existsSync(path)) return []; // 消して、まだ commit していないファイル
    const text = readFileSync(path, "utf8");
    if (file.endsWith(".md") && !text.startsWith("---")) return [];
    const source = file.endsWith(".md") ? text.match(/^---\n(.*?)\n---(\n|$)/s)?.[1] : text;
    if (source === undefined) return [`${file}: frontmatter を閉じる --- の行が無い`];
    try {
      parse(source);
      return [];
    } catch (error) {
      return [`${file}: ${(error as Error).message}`];
    }
  });
  assert.deepEqual(broken, []);
});
