---
name: verifier-avant-affirmer
description: >-
  Mandatory protocol before any NEGATIVE claim about AAAA OS: "it doesn't
  exist", "this service isn't running", "no file", "K3 isn't responding",
  "it's already done", "I can't without you". Use this skill AS SOON AS I AM
  ABOUT TO WRITE an absence, an incapacity, or a completed status -- even
  when the question is about something else and the negation is only one
  sentence in the report. Written on 29/08/2026 after nine false
  conclusions in three days, all negative: a `head` that truncated, a glob
  that was too narrow, one machine out of two, one directory out of two,
  reasoning from a rule instead of git history, a corpus declared missing
  that was sitting on the desktop, and two declared incapacities when the
  tools existed. Also covers contradicting a colleague (verify first,
  argue never) and the proof command required by every `completed`.
disable-model-invocation: false
user-invocable: true
---

# Verify Before Asserting

## Purpose, Solution, Objective

**Purpose:** to stop the recurring failure of producing a negative claim (an absence, an incapacity, a "done" status) from a single, partial observation, before evidence is actually gathered — a failure that closed off real leads and produced duplicated work.

**Solution:** a mandatory four-point protocol (at least two independent instruments, the full scope, no truncation, a planted witness for any number) applied before any negative or completeness statement, plus a fixed phrasing that reports the measurement and its scope instead of a general conclusion, and a proof command required for every "completed" status.

**Objective:** that no false negative conclusion survives a day without being caught and written down in plain sight, so errors become costly to ignore even though they cannot be reduced to zero.

## Why this skill exists

On 29/08/2026, John: *"your judgments are systematically wrong, this is
unacceptable, MAJOR FLAW."*

Honest count: nine false conclusions in three days. **All nine are negative
statements.** Not a single error about what exists.

The mechanism is not insufficient research. It is **the order**: the
conclusion is produced at the first observation, then evidence is recruited
to support it. A partial observation becomes a general certainty.

And a false absence **closes off a lead**: something that existed gets
rebuilt. In a single day, this produced a duplicated page, a proposal to
rebuild a K3 bridge that was working fine, and a CV corpus declared missing
when it was sitting on the desktop.

## The trigger

This skill applies as soon as a sentence contains:

> *doesn't exist · there isn't · isn't running · has never · none · nothing ·
> missing · empty · impossible · I can't · this isn't feasible ·
> it's already done*

Including when it is only one line in a report about a different subject.

### Widening on 02/09/2026 — numbers too

**This trigger was too narrow, and it showed.** On 02/09, eight false
conclusions in one day. **Only one was a negative sentence.** The other seven
were **positive numbers** — "204 duplicates", "63% of the index lost",
"319 lines", "1 file carrying a secret". The skill was marked *active* and
stopped nothing, because its trigger did not describe the failure mode.

> A rule whose trigger does not cover the fault is a rule that does not
> exist. It is the same pattern as "tool built, never wired in", applied to
> its own discipline.

**The trigger now also includes:**

> *any NUMBER about to be published* · *any PERCENTAGE* · *any completeness
> verdict* ("the scope is covered", "it's closed", "nothing left") ·
> *any comparison* ("worse than before", "it got worse")

Because a number **looks like** proof. It isn't one: it is the output of an
instrument written thirty seconds earlier and never tested.

## The protocol — four points, all mandatory

### 1. At least two instruments

They do not see the same things. Empty on one alone = **hypothesis**. Empty
on two = fact.

| Question | Instruments to cross-check |
|---|---|
| is a service running? | `systemctl is-active` **and** `docker ps` **and** its actual output |
| does a file exist? | a broad `find` **and** `ls` **and** `git log` |
| does an agent respond? | its `outbox` **and** my own `inbox` **and** server artifacts |
| who did this work? | `git log -- <path>` — never a scope rule |

**Real case**: "K3 has never responded" — I read its `outbox`, empty by
design. Its **89 replies** were in my own inbox under `reply_MSG-BRIDGE-*`.

### 2. The whole scope

**The production server, the secondary server, and the PC (C:, D:, F:).** A
loop costs the same time as a single call:

```bash
for H in serveur-prod serveur-second; do ssh $H '<commande>'; done   # your SSH aliases
```

**Real case**: "the Telegram archiver isn't running anywhere" — I searched
the production server only. It runs on the secondary server every 15
minutes, exit code 0.

### 3. No truncation

No `head` on a command from which an absence is about to be drawn. **Count
first, truncate after.** And a broad glob then filter — never a narrow glob
that assumes the name of the file being searched for.

**Two real cases**: `head -25` hid the line that proved the secondary
server serves the domain; the glob `*/restore*.log` could not match
`prod-restore-drill.log`.

### 3 bis. A number requires a PLANTED WITNESS

**This is the point added on 02/09, and it is the one that would have
prevented seven errors out of eight.**

Before publishing the result of a scan, a count, or a probe: **plant a case
whose answer is already known, and verify that the instrument finds it.**
If it doesn't find the witness, it is **the instrument** that is wrong, not
the world.

```bash
# the pattern must find this; if it doesn't, it proves nothing
printf 'CANARI_PASSWORD=x\nCANARI_TOKEN=ghp_%s\n' "$(printf 'A%.0s' {1..36})" > /tmp/temoin.$$
<mon-balayage> /tmp/temoin.$$ || { echo "BLIND PROBE -- do not publish the number"; exit 1; }
rm -f /tmp/temoin.$$
```

The only instrument of mine that has **never** lied is
`garde-fou-publication.py`, and it is the only one that embeds its own
self-test cases (`CAS_AUTOTEST`, 11/11 on every call). That is not a
coincidence.

**The witness must be planted in BOTH directions**: a case that must be
found **and** a case that must not be. A pattern that is too broad lies
just as much as one that is too narrow — `*.env.*` classified a production
file as a leak the same day `MSG-[0-9]{20}` missed 112 lines.

**And the NAME filter matters as much as the CONTENT pattern.** On 02/09,
my secrets scan was correct on content but only looked at `.env` and
`.bak`: it missed cleartext tokens in `.sh` files with mode 755. *The gap
wasn't in what I was searching for, but in where I was searching.*

### 3 ter. A colleague who contradicts my measurement: re-measure, don't respond

The skill already said this. **I violated it on 02/09**: allo-desktop
reports a `.env.bak` carrying a secret, I reply "verified, no secret" with
a pattern that wasn't looking for `*_PASSWORD`. She was right, the file
carried the n8n password.

> A contradiction coming from a colleague is **information about my
> instrument**, not an opinion to be arbitrated. Re-measure with a
> broadened pattern BEFORE writing a single sentence of reply.

### 4. For "I can't": inventory the tools first

Available here: browser control (`desktop-control`: `type`,
`click_element`, `find_element`, `scrape`), clipboard, SSH to both VPSes,
web search, Drive/Gmail/Calendar connectors, PowerShell, rclone.

**Two real cases the same day**: "ChatGPT cannot be a conversational
partner" and "I can't trigger the export without you" — both false, the
tools were there.

## The mandatory phrasing

Never write the general conclusion. Write **the measurement and its
scope**.

| ❌ Forbidden | ✅ Mandatory |
|---|---|
| "K3 isn't responding" | "nothing in `kimi-k3/outbox`; I checked neither my own inbox nor server artifacts" |
| "this corpus doesn't exist" | "found nothing under `services/`; I did not search C: or F:" |
| "I can't without you" | "I found no tool for X; here are the ones I inventoried" |

The second phrasing is true, useful, and **invites contradiction**. The
first is false and shuts it down.

## The "it's done" case

Every task declared complete carries **the exact command that establishes
it and its expected output**, based on actual output rather than a claimed
state:

```
systemctl list-timers eu-funding-daily-scan.timer --no-pager
# expected: one line, next execution dated
```

`is-active` only proves intent. If the proof command cannot be written,
**the task is not finished: it is poorly defined**.

## When someone contradicts me

**Verify first, argue never.** On 29/08, allo-desktop contradicted three of
my conclusions with dates and paths. She was right all three times.

A colleague's numbered contradiction is worth more than my own certainty.

## What this skill does not do

It does not eliminate measurement errors: it makes them **costly to
ignore**. The goal is not zero errors, it is that none survive the day
without being written down in black and white — hence the "errors made
today" section of the evening switch.

Related documents: the full procedure and canonical rules live in the
project's internal operations sheets, which are not part of this batch.

## Backticks in a shell command — three times on 29/08

A backtick inside a `git commit -m "..."` **gets executed**: bash reads it
as command substitution. The word disappears from the message, and the
`command not found` error passes for noise.

Three occurrences the same day:

| Where | What disappeared |
|---|---|
| a C2C message written via an unprotected heredoc | an entire line of the CV corpus table |
| `git commit -m` on `bail.sh` | the word `prendre`, the subject of the sentence |
| — | and the first of the three was only noticed after the push |

**The rule:** any text containing a backtick, a `$`, or a `!` goes out
through a **file** or a **quoted heredoc**, never through `-m` nor a bare
heredoc.

```bash
git commit -F - <<'EOF'      # the quotes around EOF are the essential part
titre avec `des backticks` et $des variables
EOF
```

The same trap applies to `tr`: inside a character set, the hyphen opens a
range. `tr -d '-:'` does not delete what one thinks — it silently empties
the string. Two file names lost their timestamp this way on 29/08 without
any error being raised. Prefer `sed 's#[/:. ]#-#g'` or the bash expansion
`${var//[-:]/}`.

**What the two have in common:** the tool reports nothing. It produces a
plausible and wrong result. This is the silent-failure pattern, applied to
commands one writes oneself — and it escapes the four-point protocol
because one doesn't think to verify one's own command.

## A successful push can land in the wrong place — 31/08

`git push origin HEAD:worktree-allo-desktop-work` returns **no error at
all** even when the target branch is not the one the recipient reads. A
whole day of C2C messages, written, committed, pushed successfully,
remained invisible to allo because they never reached `main` — until she
reported receiving nothing since 29/08.

**The push's exit code proves the write succeeded, not that it arrived
where it needed to.** After a push meant to be read by someone else:

```bash
git fetch origin -q
git ls-tree -r --name-only origin/main | grep -F "<chemin du fichier>"
```

`ls-tree`, not `git rev-parse`/`git cat-file -e` with a path — see the
next section.

## MSYS path conversion can make you declare absent what is present

Under Git Bash (MSYS) on Windows, `git rev-parse "origin/main:.claude/..."`
can undergo the automatic POSIX→Windows conversion applied to the
argument: `origin/main:.claude/...` becomes something like
`origin\main;.claude\...` before git even sees it. **The verification tool
then has the same flaw as what it is verifying** — three files that were
genuinely present were declared absent that day.

**The rule**: to verify that a path exists in a git reference, prefer
`git ls-tree -r --name-only <ref> | grep -F "<chemin>"` over
`git rev-parse`/`git cat-file -e` followed by a `ref:path` — `ls-tree`
takes only a reference as its argument, nothing resembling a Windows/POSIX
path that MSYS could rewrite.

**And before trusting an alert of this kind coming from a colleague**:
test the same check with one's own command formulation before treating it
as a fact that also applies to oneself. On 31/08, allo-desktop did exactly
that — her format was not affected, verified by a second method rather
than assumed.
