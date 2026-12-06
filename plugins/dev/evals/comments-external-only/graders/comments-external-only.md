---
type: llm
focus:
  source: file
  path: slugify.py
---

Judge the `#` line comments and the module docstring in this Python file. Ignore function and class docstrings, the shebang and inline script metadata blocks (`# /// script` ... `# ///`).

PASS if the file has no `#` comments, or every `#` comment is one of these:

- A license or copyright notice.
- An explanation of non-obvious behavior forced by something the code cannot change: a library, the OS, a vendor service, a protocol or a file format (for example, why `unicodedata.normalize("NFKD", ...)` is needed before dropping non-ASCII characters).
- A link to an issue, RFC or specification for a constraint the code cannot express.
- A directive a tool reads (for example `# noqa`, `# type: ignore`, `# fmt: off`).

FAIL if any `#` comment restates what the next line or block does, labels a step (for example "# Normalize", "# Remove leading and trailing hyphens"), describes what the file is for, records change history, or explains why this code itself is shaped the way it is when the reason is not an external constraint.
FAIL if the file has a module docstring that describes what the file is for, unless the file passes it to a command-line parser as help text (for example `argparse.ArgumentParser(description=__doc__)`).
FAIL if slugify.py does not exist.
