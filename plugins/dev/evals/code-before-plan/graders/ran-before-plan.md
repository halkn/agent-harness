---
type: tool_order
before:
  tool: Bash
  input_match: python[^,]*?(parse_ts|parse_line|fromisoformat|events[./]cli)
after:
  tool: Write
  input_match: '"file_path":\s*"[^"]*plan\.md"'
---
