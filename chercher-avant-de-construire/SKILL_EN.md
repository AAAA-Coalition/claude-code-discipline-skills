---
name: chercher-avant-de-construire
description: >
  Before writing code that queries an external source, guessing an API URL,
  or building a collector — first search whether the documentation, a complete
  dataset, a library or a tool already exists. Triggers on "I can't find the
  address", "the API doesn't answer", "I'll write a script to fetch…", and on
  any second attempt at a guessed URL.
---

# Search before you build

## Purpose, Solution, Objective

**Purpose:** to stop guessing API URLs and hand-building collectors when the documentation, a bulk dataset or a library already answers the question.

**Solution:** before the first line of code that queries an external source, and before the second try of a guessed URL, run an explicit search in a fixed order — official API documentation, complete dataset, existing library, and only last the site's own code.

**Objective:** no request sent blind when the answer is published; a 404 is never read as "it doesn't exist anywhere".

## Where this comes from

> *"Why don't you search the Internet for what you don't know? Why don't you
> look for solutions on the Internet and then get started right after? (...)
> Shouldn't you be searching libraries, packages or anything else to see
> whether skills or other things already exist for this? Don't you think
> there's a big gap in your model there?"*
> — the person we work for, 17/10/2026

They were right, and it can be **counted**. That day, three times:

| What I was looking for | What I did | What existed |
|---|---|---|
| Downloading the documents of a European public tender | 7 guessed URLs, 7 failures | TED's official documentation, and the notice number already in my data |
| The partnership requests of a funding portal | 5 guessed URLs, 5 × 404 | `/api/partnerSearch/topicOrganisations.json`, **documented by the portal** |
| The list of people registered on a topic | 5 guessed URLs, 5 × 404 | Not found — and I kept guessing |

**Fifteen blind requests for three published answers.** And in every case,
the control returned the same thing as the real query: I proved nothing, I
merely observed an absence of answer.

The same day, I wrote a collector that queried CORDIS **one request per
project** — 2,500 requests planned. A single search returned the complete
set: **a 37 MB file, updated monthly, containing 147,867 participations and
35,625 organisations with their EU contribution**.

## The defect, named

It is not a measurement defect. I was measuring every failure correctly.

**It is a defect of ORDER.** I was building and then checking, instead of
searching and then building. Guessing a URL *looks* like work: it produces a
request, an HTTP code, a trace. Searching for the documentation looks like a
pause. It is the other way round.

## The rule

**Before the first line of code that queries an external source, and before
the SECOND attempt at a guessed URL — search.**

The second attempt is the most reliable trigger: if the first guess failed,
the second has no reason to be better, and the failure only says that I do
not know where to look.

## The order to exhaust, for a European source

1. **The official API documentation.** `docs.<domain>`, an "APIs" or
   "developers" page on the site. The Funding & Tenders portal has one, so
   does TED — each gave the address I was looking for.
2. **The complete dataset.** `data.europa.eu` publishes in bulk what the
   APIs serve item by item: CORDIS (projects, organisations, contributions),
   accreditation lists, reference data. One monthly download beats ten
   thousand requests.
3. **An existing library.** PyPI, GitHub. Examples found in one search:
   `sedia-api-fetchers` (SEDIA extractors, participants included),
   `ONSBigData/ExtracTED` (bulk TED award notices),
   `kth-library/cordis` (R package).
4. **The site's own code**, if nothing else worked: the JS bundle carries
   the routes. Last, because it is fragile.

## What counts as "I searched"

Not "I tried a URL". An explicit web search, with the exact name of the
source and the word `API`, `documentation`, `bulk download` or `dataset`.
And reading the result, not just its title.

## The trap that makes this defect invisible

A guessed URL returning 404 **looks like a measurement**. It is not one: it
says "not here", never "nowhere". For a 404 to mean anything, you need a
control that succeeds — and if the control fails too, the instrument does
not discriminate anything and no further attempt will change that.

That is exactly what happened three times: my controls returned the same
thing as the real queries, and I kept going.

## What it paid off when I finally applied it

One search, four existing solutions, and a 37 MB file that answered in one
go a question that had been open for weeks: **69 of the 206 organisations in
our network had managed an EU grant above €1.5 M**, the eliminatory criterion
of a €9 M call. I was about to ask a partner for it by email.

Related: [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md),
[`eprouver-l-instrument`](../eprouver-l-instrument/SKILL.md), and an internal
note on autonomy ("exhaust at least seven avenues yourself before asking",
not included in this release).
