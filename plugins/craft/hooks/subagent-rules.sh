#!/bin/sh
# SubagentStart は SessionStart と違い、プレーンテキストの stdout を context に入れず、
# hookSpecificOutput.additionalContext の JSON だけを受け取る。
# https://code.claude.com/docs/en/hooks#subagentstart
set -eu

awk '
BEGIN { printf "{\"hookSpecificOutput\":{\"hookEventName\":\"SubagentStart\",\"additionalContext\":\"" }
{
  gsub(/\\/, "\\\\")
  gsub(/"/, "\\\"")
  gsub(/\t/, "\\t")
  gsub(/\r/, "\\r")
  printf "%s\\n", $0
}
END { print "\"}}" }
' "${CLAUDE_PLUGIN_ROOT}/rules.md"
