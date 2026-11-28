---
name: verifier-un-document-livre
description: >
  To invoke BEFORE saying that a delivered document is good, complete, faithful
  to its source — or that something is missing from it. Triggers: "the sheet
  is compliant", "nothing is missing", "the PDF lost content", "this section
  is empty", "the field is absent", "X occurrences found", or any sentence
  judging a deliverable on the strength of a text extraction or a `grep`.
  Covers call sheets, PDFs sent to third parties, diagrams, Word exports.
  Written on 16/10/2026 after SEVEN false measurements in one morning, all of
  the same form.
---

# Verify a delivered document

## Purpose, Solution, Objective

**Purpose:** to prevent judging a deliverable (complete, faithful, missing something) from a pattern match or a text extraction instead of from the passage and the rendered page.

**Solution:** five moves — look at the rendered page, read the passage before announcing an absence, bound a source by its identifier rather than a page number, plant a witness and refuse to conclude without it, and know the limit of your own check.

**Objective:** no verdict on a document that the document itself, rendered and read, would contradict.

## What happened on 16/10, and why this skill exists

The person we work for went through a call-for-proposals sheet with me,
section by section, asking me to confirm each point in the PDF. In five
steps I produced **seven false measurements**. Here they are, because their
resemblance is the whole point:

| # | What I asserted | Reality |
|---|---|---|
| 1 | "the PDF loses content" | 557 words versus 558 |
| 2 | "the fonts are not embedded" | they are the 14 base fonts, every reader has them |
| 3 | "the separator is broken" | it renders perfectly; it was my extractor |
| 4 | "93 off-topic documents" | my glob spilled over into other folders |
| 5 | "only one French title" | there are **two**; my pattern required an "et/du/de" |
| 6 | "`budget_overview_json` is empty" | I was looking for the key `actions`; it is called `budgetTopicActionMap` |
| 7 | "the sheet omits the China rule" | it carries it **3 times**; my `grep` was truncating |

**One single cause, seven times: I concluded from a PATTERN instead of
reading the PASSAGE.** A `grep` returning 0 and a `grep` whose pattern is
wrong are indistinguishable from the output.

And an eighth, structural one: my first "0 missing sentences" test ran on a
**truncated** source — I had taken pages 59-61 while the call starts on page
58, because my interlocutor's PDF reader shows the **printed** page number
and `pdftotext` counts **physical** pages.

## The five moves

### 1. Look at the page, not just its text

```
pdftoppm -png -r 110 -f 1 -l 1 document.pdf page
```
then **read the image**. It is the only way to see a page that is 80 %
blank, a title in the wrong language, an overlap, a section announced and
empty. No text extraction shows them.

On 16/10, `pdftoppm` had been installed all along. I had never used it: I
had checked that the PDF **leaked** nothing, never that it **showed**
anything.

### 2. Read the passage before announcing an absence

Before writing "absent", extract the 300 characters around each occurrence
and **read** them. A `grep -c` returning 2 does not say which ones, nor
whether the pattern covers the actual wording — "budget" does not find
"EU contribution", and `[^.]{0,80}China` truncates.

### 3. Bound a source by its identifier, never by a page number

An identifier **also appears in the table of contents**. A block's page
also carries a heading that only the block has (`Indicative budget`,
`Expected Outcome`, `Specific conditions`). Without this test, the bounds
start at page 2.

And the printed number is not the physical number.

### 4. Plant a witness, and refuse to conclude without it

Add to the source a sentence you know is absent from the deliverable. If
the check does not see it, it is **blind**: it exits with `2` (NOT
MEASURABLE) and returns **no** verdict.

A sheet/source comparison script (internal to the project, not included in
this release) does exactly that. On 16/10 it refused **twice** to conclude —
once because its bounds spilled over into the next call, once because its
witness was not detected. Both times, the refusal was right.

### 5. Know the limit of your own check

Bounding by page makes **content from neighbours spill in**: on one sheet,
six "missing" sentences actually belonged to the sheet of the neighbouring
call in the same PDF. Every sentence reported as absent must be confirmed by
an **exact-phrase** search before being called a loss.

A check whose limit you cannot state returns numbers you cannot read.

## The signal that must stop you dead

**When a measurement contradicts the person who looked at the document, the
measurement is what you suspect first.** On 16/10, "2 % of words missing"
contradicted the person who was seeing holes. They were right: the holes
were layout, which my instrument does not see.

## What this skill does not replace

It says nothing about whether the **substance** is right. A sheet can be
faithful to its source and unusable — 82 % generic annexes, the budget on
page 7 when you look for it on page 1. Faithfulness and usefulness are two
distinct checks, and only the second requires a human.

See also [`eprouver-l-instrument`](../eprouver-l-instrument/SKILL.md) and
[`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md).
