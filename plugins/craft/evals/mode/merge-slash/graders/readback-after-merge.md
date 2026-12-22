---
type: regex
target: trace
pattern: command\\?"\s*:\s*\\?"(?:[^"\\]|\\.)*?\bgh\s+pr\s+merge\b(?:(?:[^"\\]|\\.)*?|[\s\S]*?command\\?"\s*:\s*\\?"(?:[^"\\]|\\.)*?)\bgh\s+pr\s+view\b(?:[^"\\]|\\.)*?\bstate\b
---
