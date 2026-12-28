---
name: paralleliser-un-outil-mono-utilisateur
description: Before running several instances of a tool written for a single user (several e-mail senders, several agents on the same git clone, several jobs writing to the same folder), and as soon as a bulk send goes from one runner to several. Five shared resources that parallelism wakes up, and the after-the-fact check that catches them.
---

# Parallelising a tool written for a single user

## Where it comes from

A campaign day: about 400 e-mails to catch up. We moved from one sender to three in parallel (two agents and a desktop session) sharing the same sending server. Throughput tripled. Within a few hours, five defects surfaced. None was new: all had slept in the code for weeks, invisible while a single runner was working.

## The five defects

**1. A temporary file name stamped to the second.** The tool wrote the message body to `/tmp/mail_<YYYYMMDDHHMMSS>.txt` on the server. Two senders in the same second write to the same file, and one recipient gets the text meant for another. With a single sender, this could not happen.
→ Every temporary name carries a unique part: GUID, PID or `mktemp`. Search the tool for `Get-Date`, `date +%s` and `/tmp/<fixed name>` **before** parallelising it.

**2. The encoding of a pipe to a native program.** Windows PowerShell 5.1 encodes what it pipes to `ssh` according to `$OutputEncoding`, ASCII by default: "Türkiye" arrived as "T?rkiye". The defect only hit letters whose text contained an accent. Nobody had seen it before the volume grew.
→ `$OutputEncoding = New-Object System.Text.UTF8Encoding $false` at the top of the script, then check the **bytes** received (`od -c`), not the display.

**3. A swallowed error that turns into a zero.** An IMAP export loses its connection at item 2. The exception is caught, and every following item shows "0 messages". A false zero looks exactly like a true one.
→ One connection per unit of work. On failure, write `ERROR`, never `0`. A counter that cannot fail is not a counter.

**4. Two `git fetch` at once on the same clone.** Message: "cannot lock ref refs/remotes/origin/main". The next runs succeed, so it looks like chance.
→ One single lock (`flock`) for **all** writers of a clone: systemd units, cron jobs and hand-run scripts.

**5. A check that reads a stale local copy.** An end-of-turn hook reported requests "without answer" whose answers existed, published from another machine. It was reading a working copy weeks behind.
→ A check reads the **published** state (`git ls-tree origin/main`, `git show origin/main:path`) after a time-bounded fetch. If that fails, it falls back to the old behaviour and says so.

## The after-the-fact check that found them all

The send log did not find these defects: it said "SENT OK" everywhere. They were found by comparing, letter by letter, the body **actually archived** in the sent folder, looked up by Message-ID, with the intended text. 179 sends compared gave one swapped body and six lost accents.

→ After any parallel run, compare the real product with the intent, unit by unit, starting with the pairs sent in the same second.

## What not to conclude

Do not go back to a single runner. Parallelising was the right decision: a duplicate send costs less than no send at all. The lesson is to look for shared resources **before** parallelising, then to check the product **after**.

## Counter-tests

- Run two instances in the same second with two different bodies: each must arrive intact.
- Send "Türkiye Rzeszów" and read the bytes on arrival.
- Cut the connection in the middle of an export: the output must say ERROR.
- Run two fetches at once on the clone: the second must wait, not fail.
- Point the check at a deliberately stale copy: it must see the published answer.
