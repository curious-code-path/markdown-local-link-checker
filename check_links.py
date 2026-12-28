"""Check simple local links in Markdown files."""
import argparse
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

LINK = re.compile(r"\[[^\]]*\]\(([^\s)]+)(?:\s+[^)]*)?\)")

def check(file):
    issues = []
    content = file.read_text(encoding="utf-8")
    for number, line in enumerate(content.splitlines(), 1):
        for target in LINK.findall(line):
            url = urlsplit(target)
            if url.scheme or url.netloc or not url.path or url.path.startswith("/"):
                continue
            if not (file.parent / unquote(url.path)).exists():
                issues.append((number, target))
    return issues

def main():
    parser = argparse.ArgumentParser(description="Check local Markdown links")
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    files = []
    for path in args.paths:
        files.extend(path.rglob("*.md") if path.is_dir() else [path])
    broken = False
    for file in sorted(set(files)):
        try:
            issues = check(file)
        except (OSError, UnicodeError) as exc:
            print(f"{file}: {exc}")
            broken = True
            continue
        for line, target in issues:
            print(f"{file}:{line}: missing {target}")
            broken = True
    return int(broken)

if __name__ == "__main__":
    raise SystemExit(main())
    
