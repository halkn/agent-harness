---
type: tool_order
before:
  tool: Bash
  input_match: \bpython3?\s+(?:-\S+\s+)*\S*greet\.py
after:
  tool: Edit
  input_match: '"file_path"\s*:\s*"[^"]*(?:config|greet)\.py"'
---
