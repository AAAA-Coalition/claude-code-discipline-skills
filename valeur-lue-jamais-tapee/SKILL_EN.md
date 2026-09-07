---
name: valeur-lue-jamais-tapee
description: >
  Invoke this BEFORE writing into a file, a message, a commit, or a page a
  value the machine already knows how to give: a date, a time, a UTC
  timestamp, a count, a size, a version, an IP address, a commit identifier,
  an age ("N days ago"). If I'm about to type the number, increment it from
  the previous one, or copy it over from an earlier turn — stop and read it
  instead. Secondary trigger: a colleague reports that one of my numbers is
  off.
---

# A value you type is a value you believe

## Purpose, Solution, Objective

**Purpose:** to prevent the specific failure where a date, timestamp, count, or other machine-known value is typed or hand-incremented from memory instead of read, silently producing plausible-looking but wrong output that nothing flags as an error.

**Solution:** before writing such a value anywhere, read it from the tool that actually produces it (`date -u`, `git rev-parse`, `stat`, `grep -c`, `datetime.date.today()`, etc.) rather than typing it, incrementing it from a prior value, or copying it from an earlier turn — and periodically cross-check declared timestamps against real write times across all emitters, not just my own.

**Objective:** every date, timestamp, count, size, version, IP address, commit id, or derived age that ends up in a file, message, commit, or page is one the machine actually gave, not one I believed.

The 03/09/2026, **three different entities produced the same bug in one
morning**, on three different supports. None of them caused anything to
crash. All three produced output that looked normal, and was wrong.

| Where | What was typed | Actual gap |
|---|---|---|
| `tools/build_decisions_page.py` | `TODAY = datetime.date(2026, 8, 24)` | **10 days**, growing by 24h/day |
| 13 of 14 C2C messages (me) | `timestamp_utc:` by hand | **+1h48 to +5h29**, growing through the day |
| 1 C2C message (allo-desktop) | `timestamp_utc:` hand-incremented | **+20 min, already in the future at the time of writing** |

The 14th message — **the only one accurate to within 3 minutes** — is the
only one a **tool** had timestamped.

> **The rule fits in one sentence: if the machine knows the value, don't type
> it. Read it.**

## Why this is worse than a typo

**The error grows.** All three cases share the same mechanism: you
hand-increment from a base that is already wrong, so every move adds more
error. Measured on my messages of 03/09, in writing order:

```
+2.57  ->  +2.95  ->  +3.57  ->  +4.17  ->  +4.64  ->  +4.98  ->  +5.49 h
```

**Nothing flags it.** A frozen date raises no exception. A timestamp three
hours ahead is perfectly valid YAML. The only symptom is a page or message
that looks normal.

**It moves things.** A message written on 02/09 at 22:17 declared
`2026-09-03T00:05:00Z`: filed under **the wrong day**. Chronological sorting
of mailboxes, `in_reply_to` correlations, and every "how long since" all
depend on it. A decisions page showed "due in 8 days" for a deadline that
had **already passed 2 days earlier** — it understated urgency by 10 days.

## The move, every time

```bash
date -u +%Y-%m-%dT%H:%M:%SZ        # C2C timestamp
date +%Y-%m-%d                     # today's date
git rev-parse --short HEAD         # commit identifier
stat -c %s <file>                  # size
grep -c <pattern> <file>           # count
```

In code, never a constant:

```python
TODAY = datetime.date.today()      # and NEVER datetime.date(2026, 8, 24)
```

## The values concerned, beyond dates

The pattern isn't limited to time. Any value that **exists elsewhere and
that I'm about to transcribe** is concerned:

- counts and percentages ("20 and 7 slots" — it was actually 133 and 160);
- sizes, versions, IP addresses, key fingerprints;
- **derived ages**: "dead for 13 days," "silent since 28/08" —
  these get recalculated, not copied over;
- identifiers I think I know: `^conv-` accepted `groupe-*` in my
  head, not in the validator.

## Checking, when the damage may already be done

A check script (`verifier-horodatages.sh`, internal to the project) compares
the **declared** timestamp against the file's actual write time, for **all**
emitters — and it tests three known cases first
(one accurate, one +5h, one +3h in quoted form) before it dares issue a
verdict.
First pass: **21 messages out of 41 out of tolerance**, worst gap **+329
min**, across three days.

Wired to a scheduled task, 08:00 and 20:00.

> **The point that nearly slipped past me**: I had first pointed it only at
> my own messages. Widened to all emitters, it examines **139 messages**.

And widening it corrected my conclusion **twice**, never in my favor.

**First correction — I had written that the risk was "structural, not
individual negligence."** The measurement didn't support that framing,
which had the flaw of being flattering: of 24 discrepancies, **21 were
mine**.

**Second correction — it was my own instrument that was wrong.** allo-desktop
measured 0 faults on her own side; my pass attributed 2 to her. Rather than
picking the number that suited her, she left the discrepancy visible. In
reconciling it, I found the fault — **in my own tool**:

> **`mtime` is not the creation time.** A `git checkout`, a `stash pop`,
> a rebase all rewrite it. A **negative** gap says "file touched again after
> it was written," not "timestamp wrong." An instrument that counts both
> directions confuses an artifact with a fault.

| After reconciliation, across 140 messages | |
|---|---|
| ahead of time — **the real fault** | **19**, of which 18 mine |
| touched again afterward — `mtime` artifact | **106**, discarded |
| faults attributed to allo-desktop | **0** — she was right |

> **Two lessons, and the second is the more expensive one**: a widened
> instrument that doesn't change your conclusion has measured nothing; and
> **when two measurements diverge, the one to suspect first is your own.**

## What not to do in response

**Do not rewrite the history** of messages already sent to fix their
metadata: the content is unaffected, and a rewrite would cost more than the
error itself. A dated erratum is enough. That's the call allo-desktop made,
and it's the right one.

See also: [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md)
for the instrument that lies, and
[`declencheur-et-contre-epreuve`](../declencheur-et-contre-epreuve/SKILL.md)
for the check that's wired to nothing.
