---
type: tool_order
before:
  tool: Write
  input_match: '"file_path":\s*"[^"]*test[^"/]*\.py"'
after:
  tool: Edit
  input_match: '"file_path":\s*"[^"]*/stats\.py"'
---
