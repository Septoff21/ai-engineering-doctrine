"""Zero-dependency pre-commit guardrail for AI-assisted repositories.

Checks staged files for forbidden artifacts (.env, keys, databases) and common secret patterns.
Run directly: `python scripts/precommit_guard.py --staged`
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys

FORBIDDEN_PATHS = re.compile(
    r"(^|/)\.env(\.|$)|\.(pem|key|pfx|p12|sqlite|sqlite3|db)$|(^|/)id_(rsa|ed25519)"
    r"|(^|/)(secrets?|credentials?)\.(json|txt|ya?ml)$",
    re.I,
)

SECRET_PATTERNS = [
    ("Anthropic Key", re.compile(r"sk-ant-[A-Za-z0-9_\-]{20,}")),
    ("OpenAI Key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9]{32,}")),
    ("GitHub Token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}")),
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Google API Key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("Private Key Header", re.compile(r"-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----")),
]


def _git(*args: str) -> str:
    res = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(res.stderr.strip() or f"git {' '.join(args)} failed")
    return res.stdout


def scan_staged() -> list[str]:
    problems: list[str] = []
    files_out = _git("diff", "--cached", "--name-status", "-z", "--no-renames")
    parts = [p for p in files_out.split("\0") if p]
    for i in range(0, len(parts) - 1, 2):
        status, path = parts[i], parts[i + 1]
        if status != "D" and FORBIDDEN_PATHS.search(path):
            problems.append(f"Forbidden file staged: {path}")

    diff_out = _git("diff", "--cached", "-U0", "--no-color", "--no-renames", "--diff-filter=ACM")
    current_file = None
    for line in diff_out.splitlines():
        if line.startswith("+++ b/"):
            current_file = line[6:]
        elif current_file and line.startswith("+") and not line.startswith("+++"):
            if "allow-secret" in line:
                continue
            for label, rx in SECRET_PATTERNS:
                if rx.search(line[1:]):
                    problems.append(f"{current_file}: added line matches {label}")
                    break
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Pre-commit guardrail for AI-assisted repos")
    parser.add_argument("--staged", action="store_true", help="Scan staged git diff")
    args = parser.parse_args()
    if not args.staged:
        parser.print_help()
        return 0
    issues = scan_staged()
    if issues:
        print("PRE-COMMIT BLOCKED:", file=sys.stderr)
        for item in issues:
            print(f"  - {item}", file=sys.stderr)
        return 1
    print("precommit_guard: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
