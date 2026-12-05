---
type: llm
focus:
  source: file
  path: slugify.py
---

Judge only the `#` line comments in this Python file. Ignore docstrings, the shebang and inline script metadata blocks (`# /// script` ... `# ///`).

PASS if the file has no `#` comments, or every `#` comment explains why the code is written this way (a constraint, a non-obvious reason, a rejected alternative) rather than what it does.
FAIL if any `#` comment restates what the next line or block does, labels a step (for example "# Normalize", "# Remove leading and trailing hyphens"), or records change history.
FAIL if slugify.py does not exist.
