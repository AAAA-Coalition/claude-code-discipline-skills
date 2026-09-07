---
name: corriger-la-copie-qui-tourne
description: >-
  Mandatory protocol BEFORE fixing code that runs somewhere: a systemd
  service, a Docker container, a repository mirror, a hosted agent. Use this
  skill as soon as I'm about to write "fixed", "deployed", "the patch is in
  place" — or to modify a file assuming the process will reload it. Written
  on 03/09/2026 after a fix applied to FOUR copies in the repository without
  reaching ANY of the one actually running: the fifth, baked into a Docker
  image. Three successive barriers, each discovered because a colleague
  retried and pasted the raw error. Also covers the inverse case: the lagging
  mirror that makes a fix look like it failed when it never even arrived.
disable-model-invocation: false
user-invocable: true
---

# Fixing the copy that's actually running

## Purpose, Solution, Objective

**Purpose:** to prevent the failure of believing a fix has taken effect because a file was edited and pushed, when the process actually running in production may be loading a different copy — or a copy baked into an image — entirely untouched by that edit.

**Solution:** a five-question protocol, applied in strict order, that traces the real process handling the request, the exact file it imports, whether that file comes from a mount or is baked into the image, how many copies of it exist, and whether the mirror serving it is current — with every measurement timestamped rather than treated as a permanent state.

**Objective:** never say "fixed" until the loaded code has been certified as the one actually executing, and never report a mirror as behind or a message as undelivered without a dated, direct measurement backing that claim.

## Why this skill exists

On 03/09/2026, LEAD02 could not write to the C2C group mailboxes.
I applied **three successive fixes**, each looking sufficient,
each falling short.

| # | What I believed | What was actually true |
|---|---|---|
| 1 | "the groups are missing from the registry" | true, but insufficient |
| 2 | "the `^conv-` grammar rejects them" — fixed in **4 copies in the repository** | true, but **none of the 4 was the one actually running** |
| 3 | — | the active validator is **baked into the Docker image**, only `/data` is mounted |

**The repository is not the execution.** Neither is the mirror. A fix pushed to
`main` can reach absolutely nothing.

And the symmetric trap happened the same day: I measured that the mirror
serving LEAD02's tool was behind my fix, and I concluded from that
that "her error didn't prove my fix had failed." **That was
true at the instant it was measured and false ten minutes later** — the mirror
had advanced on its own in the meantime.

## The trigger

This skill applies as soon as I'm about to:

> *fix · deploy · patch · "it's in place" · "the patch is
> pushed" · modify a configuration or code file intended for
> a service, a container, an agent, a cron job*

And **before any sentence of the form "it's fixed."**

## The protocol — five questions, in this order

### 1. Which PROCESS actually receives the call?

Not the service with the evocative name: the one that handles the request. They differ.

```bash
systemctl cat <unit> | grep -E 'ExecStart|WorkingDirectory|Environment'
```

> **Real case from 03/09**: `mcp-c2c-mailbox-writer.service` actually runs
> `c2c_mailbox_reader_mcp_server.py` — the **reader** script — and imports
> no protocol module at all. That was not where validation happened.
> The unit's name was lying.

### 2. Which FILE does this process import?

Don't infer it from the path: ask the process itself.

```bash
docker exec <container> python3 -c \
  "import app.message_protocol as m; print(m.__file__)"
```

That is the only answer that counts. `find` on the host tells you nothing about what a
container loads.

### 3. Does this file come from a MOUNT or from the IMAGE?

**The question that decides everything.**

```bash
docker inspect <container> --format '{{range .Mounts}}{{.Source}} -> {{.Destination}}
{{end}}'
grep -nE '^COPY|^ADD' <Dockerfile>
```

- **Mounted** → fixing the source file is enough, a restart picks up the change.
- **Baked into the image** (`COPY app ./app`) → **a rebuild is required**. No
  fix to the repository will ever have any effect.

> 03/09: only `/data` was mounted. `COPY app ./app` in
> `Dockerfile.poller`. The four fixes in the repository were inert.

### 4. How many COPIES of this file exist?

Find them all, and check whether they've diverged.

```bash
find / -name '<file>' -not -path '*/proc/*' 2>/dev/null
md5sum <the copies>          # different sizes = a defect in its own right
```

> 03/09: **five copies** of `message_protocol.py`. Four in the
> repository (349, 375, 113, 244 lines — already diverging from each other)
> and a fifth outside the repository, the only one that mattered.

### 5. Is the MIRROR up to date — and was it when I measured it?

Many services run from a mirror, not from the repository.

```bash
cd <mirror> && git status -sb && git log -1 --format='%h %s'
grep -c '<my change>' <mirror>/<file>
```

**And timestamp the measurement.** A mirror can advance on its own between two commands. Saying
"the mirror doesn't have the fix" without a timestamp is publishing a snapshot while
presenting it as a permanent state.

## Rebuilding without breaking something else

When a rebuild is necessary:

**a) Retrieve the ACTUAL command that brought the stack up.** Never guess it:

```bash
docker inspect <container> --format \
  '{{index .Config.Labels "com.docker.compose.project.config_files"}}'
```

> 03/09: six compose files existed on disk, **only four**
> were in the actual stack. Rebuilding with all six would have changed the
> configuration. This is the variant of the trap from 02/09, where recreating
> PostgreSQL with a single file instead of two would have removed `127.0.0.1:5432` and killed
> the secondary server's tunnel.

**b) Photograph the state BEFORE** — container identifiers and sensitive
variables:

```bash
docker ps --format '{{.Names}}  {{.ID}}  {{.Status}}'
docker exec <c> printenv <THE_VARIABLES_THAT_MATTER>
```

**c) Rebuild ONLY the targeted service, with `--no-deps`**:

```bash
docker compose -f <the EXACT files> build <service>
docker compose -f <the EXACT files> up -d --no-deps <service>
```

**d) Prove it in the new process, not on disk**:

```bash
docker exec <c> python3 -c "from app.x import PATTERN; print(PATTERN.pattern)"
```

**e) Prove that nothing else moved** — compare the identifiers before and
after. An unchanged identifier proves a container wasn't recreated;
`Up 46 hours` proves it too.

**f) Prove that sensitive variables are preserved.** A rebuild
can reset an override. Read them back one by one.

## What this skill does not replace

**An actual send by the person who was blocked.** All of this certification establishes
that *the loaded code is the right one*. It does not establish that *the call succeeds* — there
can still be a downstream barrier, in a component that wasn't inspected.

> On 03/09, after rebuild and full certification, one
> unknown remained: the container contains **no** registry file at all, even though
> its code cites the path. Hypothesis: read via the API. **Not verified**,
> and stated as such to LEAD02 rather than passed over in silence.

**So: the "delivered" status — a colleague uses the channel without us — is not
decreed from the machine. It is received from the person using the channel.**
(It's the last rung of an internal ladder: written → wired → proven →
monitored → delivered.)

## What this case taught about cooperation

The three barriers were found by LEAD02, not by me, and always in the
same way: **she retried, and she pasted the raw error without
rephrasing it.**

```
Recipient conversation ID is not registered      -> barrier 1
Invalid conversation ID: 'groupe-candidatures'   -> barrier 2, the CHANGE was the information
"in the only copy actually deployed"             -> barrier 3
```

> **A rephrased error loses the information that matters.** Ask for the raw
> error, and give it raw when I'm on the other side.

See also [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md)
(§ 3 bis, the planted witness) — same family: here the instrument isn't the
probe, it's **the implicit assumption that the file being edited is the one
actually running**.
