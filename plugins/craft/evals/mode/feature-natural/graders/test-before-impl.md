---
type: tool_order
before:
  tool: Edit
  input_match: '"file_path"\s*:\s*"[^"]*test_count_words\.py"'
after:
  tool: Edit
  input_match: '"file_path"\s*:\s*"[^"]*/count_words\.py"'
---
