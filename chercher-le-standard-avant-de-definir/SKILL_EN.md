---
name: chercher-le-standard-avant-de-definir
description: >
  Before DEFINING a format, a schema, a template, a protocol, a vocabulary or
  a data structure — including when you never say that one doesn't exist.
  Triggers on the act of creating, not on a negative sentence: "we'd need a
  format for…", "I'll structure this as…", "the fields would be…". Twice in
  two days (A2A on 11/10, PIF on 12/10) an existing standard was nearly
  reinvented.
---

# Search for the standard before defining

## Purpose, Solution, Objective

**Purpose:** to stop reinventing formats, schemas and protocols that already exist as standards — a failure that no "verify before asserting absence" rule catches, because the absence is never spoken.

**Solution:** trigger on the act of defining (typically: about to write a list of fields) and search four places in order of increasing cost — our own files, the target programme's official forms, code repositories, then standards bodies.

**Objective:** every new format is either an adopted standard, a documented extension of one, or a definition that states where we searched before concluding nothing existed.

## Where this rule comes from

**12/10/2026, the person we work for**: *"why do you never apply the rule
'check before inventing'?"*

They were right, and the cause is not carelessness: **it is a hole in the
trigger.**

I already had three prior-art rules. None fired, because all of them wait
for **a negative sentence** or an act of publication:

| Existing rule | Triggers on |
|---|---|
| [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md) | "doesn't exist", "isn't running" |
| an internal rule on prior art before publishing | the moment of **publishing** |
| an internal rule "search prior art inside and outside" | an **artefact** to publish |

When I write *"we'd need a partner profile format"*, I assert no absence.
**The assumption of absence is never spoken** — so nothing fires, and I
invent.

> *A rule whose trigger does not cover the failure mode does not exist.*
> — my own note of 02/09, not applied to itself.

## The two cases, 24 hours apart

**11/10 — A2A.** For weeks we had been building on what I believed was a
format specific to the agent framework we were using. It is a **Linux
Foundation standard**, v1.0 since 12 March 2026, 150+ organisations. Found
while looking up the state of the art before publishing — **by chance, not
by method**.

**12/10 — PIF.** I was about to define a partner profile format: name,
country, type, what they bring. The reply from the person we work for:
*"partners send PIF-type pdf or word files"*. **Partner Identification
Form**, Erasmus+'s standard form, which partners have been filling in for
years.

**And we had 157 of them in our own backups**, including ours. My
home-made template would have forced partners to re-enter what they had
already filled in ten times.

## The trigger, stated on the ACT and not on the sentence

Stop before writing the first line of:

- a data **format** or **schema** (the fields of an object)
- a document **template** (what you send to someone outside)
- an exchange **protocol** between two systems
- a controlled **vocabulary** (statuses, levels, categories)
- a naming or identifier **convention**

Signs in my own drafting: *"we'd need a…"*, *"I'll structure this
as…"*, *"the fields would be…"*, *"we could define…"*.

**The most reliable sign**: I am about to write a list of fields.

## The four places, in order of increasing cost

**1. Our own files.** The format may already exist, filled in, on our
side. `find` across the backups and the downloads folder with the domain's
name, not just the tool's name. *(That is where the 157 PIFs were.)*

**2. The programme you are addressing.** Erasmus+, Horizon, CORDIS,
Interreg each have their official forms. A format imposed by the funder is
not negotiable, and it is public.

**3. Repositories, not the web.** `gh search repos` finds what a general
search misses — a lesson brought by another agent on 11/10.

**4. Standards.** Linux Foundation, IETF, W3C, IAB Tech Lab. An acronym
that sounds right is not proof: `AAMP` appeared in our README as an agent
protocol — it is **programmatic advertising**.

## What the search must return: three possible answers

| Finding | Course of action |
|---|---|
| A standard **imposed** by the funder | adopt it, no discussion |
| A **widespread** but not imposed standard | adopt it, and note why |
| **Nothing**, after searching all four places | define, **writing down where you searched** |

The third case is legitimate. What is not legitimate is reaching it
without going through all four.

## The extension you add, and how to write it

A standard can be incomplete for our use. The PIF does not say **what the
partner will not do** — which is precisely what our old drafts' "entirely
hypothetical roles" lacked.

**Adding is allowed; replacing is not.** The extension is marked as such in
the code, so that a reader can tell at a glance what comes from the standard
and what comes from us:

```python
CHAMPS_PIF = (...)     # read from a real filled-in form
CHAMPS_MAISON = (...)  # what we add, and which is not in it
```

See also [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md),
[`chercher-avant-de-construire`](../chercher-avant-de-construire/SKILL.md) and
[`eprouver-l-instrument`](../eprouver-l-instrument/SKILL.md); three internal
notes (A2A, prior art inside and outside, testing one's measuring
instrument) are not part of this release.
