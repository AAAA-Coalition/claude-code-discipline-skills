---
name: diagnostic-panne-muette
description: >-
  Diagnose a service, timer, or production chain suspected of producing
  nothing — typically a service that is `active` while its log is empty.
  Use this skill AS SOON AS YOU ARE ABOUT TO WRITE that a service "produces
  nothing", "is silent", "is dead", "isn't logging", or to draw up a list of
  suspect services from `journalctl`, `systemctl list-timers`, or a
  freshness detector. Written on 31/08/2026 after three false diagnoses on
  the same day: a messaging agent declared dead on the strength of an empty
  log when in fact `Result=success` and it had run that very morning, 14
  services on the secondary server flagged as suspect by the same reasoning
  and all of them alive, and 21 false "silents" produced by a `.service`
  suffix appended to a name that already had one. Also covers probe traps:
  `st_mtime` after an rsync, a frozen `state.json` mistaken for the chain's
  actual output, and a service that fails without writing anything.
disable-model-invocation: false
user-invocable: true
---

# Diagnosing a Silent Failure

## Purpose, Solution, Objective

**Purpose:** to prevent me from declaring a service, timer, or production chain "silent", "dead", or "producing nothing" on the strength of a missing or empty instrument reading — the same false-negative failure mode that produced three wrong diagnoses in one morning on 31/08/2026.

**Solution:** it applies a fixed method — name the chain's real artefact, measure that artefact's own freshness rather than the journal's, cross-check `systemctl show` fields (`Result`, `ExecMainStatus`, `ExecMainExitTimestamp`) instead of `journalctl` or `is-active` alone, and classify strictly into PRODUCED / SILENT / UNKNOWN, checked across both machines, before writing anything in a report.

**Objective:** so that only services which truly never ran get reported as suspect, and a broken probe is never mistaken for — or written up as — a production failure.

## Why this skill exists

On 31/08/2026, in a single morning, I produced three lists of services
"producing nothing". **All three were wrong**, and the first had already
been passed on to another session before being retracted by a
high-priority erratum.

The mechanism is always the same: **I confuse the silence of my
instrument with the silence of the service.** An empty log is not an
absence of production — it is an absence of logging. These are two
different facts, and only one of the two is being measured.

This skill is the positive counterpart of `verifier-avant-affirmer`: that
one forbids writing down an absence, this one says **what to measure
instead**.

## The trigger

This skill applies as soon as a sentence in the report contains:

> *produces nothing · silent · dead · isn't logging · no output ·
> not really running · active but useless service · silent since*

Including — especially — when it is a **list** of services. A false list
is more costly than a false statement: its volume makes it credible.

---

## 1. `is-active` proves intent, never result

`active` means systemd launched the process and it did not terminate in
error. For a `Type=oneshot` with `RemainAfterExit`, it stays `active`
indefinitely after a single run. It says nothing about what was actually
written.

**Look for real output**, in this order of preference:

| What proves it | What does not prove it |
|---|---|
| a file written, dated today | `systemctl is-active` |
| a row in a database (`SELECT MAX(fetched_at)`) | `systemctl status` showing green |
| a message received in a mailbox | a timer appearing in `list-timers` |
| an HTTP request logged server-side | a `.service` present in `/etc/systemd/system` |

This is exactly the principle behind our silent-chain detector
(`chaines_muettes.py`, internal to the project, not included in this
batch): every chain there is described **by its artefact** (a file, a
glob pattern, an SQLite query) and by the delay beyond which its silence
becomes abnormal — never by its systemd unit. Before writing a probe by
hand, check whether the chain is already declared in its configuration
(`chaines_muettes.json`).

## 2. An empty log proves nothing either

This is the error of 31/08. Many services in this fleet log nothing at
all and work perfectly. **Read the systemd state alongside the log,
never the log alone:**

```
systemctl show <unit> -p Result -p ExecMainStatus -p ExecMainExitTimestamp
```

Three fields, three pieces of information that `journalctl` does not
give:

- `Result=success` — the last run completed cleanly;
- `ExecMainStatus=0` — the process's real exit code;
- `ExecMainExitTimestamp` — **when**, which distinguishes "never ran"
  from "ran this morning".

A `Result=success` with today's timestamp and an empty log describes a
service **that works and doesn't talk**. That is not a failure, it is an
observability gap — two problems of very different severity.

## 3. Only count as suspect what has NEVER run

The only category that deserves to appear in a report:
`ExecMainExitTimestamp` empty, or earlier than the timer's last expected
trigger. Everything else is noise.

Mandatory phrasing, on the model of `verifier-avant-affirmer`:

| ❌ Forbidden | ✅ Mandatory |
|---|---|
| "these 14 services produce nothing" | "these 14 services log nothing; `Result=success` on all 14, last run dated today" |
| "the messaging agent is dead" | "`journalctl -u <agent>-mailbox-poller` is empty over 24 h; I have not yet checked `systemctl show` or its mailbox" |

---

## The traps, dated, with what they cost

### 31/08/2026 — a messaging agent declared dead on an empty log
`journalctl` empty → "produces nothing". **Wrong**: `Result=success` and
last run that same morning. The finding had already **gone out to
another session**; it took a high-priority erratum to retract it.
Cost: the credibility of the entire report it was attached to.

### 31/08/2026 — 14 services on the secondary server flagged by the same reasoning
Same instrument, same conclusion, **applied in series**. All 14 are
alive. They log nothing and run perfectly. A method error repeated
fourteen times does not become proof: it becomes a list.

### 31/08/2026 — 21 false "silents" from an extra suffix
The last column of `systemctl list-timers` is **already** the service
name (`foo.service`), not the timer's. Appending `.service` to it
queries `foo.service.service`, which does not exist — and systemd
answers without a clean error. **Result: 21 units classified as silent
that simply did not exist under that name.** Check the unit name before
drawing any count from it.

### 25/08/2026 — `st_mtime` after an rsync or a `tar -x`
A restored file carries its **original** date, not the date it was
written. A backup transferred perfectly that same night looked three
months old. The detector therefore reads `st_ctime` (inode change),
which dates the actual write on the host. Trap documented at the top of
the detector.
*(Windows nuance: `st_ctime` there is the creation date. Production
probes target Linux hosts.)*

### 28/08/2026 — the wrong probe: `docmost-review-sync`
The detector classified it as SILENT because it was watching
`state.json`, frozen since 29/07. The service itself was calling the API
without interruption — about eleven calls per 60-second cycle. **It was
not silent: it was running away**, because its state file had stopped
progressing and it kept starting over indefinitely (missing idempotence
guard).
And the counter-diagnosis was itself partly wrong too: those calls were
`POST /api/comments/`, which is the **read** endpoint — there was 1
comment in total, not 14,255.
**Three successive readings of the same service. The lesson is not
"look harder": it is name the artefact and prove it's the right
artefact before measuring its freshness.**

### 28-29/08/2026 — the daily restore test, failing without a trace
`ExecMainStatus=1`: it fails. And it produces no log output whatsoever.
Re-run by hand the next day, its 12 checks pass. **The failure was
transient and its cause will remain unknown.** Fixing a silent service
blind is guessing — the first repair to make on a silent service is to
make it talk.

---

## The states to distinguish, and there are only three

Taken from `chaines_muettes.py`, and this is the most important part:

- **PRODUCED** — the artefact is more recent than the chain's own
  threshold.
- **SILENT** — the artefact exists and has not moved for longer than the
  threshold.
- **UNKNOWN** — impossible to check: host unreachable, file missing,
  query errored out, unit not found.

**UNKNOWN is not SILENT.** A broken probe shouting "production failure"
recreates exactly the noise that makes people stop looking. The three
false diagnoses of 31/08 were all UNKNOWN presented as SILENT.

Corollary: the threshold is **specific to each chain**. A daily scan
silent for two days is suspect; a weekly watch silent for two days is
normal. A single threshold produces noise, and noise makes people stop
looking.

## The sequence, to run in this order

1. **Name the chain's artefact** — which file, which row, which message
   proves it produced something? If you can't name it, the diagnosis
   cannot begin.
2. **Measure its freshness** (`st_ctime`, `MAX(...)`, `ls -lt`), never
   the log's.
3. **If the artefact is old**: `systemctl show -p Result -p
   ExecMainStatus -p ExecMainExitTimestamp` to find out whether the
   service even ran.
4. **Cross-check a second instrument**: `docker ps`, the mailbox, the
   database, HTTP output. Empty on a single instrument = hypothesis only.
5. **On both machines.** `for H in prod-server secondary-server` costs
   the same time as a single `ssh`.
6. **Write in the report only** what has never run, with the
   measurement and its scope — never the general conclusion.

## Forbidden

No `systemctl` write command (`start`, `stop`, `restart`, `enable`,
`daemon-reload`) on anything shared without explicit human validation: a
written plan, marked `<AWAITING HUMAN CONFIRMATION>` in the team's
handoff journal, no execution. Diagnosis is read-only; the fix is not.

Related documents: the `chaines_muettes.py` detector and its
configuration `chaines_muettes.json` (internal to the project, not
included in this batch), and the skill
[`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md) for how
to phrase an absence.
