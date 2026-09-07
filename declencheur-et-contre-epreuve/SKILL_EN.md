---
name: declencheur-et-contre-epreuve
description: >
  To be invoked BEFORE saying "it's in place", "it's monitored", "the
  control exists", "the dashboard is up to date", "the tool is deployed".
  Two questions, in this order: WHO CALLS IT, and CAN IT FAIL? Secondary
  trigger: you have just written a script, a self-test, a canary, a widget
  or a page, and you are about to move on to something else.
---

# A control with no trigger executes zero times

## Purpose, Solution, Objective

**Purpose:** to prevent me from declaring a check, dashboard, or safeguard "in place" when nothing in the repository, the production server, or the scheduler actually calls it — so it silently produces nothing while I believe it is watching.

**Solution:** before affirming that a control exists, ask two questions out loud in order — who calls it, and can it fail — then replant the real defect and confirm the witness actually falls, testing the product itself rather than the script's internal functions.

**Objective:** every control I claim is "in place" has a demonstrable caller and a demonstrated ability to report failure, not just a passing green state.

On 03/09/2026, John asked: *"why aren't these decisions in the interface pages?"* Two bugs lived in the generator — a key looked up under the wrong name, and a date frozen for 10 days. But the root cause was elsewhere. Measurement taken before answering:

| Where I looked for a caller of the generator | Found |
|---|---|
| repository (`*.sh *.py *.md *.service *.timer *.yml *.ps1`) | **0** |
| production server: systemd timers, units, root crontab | **0** |
| Windows machine: 22 scheduled tasks for the project | **0** |

**The generator had no trigger. It ran when I happened to remember it** —
that is why it lied for ten days without anything saying so.

## The order matters, and it's counter-intuitive

LEAD02 had proposed the right tool: a self-verifying canary, *"triggered on
every write."* The mechanism was correct. **The order was wrong**: there was
no automatic write to hook it onto.

> **A self-test lodged in a script nobody calls executes zero times, so it
> never catches anything.** It would have missed both real bugs exactly like
> everything else did.

So, always: **1) the trigger, 2) the witness.** Not the reverse.

This is the dominant pattern of the week — **eight tools built and never
wired in**, the CORDIS harvester written on 26/08 and never called, the six
group mailboxes created on 29/08 and unwritable for five days.

## The two questions, asked out loud

**1. Who calls it?** Acceptable answer: the name of a systemd unit, a
scheduled task, a cron entry, a hook. Unacceptable answer: "I run it."

**2. Can it fail?** A control that cannot return a negative verdict is not a
control, it's decoration.

## The counter-proof: replant the bug

Don't settle for checking that the witness passes. **Replant the real defect
and verify that it falls.** On the decisions page, the four witnesses were
tested in both directions:

```
date frozen at 24/08       -> T1 + T2 fall (5 lines), exit code 2
a card removed              -> T3 falls
store 10 days old           -> T4 falls
nominal state                -> 4/4 pass, exit code 0
```

And the witness must bear on **the product**, not on the script's internal
functions:

> **A test that walks the same code path as the bug it is looking for
> inherits that bug.** The page's self-test reads the produced HTML; it does
> not reuse `jours()` [`days()`], which was precisely the faulty function.

## "Ready" is not proof

A registered scheduled task shows `State: Ready` before it has ever run.
Trigger it for real and read **three** things:

```powershell
Start-ScheduledTask -TaskName $nom
(Get-ScheduledTaskInfo -TaskName $nom).LastRunTime      # it ran
(Get-ScheduledTaskInfo -TaskName $nom).LastTaskResult   # 0, or the expected code
Get-Content <journal> -Tail 5                           # it PRODUCED something
```

Watch out for the trap: `LastTaskResult = 267009` (`0x41301`) means **still
running**, not "failed." Wait for it to finish before reading.

Same discipline on the systemd side: `active (running)` says nothing about
the output — see
[`diagnostic-panne-muette`](../diagnostic-panne-muette/SKILL.md) [silent-failure diagnosis].

## What the trigger is allowed to do, and what it isn't

It regenerates, it verifies, and **if a witness falls it drops a signal** —
into `groupe-infrastructure` [infrastructure-group] for this case. It fixes
nothing on its own, it coordinates nothing, it decides nothing. A human
decides.

This is the answer to *"do we need an agent to manage the dashboards?"*:
**no, a trigger is enough.** An agent would have been a ninth piece to
monitor, with exactly the same risk of never noticing a frozen date. What was
missing was not intelligence, it was a clock.

## See also

- [`valeur-lue-jamais-tapee`](../valeur-lue-jamais-tapee/SKILL.md) — the value believed instead of read
- [`corriger-la-copie-qui-tourne`](../corriger-la-copie-qui-tourne/SKILL.md) — which copy of the code actually receives the call
- [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md) — the instrument never tested
