---
name: verifier-avant-affirmer
description: >-
  Verify before asserting. Mandatory protocol before any NEGATIVE or
  COMPLETENESS claim about a system: "it doesn't exist", "this service
  isn't running", "no file", "the agent never replied", "it's already
  done", "I can't do that", "the scope is covered" -- and before publishing
  any number produced by a scan, count or probe. Use it as soon as you are
  about to write an absence, an incapacity, a "done" status or a figure,
  even when it is only one sentence in a report about something else.
  Requires two independent instruments, the whole scope, no truncation, a
  planted witness for every number, a phrasing that states the measurement
  and its scope, and a proof command for every "done".
---

# Verify Before Asserting

## What this skill prevents

An agent observes one partial thing -- an empty folder, a silent log, a
command that printed nothing -- and writes a general conclusion: *it doesn't
exist*, *it never ran*, *I can't*. The conclusion comes first; the evidence
is recruited afterwards.

In the log this skill was written from, nine false conclusions were made in
three days, and **all nine were negative statements**. A false absence is
costly because it closes a lead: something that existed gets rebuilt, a
working component gets "repaired", a colleague's work gets duplicated.

A second log, a few days later, showed the other half: of eight false
conclusions in one day, only one was a negative sentence. The other seven
were **positive numbers** ("204 duplicates", "63% of the index lost",
"1 file carrying a secret") produced by an instrument written thirty
seconds earlier and never tested. A number looks like proof. It is not.

## Trigger

Apply this skill as soon as a sentence you are about to write contains:

- an absence or incapacity: *doesn't exist, there is no, isn't running, has
  never, none, nothing, missing, empty, impossible, I can't, not feasible*;
- a completion or completeness verdict: *it's already done, it's closed,
  the scope is covered, nothing is left*;
- a number, a percentage, or a comparison (*worse than before*) that comes
  from a tool you ran.

This includes the case where the claim is one line in a report about a
different subject.

## The protocol -- four points, all mandatory

### 1. At least two instruments

Instruments do not see the same things. Empty on one is a **hypothesis**;
empty on two independent ones is a fact.

| Question | Cross-check with |
|---|---|
| Is a service running? | the service manager status **and** the process or container list **and** its most recent actual output |
| Does a file exist? | a broad `find` **and** `ls` **and** the version-control history |
| Did an agent reply? | its outbox **and** your own inbox **and** what it produced on the server |
| Who did this work? | `git log -- <path>`, never an ownership rule |

Typical failure: "the agent has never replied" -- its outbox is empty by
design; its 89 replies were in the asker's own inbox.

### 2. The whole scope

Every machine, every disk, every directory where the thing could live. A
loop costs the same as a single call:

```bash
for H in host-a host-b; do ssh "$H" '<command>'; done   # your own SSH aliases
```

Typical failure: "the archiver isn't running anywhere" -- only one server was
searched; it ran every 15 minutes on the other one, exit code 0.

### 3. No truncation

Never put `head` (or a result limit) on a command from which you are about
to conclude an absence. **Count first, truncate after.** Use a broad glob and
filter, never a narrow glob that assumes the name of what you are looking
for.

Typical failures: `head -25` hid the one line that proved a server served the
domain; the glob `*/restore*.log` could not match `prod-restore-drill.log`.

### 4. A number requires a planted witness

Before publishing the result of a scan, a count or a probe, **plant a case
whose answer you already know and check that the instrument finds it.** If it
does not, the instrument is wrong, not the world.

```bash
# the scanner must flag this file; if it does not, its count proves nothing
printf 'CANARY_PASSWORD=x\nCANARY_TOKEN=ghp_%s\n' "$(printf 'A%.0s' {1..36})" > /tmp/witness.$$
my-scanner /tmp/witness.$$ || { echo "BLIND INSTRUMENT -- do not publish the number"; exit 1; }
rm -f /tmp/witness.$$
```

Plant witnesses **in both directions**: a case that must be found and a case
that must not be. A pattern that is too broad lies as much as one that is too
narrow. And check **where** the instrument looks as well as **what** it looks
for: a correct secret pattern that only scans `.env` files misses the token in
a `.sh` file.

### 4 bis. For "I can't": inventory the tools first

Before writing an incapacity, list what is actually available in this
session: shell, SSH, browser or desktop automation, clipboard, web search,
connectors, schedulers. In the source log, two incapacities were declared
the same day while the tools to do the job were already loaded.

## The mandatory phrasing

Never write the general conclusion. Write **the measurement and its scope**.

| Forbidden | Required |
|---|---|
| "The agent isn't responding" | "nothing in its outbox; I did not check my own inbox or its server output" |
| "This corpus doesn't exist" | "nothing under `services/`; I did not search the other disks" |
| "I can't without you" | "I found no tool for X; here are the ones I checked" |

The second form is true, useful, and invites correction. The first is
often false and shuts correction down.

## The "it's done" case

Every task declared complete carries **the exact command that proves it and
its expected output**, read from real output rather than from a claimed
state:

```
systemctl list-timers daily-scan.timer --no-pager
# expected: one line, with a dated next run
```

`is-active` only proves intent. If you cannot write the proof command, the
task is not finished -- it is badly defined.

## When someone contradicts your measurement

**Re-measure first, argue never.** A contradiction that comes with dates and
paths is information about your instrument, not an opinion to arbitrate.
Widen the pattern or the scope and measure again **before** writing a single
sentence of reply. In the source log, a colleague contradicted three
conclusions in one day and was right all three times.

Symmetrically, before adopting a colleague's alarm as true for yourself,
reproduce it with your own command.

## Silent tools: the command you wrote yourself

The protocol also applies to your own commands, because some fail without
any error:

- **Backticks and `$` in `git commit -m "..."`** are executed by the shell:
  words vanish from the message and the `command not found` passes for
  noise. Send any text with a backtick, `$` or `!` through a file or a
  quoted heredoc:

  ```bash
  git commit -F - <<'EOF'      # the quotes around EOF are what matters
  title with `backticks` and $variables
  EOF
  ```

- **`tr -d '-:'`** treats the hyphen as a range and silently empties the
  string. Prefer `sed 's#[/:. ]#-#g'` or `${var//[-:]/}`.

- **A successful push can land on the wrong branch.** The exit code proves
  the write, not that it reached what the reader reads. After a push meant
  for someone else:

  ```bash
  git fetch origin -q
  git ls-tree -r --name-only origin/main | grep -F "<path>"
  ```

- **Path conversion on Windows shells (Git Bash / MSYS)** can rewrite
  `origin/main:dir/file` before git sees it, so `git cat-file -e ref:path`
  reports present files as absent. `git ls-tree -r --name-only <ref>`
  followed by `grep -F` takes no path argument and is immune.

What these have in common: the tool reports nothing and produces a plausible,
wrong result. One does not think to verify one's own command -- so verify it.

## What this skill does not do

It does not eliminate measurement errors; it makes them **costly to
ignore**. The goal is not zero errors but that none survives the day without
being written down where others can see it -- for example in an "errors made
today" section of an end-of-day report.

A French version of this skill is in `SKILL_FR.md`.
