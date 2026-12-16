"""Audit the Git index or full commit history for secrets and local-only files."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SECRET_PATTERN = re.compile(
    r"eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]+\.|"
    r"AIza[0-9A-Za-z_-]{35}|"
    r"sk-(?:proj-)?[A-Za-z0-9_-]{20,}|"
    r"(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})|"
    r"[Cc]:[\\/]Users[\\/]|/[U]sers/|/home/[A-Za-z0-9_-]+/"
)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def private_values():
    values = []
    local_cfg = ROOT / "config.local.json"
    if local_cfg.exists():
        cfg = json.loads(local_cfg.read_text(encoding="utf-8-sig"))
        for k, v in cfg.items():
            if isinstance(v, str) and len(v) > 8 and not (
                k == "tile_source" and v in {"auto", "google", "cesium_ion"}
            ):
                values.append(v)
    for name in ("CESIUM_ION_TOKEN", "GOOGLE_MAPS_API_KEY", "SECRET_WORLD_GOOGLE_MAPS_API_KEY"):
        val = os.environ.get(name, "")
        if val:
            values.append(val)
    return [v.casefold() for v in values if v]


def forbidden_path(name):
    lower = name.lower()
    path = Path(lower)
    return (
        ".local." in path.name
        or path.name == ".env"
        or path.name.startswith(".env.")
        or path.suffix in {".pem", ".key", ".log"}
    )


def private_content(data, values):
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return True
    emails = re.findall(r"[A-Za-z0-9_.+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})", text)
    private_email = any(
        domain.lower() not in {"users.noreply.github.com", "example.com", "example.org", "example.net"}
        for domain in emails
    )
    return bool(
        private_email
        or SECRET_PATTERN.search(text)
        or any(v in text.casefold() for v in values)
    )


def audit(history=False):
    values = private_values()
    bad = set()
    entries = set()
    commits = git("rev-list", "--all").decode().splitlines() if history else []

    for commit in commits:
        meta = git("show", "-s", "--format=%an%x00%ae%x00%cn%x00%ce%x00%B", commit)
        fields = meta.decode("utf-8").split("\0", 4)
        public_email = r"[A-Za-z0-9+_.-]+@users\.noreply\.github\.com"
        if private_content(meta, values) or not all(
            re.fullmatch(public_email, fields[i]) for i in (1, 3)
        ):
            bad.add("commit metadata " + commit[:12])
        for entry in git("ls-tree", "-r", "-z", commit).split(b"\0"):
            if not entry:
                continue
            record, name = entry.split(b"\t", 1)
            mode, kind, oid = record.decode().split()
            if kind != "blob" or mode == "120000":
                bad.add(name.decode("utf-8"))
            else:
                entries.add((name.decode("utf-8"), oid))

    if not history:
        for entry in git("ls-files", "--stage", "-z").split(b"\0"):
            if not entry:
                continue
            record, name = entry.split(b"\t", 1)
            mode, oid, stage = record.decode().split()
            if mode in ("120000", "160000") or stage != "0":
                bad.add(name.decode("utf-8"))
            else:
                entries.add((name.decode("utf-8"), oid))

    checked = {}
    for name, oid in sorted(entries):
        if forbidden_path(name):
            bad.add(name)
            continue
        if oid not in checked:
            checked[oid] = private_content(git("cat-file", "blob", oid), values)
        if checked[oid]:
            bad.add(name)

    if bad:
        raise SystemExit("Public tree check failed (values redacted): " + ", ".join(sorted(bad)))

    scope = f"{len(commits)} commits across all refs" if history else "entire index"
    print(f"Public tree check passed: {len(entries)} file versions, {scope}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", action="store_true", help="Audit all commits and metadata")
    audit(parser.parse_args().history)
