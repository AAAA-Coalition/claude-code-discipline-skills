---
name: inventaire-avant-bascule
description: >-
  Use before moving, cloning, or rebuilding a machine -- VPS migration, clone
  for a colleague, disaster recovery, setting up an identical environment --
  AND more generally as soon as I am about to write that an inventory is
  COMPLETE: "the scope is fully covered", "the perimeter is verified",
  "nothing is left to transport", "the list is exhaustive". Unlike
  `verifier-avant-affirmer`, which protects NEGATIVE claims, this skill
  protects POSITIVE claims of completeness: the error here is not concluding
  too fast that something is absent, but believing that a single source knows
  the entire state of a machine. Written on 01/09/2026 during the migration of
  the production server to its replacement machine, after three blind spots
  found in one morning, all of the same type.
disable-model-invocation: false
user-invocable: true
---

# Inventory before cutover

## Purpose, Solution, Objective

**Purpose:** to prevent a migration or cutover from silently leaving something behind because a single source of truth was trusted to describe the entire state of a machine, while a guardrail stayed green even as real data went untransported.

**Solution:** query at least six independent sources (systemd, cron, Docker volumes and bind mounts, the web server, accounts, non-file state, and execution caches) on both source and target, name what is deliberately excluded, verify effect rather than intent, and stop before the irreversible step for a human to decide.

**Objective:** an inventory and a cutover where nothing is missed because the question asked was too narrow, and where the gap between "green" and "actually transported" is measured, not assumed.

## Why this skill exists

On 01/09/2026, a migration guardrail turned **green** three times in a row
while it was missing, in order:

| Wave | What was missing | Weight | Found by |
|---|---|---:|---|
| 1 | `/var/lib/tunnel-client`, `/root/<agent>-workspace` | 147 MB | the `WorkingDirectory` question |
| 2 | `/usr/local/{bin,sbin,libexec}` | 350 MB | adding the `ExecStart` question |
| 3 | named Docker volumes, `/etc/letsencrypt`, `/home/<ops-account>` | 18.4 GB | abandoning systemd as the source |

**All three times, the error was not in the answer. It was in the
question.** The guardrail measured correctly. It measured the wrong thing.

And wave 3 contained a second PostgreSQL database that the plan called "the"
database, singular, throughout. Symptom if ignored: the service starts
`active` against an empty database, without a single error at startup.

## The trigger

This skill applies **before** writing one of these sentences:

- "the perimeter is complete / verified / covered";
- "all services have been accounted for";
- "nothing is left to transport";
- "the inventory is exhaustive";
- "the target machine is identical to the source".

It also applies as soon as a **script** is supposed to produce that
guarantee in my place. A guardrail inherits the blind spots of whoever wrote
it.

## The law

> **No single source knows the entire state of a machine.**
> An inventory built on a single source is blind, and its silence looks
> exactly like complete coverage.

Operational corollary: **the fix is not to ask better, it is to ask
elsewhere.** Improving the query addressed to systemd would never have
revealed the Docker volumes.

## The eight sources, and what each one is blind to

Query **at least six** before declaring an inventory complete. Each row
states what that source **cannot** see -- that column is the one doing the
work.

| # | Source | Command | Blind to |
|---|---|---|---|
| 1 | systemd — directories | `systemctl show U -p WorkingDirectory` | the binaries themselves |
| 2 | systemd — binaries | `systemctl show U -p ExecStart` | anything that isn't a service |
| 3 | cron, per user | `/var/spool/cron/crontabs/*` + `/etc/cron*` | anything launched by hand |
| 4 | Docker — **named** volumes | `docker volume ls` then `inspect --format '{{.Mountpoint}}'` | nothing, but **nobody thinks to ask it** |
| 5 | Docker — bind mounts | `docker inspect --format '{{range .Mounts}}...'` | named volumes |
| 6 | web server | `grep -rE 'root\|ssl_certificate' /etc/nginx/` | certificates outside its own tree |
| 7 | personal accounts and home directories | `/etc/passwd` (UID>=1000), `du -sh /home/*` | anything owned by root |
| 8 | non-file state | UID/GID, `iptables -S`, `sysctl`, `list-unit-files --state=enabled`, `findmnt`, `apt-mark showmanual` | all file content |
| 9 | **execution caches** | `du -sh ~/.cache/* /var/cache/* \| sort -rh \| head` | nothing -- but nobody thinks to ask it |

### The ninth source was added on 01/09, after the fact

`litellm-gateway` was failing with `prisma NotConnectedError`. The Prisma
query engine is a binary **downloaded on first launch** and stored under
`/root/.cache/prisma` + `/root/.cache/prisma-python`: **238 MB**.

**None of the first eight questions could have found it.** It is neither a
service directory, nor a binary on the PATH, nor a Docker volume, nor a
configuration. It is a cache -- and a cache can carry weight.

### The single query that replaces six successive diagnoses

Query **every path-bearing directive**, not just `ExecStart`. On the 01/09
migration: 153 distinct paths, residual gap **2**, where six failures had
previously been diagnosed one at a time.

```bash
{ systemctl list-unit-files --type=service --state=enabled --no-legend | awk '{print $1}';
  systemctl list-timers --all --no-legend --no-pager | awk '{print $NF}'; } | sort -u |
while read u; do
  case "$u" in ''|n/a|*@.service) continue;; esac
  systemctl show "$u" -p ExecStart -p ExecStartPre -p ExecStartPost -p ExecStop \
    -p EnvironmentFile -p Environment -p WorkingDirectory -p StateDirectory \
    -p ConfigurationDirectory -p ConditionPathExists -p AssertPathExists \
    -p BindPaths -p BindReadOnlyPaths -p ReadWritePaths --value 2>/dev/null
done | grep -oE '/[A-Za-z0-9._/@+-]{6,}' | grep -vE '^/(proc|sys|dev|run|tmp)/' | sort -u
```

### The four traps verified on 01/09

**The field, not the line.** `ExecStart` is not a string, it is a
structure: `{ path=X ; argv[]=... ; start_time=[n/a] ; status=0/0 }`. A
`grep -oE '/[^ ;"]+'` catches `/a]` inside `[n/a]`. Read `path=` explicitly.

**A relative `path=` is not an absent path.** It is resolved from systemd's
PATH: it is a distribution binary, and discarding it is correct.

**A directory named "backup" can host production code.** An exclusion that
reasons about a directory's **name**, not its **use**, discards 82 MB of
live code without a single message.

**The decoy.** `/opt/tunnel-client` existed, empty for eight weeks; the real
working directory was `/var/lib/tunnel-client`. A path that exists and
carries the right name is not proof.

## Noise kills the guardrail

First attempt at the corrected query: **21 flags, of which 19 false** --
`/usr/lib/systemd`, `/usr/lib/apt`, `/usr/lib/sysstat`, all supplied by the
distribution. Causes: an equality test where a prefix test was needed, and a
`startswith("/opt/x/")` that failed to recognize `/opt/x` without a trailing
slash.

> **A guardrail that screams over noise ends up being ignored, and that is
> how the real signal gets missed.** There were two, drowned among the
> nineteen.

Keep an explicit list of what is **supplied by the distribution** and
therefore never gets transported. Silence on those paths is work, not
negligence.

## The transport rules that betray silently

- **rsync rule order**: an `--include` must **precede** the `--exclude`
  that would otherwise swallow it. Rsync applies the first rule that
  matches; reversed, the inclusion is discarded before it is even seen,
  **with no message at all**.
- **Nested `ssh` and stdin**: the inner `ssh` launched by `rsync -e`
  consumes stdin. If the script arrives via a heredoc on stdin, that `ssh`
  swallows the rest and the transport truncates silently. Add
  `< /dev/null`.
- **Symbolic links**: `/etc/letsencrypt/live/` is **only** links into
  `archive/`. Copied as full files, renewal breaks -- months later, far
  from the migration.
- **`--numeric-ids`**: preserves owners **by number**. If the UID doesn't
  exist on the target, the files end up owned by a raw number and any
  service that `User=`s onto it refuses to start.

## What can be copied live, and what cannot

| Content | Live? | Why |
|---|---|---|
| content-addressed blobs (LLM models, image layers) | **yes** | immutable |
| code tree, configuration | yes, then re-sync | rare writes |
| **a database's data directory** | **no** | copying while it writes = inconsistent |

**The point of no return is not the DNS cutover. It is the first write to
the database on the target.** Before that, reverting costs one reverse
record. After it, two databases diverge and you have to choose which one to
lose.

## The procedure

1. **Search for precedent in one's own traces** (for us, a script that
   queries tasks, documentation, and the agent's memories with a single
   command) using **separate** patterns, never a sentence. A narrow query
   returns zero, and that zero proves nothing.
2. **Query at least six sources** from the table above, on both the
   **source** and the **target**, and compare.
3. **End every remote block with `echo "[fin]"`** and verify the marker is
   actually seen. Without it, truncated output looks exactly like empty
   output.
4. **Have someone who did not write the guardrail audit it.** All three
   blind spots on 01/09 came from the same person who wrote the guardrail.
5. **Name what is deliberately excluded.** 14 GB of archives were left in
   place that day, and it was said out loud. An unannounced reduction of
   scope reads as complete coverage.
6. **Stop before the irreversible** and have a human decide.

## The verbs that mislead -- measured on 01/09

Three pairs of verbs that look alike and do not do the same thing. All three
caused a failure on cutover day.

| What you think you're doing | What actually happens | The right verb |
|---|---|---|
| `systemctl mask` on a unit from `/etc/systemd/system` | **fails**: `File … already exists` | `disable` |
| `systemctl enable` a timer | arms it for the next **boot**, does not launch it | `enable --now` |
| `docker compose up` | applies the **declared** file | `docker inspect` of production says how it is **actually** running |

The second is the costliest: 19 timers `enabled`, **0 in `list-timers`**,
and **0 lines of output** across seven watchdogs. A green `is-enabled`, a
dead production.

> **Verify the effect, never the intent.** `is-enabled` states an intent.
> `list-timers` and the log state an effect.

## What is shared outside the two machines

This is the least intuitive danger of a cutover. Certain resources live
elsewhere and admit **only one writer**. When the target receives a copy of
the source's identity, the two fight over it -- **and the source, kept as a
safety net, gets damaged too.**

| Resource | What happens if both are running |
|---|---|
| Bot token (Telegram, Slack…) | two `getUpdates` -> **409**, each one steals the other's messages, **on BOTH sides** |
| Certificate renewal timer | race on the TXT record, duplicate quota consumed |
| **Remote port opened by a reverse tunnel** | `remote port forwarding failed for listen port N` |
| Self-hosted CI runner | two runners with the same name fight over the job queue |
| Shared git repository | concurrent pushes |

**Consequence for ordering:** disarm the source **BEFORE** arming the
target. There will be a window of two or three minutes where neither is
producing -- that is the price of never having two producing at once.

**And think about reverse tunnels**: they hold ports open on a *third*
machine, and a `systemctl stop` of the obvious list does not include them.

## After the cold copy: the bounded gap

Between the moment of the copy and the moment of disarming, **the source
keeps producing**. The gap is bounded, measurable, and **invisible if you
don't count.**

On the 01/09 migration: **11 rows out of 2,795,467**, ingested during the 47
minutes separating the two moments. Replayed via `\copy` + a staging table +
`INSERT … ON CONFLICT DO NOTHING`, so that a re-run duplicates nothing.

> Both databases were responding. Both indexes were working. **Only the
> count revealed the gap.**

## What this skill does not do

It does not replace [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md),
which handles negative claims, nor
[`diagnostic-panne-muette`](../diagnostic-panne-muette/SKILL.md), which
handles an `active` service that produces nothing. The three follow one
another in sequence: **inventory** before moving, **verify** before
concluding something is absent, **diagnose** when green is lying.
