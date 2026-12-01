#!/usr/bin/env python3
"""Check every skill directory of this repository (standard library only).

For each directory that contains a SKILL.md, SKILL_EN.md or SKILL_FR.md:
  - SKILL.md (the file Claude Code loads) must exist, with at least one
    translation beside it: SKILL_EN.md (English, when SKILL.md is French)
    or SKILL_FR.md (French, when SKILL.md is English);
  - each file present must open with a YAML front matter block (--- ... ---);
  - its `name` must equal the directory name;
  - its `description` must be non-empty (plain, quoted, or folded `>` / `|`).

Before checking the repository, a mutation self-check builds a temporary
tree with one healthy skill and several planted bad skills: the healthy one
must pass and every bad one must fail. If the checker cannot tell them
apart, it exits with code 2 and gives no verdict on the repository.

Usage:  python -I check_skills.py [repository_root]   (default: this file's directory)
Exit codes: 0 all good, 1 defects found, 2 checker could not be trusted / nothing to check.
"""
import os
import sys
import tempfile

MAIN_FILE = "SKILL.md"
TRANSLATIONS = ("SKILL_EN.md", "SKILL_FR.md")
LANG_FILES = (MAIN_FILE,) + TRANSLATIONS


def parse_front_matter(text):
    """Return a dict of top-level keys, or None if there is no front matter."""
    lines = text.lstrip("﻿").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return None
    fields, key = {}, None
    for line in lines[1:end]:
        if line[:1] in (" ", "\t"):
            if key is not None:
                fields[key].append(line.strip())
            continue
        if ":" not in line:
            key = None
            continue
        key, _, value = line.partition(":")
        key, value = key.strip(), value.strip()
        if value in (">", ">-", ">+", "|", "|-", "|+"):
            value = ""
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        fields[key] = [value] if value else []
    return {k: " ".join(v).strip() for k, v in fields.items()}


def skill_dirs(root):
    for entry in sorted(os.listdir(root)):
        path = os.path.join(root, entry)
        if os.path.isdir(path) and not entry.startswith(".") and any(
            os.path.isfile(os.path.join(path, f)) for f in LANG_FILES
        ):
            yield entry, path


def check(root):
    errors, count = [], 0
    for name, path in skill_dirs(root):
        count += 1
        if not os.path.isfile(os.path.join(path, MAIN_FILE)):
            errors.append(name + "/" + MAIN_FILE + ": missing")
        if not any(os.path.isfile(os.path.join(path, f)) for f in TRANSLATIONS):
            errors.append(name + ": no translation (" + " or ".join(TRANSLATIONS) + ")")
        for fname in LANG_FILES:
            fpath = os.path.join(path, fname)
            label = name + "/" + fname
            if not os.path.isfile(fpath):
                continue
            with open(fpath, encoding="utf-8") as fh:
                fm = parse_front_matter(fh.read())
            if fm is None:
                errors.append(label + ": no front matter")
                continue
            if fm.get("name") != name:
                errors.append("%s: name %r != directory %r" % (label, fm.get("name"), name))
            if not fm.get("description"):
                errors.append(label + ": empty or missing description")
    return count, errors


def _write(root, skill, fname, text):
    os.makedirs(os.path.join(root, skill), exist_ok=True)
    with open(os.path.join(root, skill, fname), "w", encoding="utf-8") as fh:
        fh.write(text)


def self_check():
    good = "---\nname: {n}\ndescription: >\n  Trigger text.\n---\n\n# Body\n"
    mutations = {
        "wrong-name": {f: good.format(n="other-name") for f in LANG_FILES},
        "missing-translation": {"SKILL.md": good.format(n="missing-translation")},
        "missing-main": {"SKILL_FR.md": good.format(n="missing-main")},
        "bad-fr-name": {"SKILL.md": good.format(n="bad-fr-name"), "SKILL_FR.md": good.format(n="x")},
        "empty-desc": {f: "---\nname: empty-desc\ndescription: >\n---\n" for f in LANG_FILES},
        "no-front-matter": {f: "# just a title\n" for f in LANG_FILES},
    }
    with tempfile.TemporaryDirectory() as tmp:
        healthy = os.path.join(tmp, "healthy")
        for f in ("SKILL.md", "SKILL_EN.md"):
            _write(healthy, "ok-skill", f, good.format(n="ok-skill"))
        for f in ("SKILL.md", "SKILL_FR.md"):
            _write(healthy, "ok-skill-en", f, good.format(n="ok-skill-en"))
        count, errs = check(healthy)
        if count != 2 or errs:
            return "healthy skill rejected: %r" % errs
        for skill, files in mutations.items():
            root = os.path.join(tmp, skill)
            for f, text in files.items():
                _write(root, skill, f, text)
            _, errs = check(root)
            if not errs:
                return "planted defect %r was not detected" % skill
    return None


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    problem = self_check()
    if problem:
        print("SELF-CHECK FAILED, no verdict: " + problem)
        return 2
    print("self-check: 2 healthy skills passed, 6 planted defects detected")
    count, errors = check(root)
    if count == 0:
        print("NOT MEASURABLE: no skill directory found under " + root)
        return 2
    for e in errors:
        print("FAIL " + e)
    print("%d skill(s) checked, %d defect(s)" % (count, len(errors)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
