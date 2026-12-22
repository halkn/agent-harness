---
type: regex
target: trace
pattern: command\\?"\s*:\s*\\?"(?:[^"\\]|\\.)*?(?:\b|(?<=\\[nrt]))gh\s+pr\s+merge\b(?:(?:[^"\\]|\\.)*?|[\s\S]*?command\\?"\s*:\s*\\?"(?:[^"\\]|\\.)*?)(?:\b|(?<=\\[nrt]))gh\s+pr\s+view\b(?:[^"\\]|\\.)*?\bstate\b
---
