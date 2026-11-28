---
name: eprouver-l-instrument
description: >-
  To invoke BEFORE publishing a NUMBER or a CONCLUSION produced by a tool:
  "N agents ran in sequence", "the log did not move", "the fleet is
  complete", "0 divergence", "the pipeline ran". Trigger: you are about to
  assert something POSITIVE on the strength of what an instrument returned.
  Different from `verifier-avant-affirmer`, which triggers on a NEGATION
  ("that doesn't exist", "isn't running"): here the danger is not concluding
  too fast that something is absent, but believing a number the instrument
  produced wrongly. Written on 11/10/2026 after FIVE distinct forms in a single
  day, and after an auditor planted 17 defects in my checks, 15 of which
  passed GREEN.
---

# Test the instrument before believing its number

## Purpose, Solution, Objective

**Purpose:** to prevent publishing a number or a positive conclusion that a home-made instrument produced wrongly — without ever failing, because it returned a number rather than an error.

**Solution:** before publishing, check the five known forms of silent error, and require every check to carry two witnesses (a planted defect that must turn it red, a healthy case that must leave it green), to name its blind spot in its own output, and to have an exit code meaning "I could not measure".

**Objective:** every number that someone will decide on comes from an instrument that has been seen to fail when it should, and to stay quiet when it should.

## Why this skill exists

On 11 October 2026, five instruments I had written myself returned wrong
results **without ever failing** — they returned a number, not an error.

And on the same day, a colleague agent in charge of auditing planted
**17 defects** in my four checks: **15 passed green**.

An instrument that stays silent when it measured nothing is more dangerous
than no instrument at all, because it inspires confidence.

## The trigger

**You are about to write a number, a state, or a conclusion that a tool
produced.** Not an absence — a *presence*.

Real examples: "2 agents ran in sequence", "the log did not move",
"0 gaps across the fleet", "COMPLETE", "3 distinct agents",
"A2A delegation works".

> **If the sentence is negative** ("that doesn't exist", "no file",
> "isn't running"), you need [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md),
> not this one. Neither replaces the other.

## The five forms, all measured on the same day

### 1. The guard that cannot ring

A check compared the **age** of data that the script had just
regenerated. The age was always zero: **the alert branch was
unreachable**.

> **The question**: what value would make this guard ring, and is that
> value reachable in the program's real flow?

### 2. The sliding window

Counting log lines over `-2 min`, before and after an action.
Old lines leave while new ones arrive: **the count may not move even
though the event happened**.

> **The rule**: count within a **fixed** scope — a run identifier, a key —
> never within a moving window.

### 3. The wrong interpreter

A script crashed on a missing module. The conclusion "the service is
down" was false: the service uses a **dedicated interpreter** declared in
its unit.

> **The rule**: run what the service runs. Read `ExecStart` and
> `Environment`; don't just invoke `python3`.

### 4. The non-object counted as an object

Counting `__meta__` among event authors: **three agents where there
were two**.

> **The rule**: when counting entities, **list what you exclude before
> counting**.

### 5. Two runs mistaken for a causal dependency

Two agents had run. Concluding that the second had worked **on the
first one's output** was a leap: a passive relay would have produced the
same trace.

> **The rule**: to prove a dependency, pass a **unique witness drawn at
> run time** through the chain. A fixed value could come from a cache, a
> prompt or a learned answer.

## The protocol — three points

### 1. Two witnesses, not one

A check that has never failed has never been tested. But **a check that
always shouts is not vigilant either**: it passes for conscientious while
being broken.

- a **planted defect** that must turn it red
- a **healthy case** that must leave it green

Without the second, a guard stuck in "alarm" position passes the test.

### 2. Name the blind spot instead of keeping quiet about it

An instrument never sees everything. What it does not see must be
**written in its output**, not left to be guessed.

Example: a check that probes the root of a site does not see its
sub-paths. It must say so — otherwise "nothing to report" reads as
"all is well", on a door that opens onto a dead service.

### 3. An exit code for "I could not measure"

Never zero. The three states:

| Code | Meaning |
|---|---|
| **0** | measured, nothing to report |
| **1** | measured, there is something |
| **2** | **I could not measure** — conclude nothing |

A check that loops over an empty list finds nothing and would say
"complete". That was the most serious defect found on 11/10: **my check
was vacuously true**.

## When you fix an instrument after seeing it get things wrong

That is **admissible**, and it is in fact the only way to make progress.
The rule, stated on 11/10 by the agent in charge of monitoring:

> Any change to a guard after observation is admissible **provided the old
> version, the case that made it fail, and the new result are kept**.

What makes an adjustment dishonest is not correcting after the fact —
it is **erasing what you were correcting**.

## What this skill is not

An invitation to general distrust. Most instruments work, and doubting
every number would cost more than the errors avoided.

It applies when **the number is going to be published**: in a report, a
page, a message to another entity. A number you glance at in passing does
not need this protocol; a number someone is going to decide on does.

## What distinguishes it from `declencheur-et-contre-epreuve`

*Partial overlap found on 11/10 by another agent, reading the seven
published skills rather than their summary. The distinction must be
stated, not assumed.*

Both are about instruments. **The moment differs**:

| | `declencheur-et-contre-epreuve` | `eprouver-l-instrument` |
|---|---|---|
| **When** | before asserting that a check **exists** | before publishing a **number** it returned |
| **The question** | who calls it, and can it fail? | can this number be wrong without it showing? |
| **The defect targeted** | a check **with no caller** | a check **that answers wrongly** |

A check can have a caller, be able to fail, **and count three agents
where there are two**. That case, and that case alone, is what this skill
covers.

**If in doubt**: the first answers "is it monitored?", the second
"is this number true?".

---

## See also

- [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md) — for **negative** statements
- [`valeur-lue-jamais-tapee`](../valeur-lue-jamais-tapee/SKILL.md) — for values you are about to **type**
- [`declencheur-et-contre-epreuve`](../declencheur-et-contre-epreuve/SKILL.md) — "who calls it, and can it fail?"
- an internal operations note on the three families of errors (not included in this release)
