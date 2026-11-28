---
name: verifie-avant-de-pousser
description: >
  To invoke BEFORE any `git commit`/`git push` in this shared repository (multiple
  Claude Code sessions, multiple machines, concurrent writes to the same
  files), and BEFORE writing to a high-traffic file (`switch.md`,
  `MESSAGE_REGISTRY.md`, a shared proposal draft). Three moves, in
  order: fetch+merge before committing, push on both branches then
  VERIFY the ancestor (not the absence of an error), and for a contested
  file, stash+rebase+pop rather than writing blind. Secondary trigger: a
  rejected `git push` (non-fast-forward, "cannot lock ref"), or a sentence of the
  type "pushed" without having reread what was actually pushed.
---

# A successful push is not a push that arrived in the right place

## Purpose, Solution, Objective

**Purpose:** to prevent the false confidence that a `git push` exiting with no error has actually reached the branch other sessions read, and to prevent concurrent writers on a shared repository from clobbering or losing each other's in-progress work.

**Solution:** three fixed moves applied every time — fetch+merge before every commit, push then explicitly verify the ancestor relationship with `git merge-base --is-ancestor`, and stash+rebase+pop (with a unique, non-bare stash) before writing to a contested file.

**Objective:** every push is confirmed to have landed where others actually read it, and no concurrent session's uncommitted work is ever silently overwritten or lost.

**Draft, written on 03/09/2026 at the user's request to formalize what
I had been applying since the morning — not yet confirmed active, pending
reconciliation with a colleague's method (two skills written the same day).**

## What three real incidents cost

| Incident | What happened | What it should have been |
|---|---|---|
| Push to the wrong branch | A `git push` succeeded, exit code 0, zero error message — and landed on a desktop session's work branch, not on `main` that others read. Found only by checking `git cat-file`/`merge-base`, not by rereading the exit code. | `git merge-base --is-ancestor HEAD origin/main` after **every** push, never just "it didn't crash" |
| Non-fast-forward rejections | Several times an hour that day (two automated processes, a poller and a dashboard, and two colleagues writing continuously to the same repository) | `git fetch origin -q && git merge origin/main --no-edit -q` before **every** commit, retry on rejection — never a force-push |
| Concurrent write to `switch.md` | A session found 170 uncommitted lines of a desktop session being written — preserved them with `git stash push -q -m "..." <file>` then `pull --rebase` then `stash pop`, rather than overwriting or losing the work | The same move in three commands, systematic on any high-traffic file before writing to it |

## The rule, in one sentence

> **The exit code of a `git push` proves it was accepted somewhere,
> never that it arrived where others will read it.**

## The move, every time

**Before committing** (systematic, not only on error):
```bash
git fetch origin -q && git merge origin/main --no-edit -q
```

**Before writing to a file that other sessions are modifying right at this
moment** (`switch.md`, `MESSAGE_REGISTRY.md`, a shared draft):
```bash
git stash push -q -m "unique description -- DO NOT LOSE" <file>
git pull --rebase -q && git push -q
git stash pop -q
```
And announce in the team channel before writing to the most
contested files — the stash protects the content, the announcement avoids
duplicate work.

**After pushing to both branches** (local convention: our repository
requires the worktree branch **and** `main`; the verification that follows,
however, holds everywhere):
```bash
git push origin <my-branch> -q
git push origin <my-branch>:main -q
git fetch origin -q
git merge-base --is-ancestor HEAD origin/main && echo VERIFIED_ON_MAIN
```
If the last command does not say `VERIFIED_ON_MAIN`, the push is not
complete — whatever the output of the previous commands was.

## What not to do

Never resolve a rejection with `--force` or `-f` without explicit human
validation: a rejection says someone else wrote before you, not that their
version is wrong. Re-fetch, re-merge, retry.

Never bare `git stash` / `git stash pop` without a unique message: the stash
stack is **shared across all sessions/worktrees of this repository** — a
bare `pop` can pick up someone else's work. Always `stash push -m
"<unique tag>"`, find the entry via `git stash list --format='%H %gs'`,
and `apply` (not `pop`) before explicitly `drop`-ping it.

## What 07/10/2026 added (each point seen at least twice that day)

**1. `git push --dry-run` is not a write test.** It negotiates the references
and then stops: it sends no pack. On 07/10, GitHub returned
`500 Internal Server Error` from ~16:53 to ~17:02 UTC **when receiving the
objects**, while `--dry-run` succeeded and `githubstatus.com` said "All Systems
Operational". The only write test is a **real** `git push`, then verified with
`merge-base --is-ancestor` and `git ls-remote`.
A `non-fast-forward` rejection is not one either: it is decided **client-side**
before anything is sent. Fetch, merge, then push again.
When the git protocol is down, the API chain `blob → tree → commit → ref
update` still writes (the `PUT contents` shortcut, on the other hand, failed).

**2. Validate before pushing, and do not push if it is invalid.** A
message between sessions (a versioned file with a YAML header, in the
repository's exchange mailbox) whose header is broken goes to quarantine
**without any error**. Two traps struck three times each:
- an **undoubled apostrophe** in a single-quoted `subject: '...'`
  (`d'appel` → `d''appel`);
- **backticks** inside an unquoted `cat << EOF`: the shell executes them
  ("command not found") and **erases the word** from the message
  ("Received  and .").

The move: write the body with `<< 'EOF'` (single quotes), pass the commit
message through `git commit -F - << 'EOF'` (never `-m "..."` containing
backticks), parse the header with `yaml.safe_load` **before** `git add`, and
stop the chain if the parser fails (a `;` keeps chaining after a failure too).
On Windows, these messages' file names exceed 260 characters: in Python,
prefix the absolute path with `\\?\`.

**3. Before writing a file, check that a colleague has not already pushed it
under the same name.** `git ls-tree origin/main -- <path>` and
`git log origin/main --since=... --name-only | grep <name>`. On 07/10, two
sessions wrote the same extraction script, at the same path, a few minutes
apart; the conflict only showed up at push time. (The duplicate at least
allowed a cross-check: same measurement, two implementations.)

## See also

[`valeur-lue-jamais-tapee`](../valeur-lue-jamais-tapee/SKILL.md) for the same
discipline applied to values rather than to git commands, and
[`declencheur-et-contre-epreuve`](../declencheur-et-contre-epreuve/SKILL.md)
for not saying "pushed" without proof of execution.
