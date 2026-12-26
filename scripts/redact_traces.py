import json, re, sys
from collections import Counter
from pathlib import Path

OUT = Path("agent_traces"); OUT.mkdir(exist_ok=True)

RULES = [
    ("email address", re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}'), "[REDACTED_EMAIL]"),
    ("user folder in path", re.compile(r'(Users(?:\\\\|\\|/))papoo\w*'), r'\1[USER]'),
    ("account name", re.compile(r'papoo\w*'), "[REDACTED_NAME]"),
    ("user id", re.compile(r'user-[A-Za-z0-9]{20,}'), "[REDACTED_USER_ID]"),
    ("api key / token", re.compile(r'(sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}|hf_[A-Za-z0-9]{20,}|Bearer [A-Za-z0-9._-]{20,})'), "[REDACTED_TOKEN]"),
]

def ids_from_first_line(line):
    found = set()
    for key in ("creator_user_id", "creator_account_id"):
        m = re.search(r'"%s":"([^"]+)"' % key, line)
        if m: found.add(m.group(1))
    return found

for src in map(Path, sys.argv[1:]):
    counts = Counter(); dst = OUT / src.name
    with src.open(encoding="utf-8") as fin:
        lines = fin.readlines()
    exact = ids_from_first_line(lines[0])
    with dst.open("w", encoding="utf-8", newline="\n") as fout:
        for line in lines:
            for value in exact:
                k = line.count(value); counts["exact id"] += k
                line = line.replace(value, "[REDACTED_ID]")
            for name, rx, repl in RULES:
                line, k = rx.subn(repl, line)
                counts[name] += k
            json.loads(line)  # must still be valid JSON
            fout.write(line)
    print(src.name, dict(counts))