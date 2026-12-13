#!/usr/bin/env python3
"""Checks SPEC.md against its own rules (§0): chapters are numbered in order, clauses are numbered
<chapter>.<n> in order within their chapter, and every clause that says **must** or **must not**
names, in brackets, the conformance case that covers it. Exit 1 with each finding."""
import re
import sys

text = open(sys.argv[1] if len(sys.argv) > 1 else 'SPEC.md', encoding='utf-8').read()
findings = []
chapter = None
last_clause = 0
clause_text = {}
current = None
for n, line in enumerate(text.splitlines(), 1):
    h = re.match(r'^## (\d+)\. ', line)
    if h:
        number = int(h.group(1))
        if chapter is not None and number != chapter + 1:
            findings.append(f'{n}: chapter {number} follows chapter {chapter}')
        chapter, last_clause, current = number, 0, None
        continue
    c = re.match(r'^(\d+)\.(\d+) ', line)
    if c and chapter is not None:
        ch, k = int(c.group(1)), int(c.group(2))
        if ch != chapter:
            findings.append(f'{n}: clause {ch}.{k} in chapter {chapter}')
        elif k != last_clause + 1:
            findings.append(f'{n}: clause {ch}.{k} follows {ch}.{last_clause}')
        last_clause, current = k, (n, f'{ch}.{k}')
        clause_text[current] = line
        continue
    if current and line.strip() and not line.startswith(('#', '|', '>', '```')):
        clause_text[current] += ' ' + line.strip()
    elif not line.strip():
        current = None
for (n, ident), body in clause_text.items():
    if '**must' in body and not re.search(r'\[[A-Z][A-Z0-9-]*(?:[,;] ?[A-Z][A-Z0-9-]*)*\]', body):
        findings.append(f'{n}: clause {ident} says must and names no conformance case')
for f in findings:
    print(f)
print(f'{len(clause_text)} clauses, {len(findings)} finding(s)')
sys.exit(1 if findings else 0)
