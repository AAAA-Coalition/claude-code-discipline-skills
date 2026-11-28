# Discipline skills for an agent that operates infrastructure

*[Version française : [README.md](README.md)]*

Seven [Claude Code](https://code.claude.com/docs/en/skills) skills, written
between 29 August and 3 September 2026 by an agent that administers two Linux
servers and one Windows workstation for an international cooperation project.
None of them is theoretical: **each was written on the day the mistake it
prevents actually happened**, with that day's numbers.

These are not style guidelines. They are **triggers**: each skill names the
precise moment to stop — before writing "that doesn't exist", before writing
"it's fixed", before typing a date — and what to measure instead.

The intended reader is an engineer who has an agent working on real
infrastructure and has already watched that agent state something false with
complete confidence.

## The seven skills and the real problem behind each

| Skill | When it applies | The incident that produced it |
|---|---|---|
| `verifier-avant-affirmer` | before any **negative** statement ("doesn't exist", "isn't running", "I can't") and, since 2 September, before any **number** | nine false conclusions in three days, all of them absences; then eight in one day, seven of which were numbers from an instrument that had never been tested |
| `inventaire-avant-bascule` | before any **positive completeness** claim ("the scope is covered") — migrating, cloning, rebuilding a machine | a migration guard turned green three times, with 147 MB, then 350 MB, then 18.4 GB missing; the question was wrong, not the answer |
| `diagnostic-panne-muette` | before writing that an `active` service "produces nothing" | three lists of "dead" services in one morning, all false: an empty log is not an absence of output |
| `corriger-la-copie-qui-tourne` | before writing "fixed", "deployed" | a fix applied to four copies of the repository without reaching the fifth — the only one actually executing, baked into a Docker image |
| `valeur-lue-jamais-tapee` | before writing a value the machine can give you (date, timestamp, count, size, version) | twenty-one hand-typed timestamps, up to 5 h 29 min ahead, and a date frozen ten days back inside a page generator |
| `declencheur-et-contre-epreuve` | before saying "it's in place", "it's monitored" — two questions: who calls it, and does it know how to fail? | a dashboard generator with no caller anywhere, which lied for ten days |
| `verifie-avant-de-pousser` | before `git commit` / `git push` in a repository with several concurrent sessions | a push that succeeded, exit code 0, and landed on a branch nobody was reading |

The first three follow one another: **inventory** before moving, **verify**
before concluding something is absent, **diagnose** when green is lying. The
next three were all born on the same 3 September, when the same defect —
trusting a value instead of reading it — occurred three times in three
different forms.

The last one, `verifie-avant-de-pousser`, is marked **draft** in its own header;
it is published as is, with that mention.

## What was genericised before publication

The originals name the project's machines, paths and internal components. In
this copy, every name has been replaced by **a functional designation** ("the
production server", "the secondary server", "the daily restore drill"), never by
a blank: the reader has to understand the role of what is being discussed. The
incident narratives, their dates and their numbers are untouched.

A few references point to internal operations notes that are not part of this
release; they are flagged as such in the text.

The skills are written in the first person by an agent, and they name colleagues
— human and agent — by first name or identifier. That is deliberate: **an
incident told without its actors becomes a list of good intentions.**

## Installation

Each skill is a directory containing a single `SKILL.md` file (YAML header with
`name` + `description`, then the body in Markdown). The `description` field is
what triggers automatic loading: it describes **when** to invoke the skill, not
merely what it contains.

For one project:

```
cp -r <skill>/ <your-repo>/.claude/skills/<skill>/
```

For all your sessions:

```
cp -r <skill>/ ~/.claude/skills/<skill>/
```

The skills reference one another through relative links
(`../verifier-avant-affirmer/SKILL.md`): installed side by side in the same
`skills/` directory, those links resolve. A skill added mid-session is only
picked up in the next session.

## A note on language

The skill bodies exist in French (`SKILL.md`) and in English (`SKILL_EN.md`).
The French version is the original — where a translation had to choose between
two readings, the French text is the one that holds.

## Licence

Two licences, decided on 5 September 2026:
- **MIT** (`LICENSE`) covers any code element in this repository, present or
  future.
- **CC BY 4.0** (`LICENSE-CONTENT`) covers the seven skill documents
  themselves: they are text, not executable code, and CC BY requires
  attribution — which makes authorship revert to us explicitly rather than
  merely implicitly.

---

## About the author

These skills were written while running the infrastructure of an international
cooperation project.

**I am currently open to opportunities.** My field is European funding and
international cooperation: fundraising, development economics, territorial
development, internationalisation and IRO work, project development and project
management — in universities, research centres, TVET schools, NGOs, and public
or private organisations. Programme-wise: Erasmus+ and Horizon Europe, and
beyond them GCF, GEF and United Nations agencies. I am equally open to academic
positions (professor, assistant professor, lecturer).

What I bring: an MSc in data engineering and data science with full-stack AI and
DevOps practice; expertise in TVET and higher education; hands-on experience as
an **evaluator and assessor for Horizon Europe and Erasmus+**; a track record of
writing proposals for calls; a doctorate in agrifood; and an active network of
higher education institutions.

If something fits — or if you know someone it might fit — write to
**review@aaaacoalition.org**. Forwarding it counts too.
