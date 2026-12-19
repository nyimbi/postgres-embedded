### #2877 SFTP repo: restore fails with libssh2 error [-9]/[-37] (TIMEOUT/EAGAIN) on long restores — not covered by #2793's stale-connection reconnect fix
state: open  by: ClaytonAzzopardi

pgBackRest version: 2.59.1

PostgreSQL version: 15

Operating system/version:
- Database/client hosts (repo2 is accessed from here): Ubuntu 22.04.5 LTS (Jammy Jellyfish), kernel 5.15.0-161-generic, x86_64
- Repository host (repo2, SFTP server): Windows Server, OpenSSH Server OpenSSH_for_Windows_9.5p2, LibreSSL 3.8.2 (in-box Microsoft Feature-on-Demand, confirmed native 64-bit, C:\Windows\System32\OpenSSH\sshd.exe)

Installed from: package (apt, per the Linux hosts)

Relevant pgbackrest.conf (repo2 block):
repo2-type=sftp
repo2-path=<redacted>
repo2-sftp-host-key-check-type=strict
repo2-sftp-host-key-hash-type=sha256
repo2-bundle=y
repo2-bundle-size=64MiB
repo2-block=y
repo2-retention-full=3
repo2-retention-diff=6
repo2-retention-archive-type=diff
repo2-retention-archive=6
process-max=4

Describe the issue:

A restore from an SFTP repo reproducibly fails ~15-28 minutes in, with:

ERROR: [041]: raised from local-N protocol: unable to open file '<path>' for read: libssh2 error [-9]
       [FileOpenError] on 2 retries from ~120000-195000ms: unable to open file '<path>' for read: libssh2 error [-9]

(also seen as libssh2 error [-37] on some attempts — LIBSSH2_ERROR_EAGAIN, interchangeably with -9/LIBSSH2_ERROR_TIMEOUT)

This looks like the same underlying issue as #2772 / the fix in #2793 ("Reconnect SFTP storage after the server drops an idle connection," shipped in 2.59.0) — but that fix's trigger condition doesn't cover the error codes this installation produces.

Root cause, located in source: storageSftpConnLost() in src/storage/sftp/storage.c (2.59.1) only treats the following as "connection lost → reconnect": LIBSSH2_ERROR_SOCKET_RECV, LIBSSH2_ERROR_SOCKET_TIMEOUT (-30, distinct from -9), LIBSSH2_ERROR_SOCKET_DISCONNECT, LIBSSH2_ERROR_BAD_USE, and (for LIBSSH2_ERROR_SFTP_PROTOCOL) LIBSSH2_FX_FAILURE/LIBSSH2_FX_CONNECTION_LOST/LIBSSH2_FX_NO_CONNECTION — which covers #2772's original -31/sftp error [4], but not LIBSSH2_ERROR_TIMEOUT (-9) or LIBSSH2_ERROR_EAGAIN (-37). A session producing these two codes never triggers reconnect; it just retries the same (wedged) session via the generic retry wrapper, which can never succeed.

Evidence the SSH session itself stays healthy throughout the stall: strace -f -tt -T attached to the worker process shows a clean poll()/recvfrom()(80 bytes)/sendto()(48 bytes) cycle repeating every ~30s — a normal SSH keepalive@openssh.com exchange — continuing for the entire multi-minute stall and even for several minutes after the main process reports aborted. The TCP connection and SSH protocol layer are fully alive; one specific SFTP request on that channel simply never gets a reply.

Ruled out (each independently verified, not assumed):
- File corruption — pgbackrest repo-get and raw sftp get both succeed cleanly and quickly on the exact files that fail during restore.
- Concurrency/contention — reproduces identically at --process-max=1 (zero parallelism) and --process-max=4.
- The process-max = bundle count workaround from #2772 — tested at --process-max=10 (matching this backup's actual bundle count, 6+4). Failed anyway, and sooner (15m07s vs. the usual 15-28 min range), on yet another different file. This workaround only works when process-max can cover the restore's entire file count simultaneously; it doesn't scale to a multi-TB database with orders of magnitude more files than bundles.
- --io-timeout=300 (5x default) — identical failure, identical retry timing, ruling out "just needed more patience."
- SSH rekeying — RekeyLimit 0 on the SFTP server, verified active via sshd -T; identical failure. Also confirmed via libssh2's own source: no client-initiated rekey trigger exists at all.
- Server-side idle timeout — ClientAliveInterval/ClientAliveCountMax tested; identical failure (and is what's generating the 30s keepalive traffic seen in strace).
- Network path — full packet capture across an entire failing run shows zero TCP-level anomalies (no resets, no zero-windows) for the whole stall.
- Antivirus on the repo host — Windows Defender real-time scanning excluded for the repo path and sshd.exe/sftp-server.exe; identical failure.
- Reproduces on two different client hosts against the same repo, and across three different backup sets (a .pgbi block-incremental file needing one backup-chain directory, one needing two, and a plain .zst file from a backup predating repo-block even being enabled) — rules out anything specific to one host, one file, or one backup shape.

Suggested fix: extend storageSftpConnLost()'s switch statement to also treat LIBSSH2_ERROR_TIMEOUT and LIBSSH2_ERROR_EAGAIN as reconnect-worthy, at minimum after the existing retry budget on that specific open/read is exhausted.

Separately observed, possibly related: the restore:local worker subprocess that hits this error does not exit when the main restore process reports aborted — it keeps running (confirmed via ps, 10+ minutes of continued CPU time) until manually killed. Observed on every failed run.

### #773 restore "dry-run"
state: open  by: sfrost

Feature request.

It'd be nice if there was a dry-run or similar mode to be able to test out what is going to happen on a restore.

Specific things that would be good to show are what tablespaces exist, where they'll get restored to, based on the current configuration/parameters passed, any other symlinks that exist and where they will be restored and where they'll be pointing to (eg: pg_wal), and if those directories already exist and are correctly set up, or not.  Basically, do what's possible easily without making any changes to the system to see if the restore will be successful.

### #2863 Add bundle checksums to repository format 6.
state: open  by: dwsteele

In format 6 each bundle has a SHA-256 checksum and size stored in a new [backup:bundle] section of the manifest, and files stored in a bundle no longer have a repo checksum. Files stored outside a bundle keep their repo checksum since resume and verify use it.

Verify reads each bundle once instead of reading each file in the bundle with a separate ranged read, which means fewer requests on object stores. The bundle checksum covers every byte in the bundle, so block maps can be stored apart from the blocks in a bundle without a checksum of their own.

Each manifest stores only the bundles written by its backup. Verify counts the bundled files in each backup by bundle while walking the manifest, including bundles stored by a prior backup, and resolves the counts against the bundle results after all jobs complete. A bundle that fails verification is reported once for each backup that uses it. A bundle that is not in any loaded manifest, e.g. because the manifest of the backup that stored it is missing, is reported as not found. When --set selects a backup with bundled files in a prior backup, the prior backups are verified as well, as is already done for block incremental.

---

This also allows us to change the bundle formatting. In particular, to move the block maps into their own area instead of interleaved with the block maps. This will improve the performance for backup (which does not read the block lists) and restore (which reads the block lists after reading the block maps).

### #2875 Increasing Buffer-Size
state: open  by: Delkady

Hello,

We previously used data protection software from a market leader. Unfortunately, backing up PostgreSQL with this expensive software was more akin to a file-system backup. We therefore switched to pgbackrest and now back up to S3 in our premise. This has allowed us to manage our backups in a consistent and transparent way, rather than leaving the entire task to a software that generates thousands and thousands of lines in its logs.

However Backup and Restore times have doppeled. So we tried to increase max-processes which did accelerate the jobs. We thought to manipulate Buffer-Size in pgbackrest configuration  to improve performance further. Unexpectedly the performance degraded and durations of restrores increased again.

My Question is : what affect does Buffer-Size config parameter have? and are there any recommended adjustment of it?

Regards
Dalia

### #2866 Proposal: `aes-256-gcm`, an authenticated repository cipher
state: open  by: j0uinim

This follows [#1534](https://github.com/pgbackrest/pgbackrest/issues/1534) and [#2324](https://github.com/pgbackrest/pgbackrest/issues/2324) (both are closed).

**In short**

- **The cipher:** a new `repo-cipher-type=aes-256-gcm`. It is Tink's AES-GCM-HKDF streaming AEAD with its
  `AES256_GCM_HKDF_1MB` parameters, unchanged, on OpenSSL primitives. Every stream is bound to its logical
  identity, so a stream that was changed, cut short, extended, or copied to another name, backup or
  stanza is refused before any of its plaintext is used.
- **It is built:** [aes-256-gcm-cig](https://github.com/j0uinim/pgbackrest/tree/aes-256-gcm-cig) adds three commits, ending
  at `01eec2398`, on top of upstream `main` at `3b9f27c08`, and all 37 jobs of the [project's CI](https://github.com/j0uinim/pgbackrest/actions/runs/36867365064) pass on it.
  Two of the commits are standalone fixes that can be taken first: `cryptoRandomBytes()` now checks the result of
  `RAND_bytes()`, and `src/common/io/read.c` no longer sets end of file while filtered output is still buffered (a
  filter that holds output until the end of its input, as an AEAD does, lost the end of a large file read by lines).
- **The format:** a new repository format 7. `aes-256-cbc` and formats 5 and 6 are unchanged on disk.
- **Part B is a proposal only:** repository-level changes against rollback and deletion, which an AEAD
  alone cannot stop. Nothing of it is built.
- **Why an issue and not a PR:** several choices are yours to make: a key instead of a passphrase,
  OpenSSL 3.0.8 or later for this cipher type, and format 7. I am happy to change any of them before a PR.

### Why

`aes-256-cbc` is unauthenticated. Integrity today comes from checks on the decrypted plaintext (the
SHA-1 in WAL names, the manifest checksums, compression framing), and none of them is a keyed MAC. The
key and IV come from `EVP_BytesToKey` with one iteration (`src/common/crypto/cipherBlock.c`). [OWASP ASVS 5.0 lists CBC as legacy](https://github.com/OWASP/ASVS/blob/v5.0.0/5.0/en/0x92-Appendix-C_Cryptography.md): "for ANY use of CBC mode there MUST be an associated hashing MAC algorithm".

### The design (Part A)

**Construction: Tink's, with no deviation.**

- A 40-byte header: `0x28 + salt(32) + nonce prefix(7)` (`+` is concatenation), random per stream.
- The stream key is `HKDF-SHA256(key, salt, info = associated data)`. GCM's own AAD is empty, as in
  Tink, so a wrong identity gives a wrong key and segment 0 fails.
- The nonce is `prefix + segment number + last-segment flag`, with 1 MiB segments. The flag is what
  catches truncation at a segment boundary and appended data.
- No segment's plaintext is released before its tag verifies; OpenSSL returns GCM plaintext before it
  checks the tag, so the filter holds it. A failure is final, and Tink's `0x18` header (a 16-byte key)
  is refused.
- The overhead is 40 bytes per stream plus 16 per segment.
- Two restrictions of Tink's input domain, neither of which changes a ciphertext: the associated data
  (AD) is at most 32768 bytes, and a key is exactly 32 bytes.

**Identity.** The AD is `"pgbackrest" + "007" + "aes-256-gcm" + stanza + kind + fields...`, each
NUL-terminated. The identity always comes from authenticated metadata (the manifest, the block map) or
from where the stream is stored, never from the stream itself. Paths are repository-relative, so moving
a whole repository keeps working.

| Stream                                             | Bound to                                                                                     |
| -------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| Info file                                          | `info`, its name                                                                             |
| WAL file (incl. `.partial`, `.history`, `.backup`) | `archive`, the whole stored name: archive id, checksum, compression extension                |
| Backup file, stored alone or bundled               | `file`, the label that wrote it, the manifest name                                           |
| Block-incremental super block / block map          | `super-block`, label, manifest name, offset / `block-map`, label, manifest name              |
| Manifest                                           | the name it is stored under; the final manifest is written directly, not copied from `.copy` |

**Keys.**

- `repo-cipher-pass` must be the canonical base64 of exactly 32 random bytes (`openssl rand -base64 32`).
  Subpasses are 32 random bytes. There is no password-based key derivation.
- This is exactly Tink's key model, so Tink itself is the test oracle.
- A human password is refused at option validation. So are two repositories with the same key, and a
  key equal to another repository's `aes-256-cbc` passphrase.

**Format 7.**

- A stanza is created at format 7 only with `aes-256-gcm`, and `aes-256-gcm` only at format 7.
- A standalone object starts with `PGBR007G`. Raw streams (bundled files, super blocks, maps) are reached
  only through an authenticated manifest.
- The decrypter comes from the configuration, never from the object. The info files record `cipher-type`
  inside their authenticated content, and anything but exactly `PGBR007G` (`Salted__`, `PGBR006_`, a raw
  stream) is refused before decryption, so there is no downgrade to CBC.
- Moving to the new cipher means a new stanza; nothing is re-encrypted in place.
- For `aes-256-cbc`, only things outside the files change: a cipher spec's log line shows its stanza, the
  packs carry the stanza and label, the two standalone fixes apply, the key-reuse check covers CBC
  passphrases, and a block map with bytes after its last item now fails the restore.

**OpenSSL 3.0.8 or later, for this cipher type only.**

- The AD goes to HKDF as `info`, whole, as in Tink, and an identity carries a data-directory path.
- OpenSSL caps `info` at 1024 bytes in 1.1.1 and 2048 bytes in 3.0.0 to 3.0.7 (`HKDF_MAXBUF`), and at
  32 KiB from 3.0.8 (`HKDF_MAXINFO`). CI's Ubuntu 22.04 jobs (3.0.2) found the 3.0.0 to 3.0.7 limit.
- Older builds keep every other feature and refuse this cipher type at option validation, saying why.
  The project's 1.1.1 floor is unchanged.
- I rejected hashing the AD (it changes what is bound) and writing HKDF over HMAC (crypto of our own).

### Testing

- **CI:** all 37 jobs at `01eec2398`. That includes unit tests at 100% coverage, valgrind, every Linux
  distribution, macOS, FreeBSD, arm64 and emulated architectures, the docs, `code-format` and lint.
  - The integration test's PostgreSQL 18 row now runs with `aes-256-gcm` instead of `aes-256-cbc`: backup,
    standby restore, timeline switch and expire, on RHEL 10.
  - On Ubuntu 22.04 the cipher type is refused, and everything else passes.
- **Tink:** Tink's 8 published known-answer vectors, byte-exact in both directions, plus production-
  parameter vectors made by tink-java. Interop with tink-java's `AES256_GCM_HKDF_1MB` both ways: 78 of 78.
- **Tamper tests,** each asserting the exact error, at the cipher, format and command levels.
- **Every tamper assertion fails against a deliberately weakened build:** 89 weakenings, all caught.

<details><summary>Test details</summary>

- **Known answers:** Tink's 8 vectors use other parameter sets (SHA-1/256/512, 16- and 32-byte derived
  keys, 64/120/128-byte segments), with input and output split at 1, 7, 64 and 1024 bytes. The
  production-parameter vectors are for 0, 1, 1048520 and 1048521 bytes.
- **Interop:** at 0 bytes, 1 byte, a full first segment and +1, and two segments and +1. The filter also
  refuses Tink-made tampered streams with the expected error.
- **Cipher level:**
  - every byte of a 4-segment stream flipped, and every header field, segment and tag at the production
    parameters;
  - truncation at every boundary, inside a segment, to the header and to empty;
  - appended bytes and segments; segments swapped, duplicated and dropped; segment and header splices;
    a wrong key or AD;
  - the same errors when fed one byte at a time.
- **Identity:** a wrong value in each identity field (34 pairs, every field and every pair of kinds that
  share fields), and fields moved, merged, split, added and removed. Prefix downgrades.
- **Command level:**
  - `archive-get` with a flipped bit in one repository's copy of a multi-segment WAL: the next repository
    is tried and the WAL recovered.
  - `restore` fails on a tampered backup file, two bundled files exchanged, a file moved between backups, a
    tampered or foreign manifest (before writing any file), and a tampered super block or block map.
  - `verify` reports cut or changed WAL and backup files, a WAL file copied into a backup, and swapped
    super blocks or WAL files.
- **Weakened builds:** 18 weakenings of the cipher core, 49 of the wiring and 22 for the tamper suite.
- **What was run on the tree before the rebase:** the weakened builds, the Tink interop, and the RHEL 8
  (OpenSSL 1.1.1k) refusal. Since then the cipher code has changed only in its OpenSSL gate and message.

</details>

### What Part A does not close

- **Rollback to an older version of one identity.**
  - Every version of an info file decrypts.
  - A `.history` or `.backup` file can be replaced by an older one.
  - A resumed backup stores again under the same identity. `restore` refuses the older file by the
    manifest checksum, but `repo-get` returns it, and a block-incremental backup can build on a replayed
    map.
- **`archive-get` errors reach PostgreSQL as "not found".** pgBackRest's codes are all within 25..125, so a
  tampered or deleted WAL can end recovery early and silently, as any `archive-get` error can today.
- **Deletion and overwrite** by the writer credential.
- **Keys held only on repository hosts** are compared only by a process that knows both.
- **An HKDF older than the build.** A binary run with an older 3.0.x library, or with a 3.0.0 to 3.0.7 FIPS
  provider, is not refused at start; it fails closed at key derivation.
- **Key material in process memory** is not locked or specially cleared.

Part B addresses the first three.

### Part B (proposal, not built)

For stores that can enforce write-once (e.g. S3 with versioning and Object Lock, and a writer credential
that cannot delete). You may prefer it behind its own option ("append-only mode"), or as a follow-up.

1. **Write-once, sequence-numbered info files** under keyed names, with no `.copy`. Readers take the
   highest sequence that authenticates, and reconstruct becomes read-only.
2. **A checksum in `.history` and `.backup` names,** as for segments.
3. **An `archive-get` exit contract:** 0 found; 1 not found and not expected; 255 for every error and for
   a file that authenticated evidence says must exist.
4. **An append-only writer** with a separate expire credential, and no `resume`.
5. **Unpredictable names:** a random tag in archive, backup-file and manifest names, and random bundle ids.
6. **Conditional writes** (`If-None-Match: *` on S3), with a read-back check after a retried write that
   landed.
7. **`start-after` in storage listing,** for `archive-get`'s evidence lookups.

<details><summary>Why each is needed</summary>

1. **Rollback.**
   - A load falls back to `.copy` on any error (`src/info/info.c`, `src/info/infoBackup.c`).
   - A rolled-back `backup.info` is not just a stale list. `infoBackupLoadFileReconstruct` rejects on-disk
     backups whose database id is not in the loaded history, and `expire` then removes every backup
     directory absent from `backup.info`.
   - A missing `backup.manifest` makes reconstruct drop that backup.
   - The keyed name is an HMAC under a key derived from the repository key. Two concurrent saves of one
     version target the same name, so an exclusive write admits one, and the loser reloads and re-applies.
     No cross-host lock is needed.
2. **`.history` and `.backup`** are pushed without a checksum, and a same-named push overwrites
   (`push/file.c`). Readers would refuse two authenticating candidates with different checksums.
3. **The exit contract.**
   - PostgreSQL uses a restored file only on exit 0. It treats any status up to 125 as "not available"
     and may then end recovery. It aborts only above 125 or on a signal (`xlogarchive.c`, `wait_error.c`).
   - Measured on PostgreSQL 18.6: a `restore_command` exiting 42 (pgBackRest's read-error code) in the
     middle of the WAL range gives `redo done` and a new timeline, with no warning.
   - I walked every `restore_command` call site in PostgreSQL 18 to check that each legitimate absence
     still gets 1. The evidence is a backup's archive range, a later authenticated file on the same
     timeline, a later timeline's history, or a keyed marker written after each push.
4. **The writer deletes** in `expire-auto`, resume clean-up, removal of an unusable earlier backup, and the
   `latest` link on object stores, and every info save overwrites. In format 7 the writer would never
   delete or overwrite.
5. **Under exclusive writes,** a predictable name (the next segment, a timestamp label) can be taken first
   by anyone with write access. `archive-push` would never list or read candidates, so its cost does not
   grow with junk in the repository.
6. **`httpRequestResponse` resends after any failure,** so a write that landed but lost its response
   gets `412` on the resend. The writer then compares a SHA-256 of what it sent, which is unique per
   write because of the random salt.
7. **The S3 driver lists with `prefix` and continuation tokens only** (`src/storage/s3/storage.c`).

On posix, SFTP or CIFS the writer can always unlink, so items 1 and 4 fully protect only stores that
refuse delete and overwrite by policy.

</details>

### Questions

1. **A key instead of a passphrase.** Is a 32-byte random key in canonical base64 acceptable for this
   cipher type? A password KDF would cost on every synchronous `archive-get`, which runs once per WAL
   segment and loads `archive.info` each time. Are subpasses as 32 random bytes, used decoded, fine?
2. **OpenSSL 3.0.8 or later for this cipher type only,** with the 1.1.1 floor unchanged? This leaves out
   3.0.0 to 3.0.7, e.g. Ubuntu 22.04 (3.0.2).
3. **The digest on an `aes-256-gcm` spec.** Since `3b9f27c08`, `infoNew()` and the block cipher assert that
   a spec has a digest. `aes-256-gcm` ignores it, and format 7 stores none, so a new subpass carries
   SHA-256 only to pass the checks. Would you rather limit the checks to formats before 7?
4. **Format 7.** Is `G` the header byte you want, and should format 7 also allow `aes-256-cbc`? The branch
   allows only `aes-256-gcm` there.
5. **Scope.** Should Part B come with the cipher, behind its own option, or later? Should the exit contract
   apply to every cipher, since the early end of recovery exists today?
6. **Standby and exit 255.** With 255 for every error, a standby stops during a storage outage. I chose
   that because PostgreSQL passes `restore_command` no mode, and a "not found" at promotion becomes the end
   of WAL. Would you prefer different semantics on a standby?
7. **Duplicate check.** Part B moves `ArchiveDuplicateError` from `archive-push` to readers and `verify`.
   Should an option keep the push-time check?
8. **Other stores.** How should docs and validation treat posix, SFTP, CIFS, GCS and Azure, where
   write-once is enforced differently or not at all?
9. **Tests.** The cipher core takes its parameters from a struct, so Tink's other parameter sets can be
   tested; the production type always uses `AES256_GCM_HKDF_1MB`. Is that acceptable?
10. **FIPS.** Is AES-GCM with the caller's nonce, as Tink's construction sets it, accepted by OpenSSL 3's
    FIPS provider? I have not checked.

If the design, or a revised one, is agreed, I will open the PR against `integration` in whatever split
you prefer, and rework it to your review. Thank you for considering it.