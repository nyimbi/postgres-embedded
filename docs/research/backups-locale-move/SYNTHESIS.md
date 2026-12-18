# Synthesis: incremental backups, builtin locale, parallel dump, moving pgdata

Derived from this folder's `README.md` (2026-12-18, PostgreSQL 18.6 as bundled). The README's own
source archive (`sources/postgresql-18.6/`) is not present in this checkout, so every claim below
is reported from the README, not re-verified against the archived bytes. Spikes quoted are the
README's runs of the bundled binaries on macOS arm64.

## Executive synthesis

Four independent decisions, one theme: PostgreSQL 18.6 already contains the mechanisms this
package needs, and the wrapper's job is to choose defaults that cannot silently corrupt data.
Incremental backups are only possible with WAL summarization enabled, so `basebackup()` enables
it rather than exposing a separate opt-in. The default locale is chosen for stability across
libc upgrades (builtin `C.UTF-8`) rather than inheritance from `LANG`. Parallel dump is a
documented option pair with no new code. Moving a data directory has no PostgreSQL tool at all
and is the one item that remains a procedure rather than a feature.

## Problem framing

The questions are what a database wrapper must get right when it owns the cluster: can a backup
chain be taken and verified; will text indexes survive a platform upgrade; can large dumps be
sped up; can the cluster be relocated without corrupting it. Each is answered against the
bundled 18.6 binaries, with the failure mode named: a chain without summaries cannot be taken,
a libc collation change can invalidate indexes, a dump flags only work per format, and a moved
directory breaks on stored absolute paths.

## Historical context and evolution

The README records the mechanisms as they exist in 18.6: `pg_basebackup --incremental` consuming
WAL summaries from the WAL summarizer (`summarize_wal`, `wal_summary_keep_time` default 10 days),
`pg_combinebackup` rebuilding a full backup from a chain, a builtin locale provider whose Unicode
tables change only with a PostgreSQL major, and `pg_upgrade` copying `template0`'s encoding,
provider and locale from the old cluster. It also records what has not changed: `pg_dump -j`
still requires the directory format, and no PostgreSQL tool exists for moving a data directory.
The direction is that more cluster semantics move into the server's own catalogs, and the
wrapper can rely on them instead of reimplementing them.

## Theoretical underpinnings

- **Incremental backup correctness**: a chain is restorable iff every WAL summary between the
  prior backup's start LSN and the new backup's start LSN is present, i.e.
  `required = [LSN_start(prev), LSN_start(cur))` and `available ⊇ required`. The README's error
  without summarization is exactly the violation of that condition, and `wal_summary_keep_time`
  bounds how long `available` can satisfy it.
- **Page checksums**: `pg_combinebackup` does not recompute checksums, so a chain is valid only
  if the checksum state is constant: `checksums(full) = checksums(incr) = checksums(combined)`.
  The README's rule (take a new full backup after `enable_checksums()`) is that invariant stated
  as a procedure.
- **Collation stability**: with builtin `C.UTF-8`, sort order is code-point order, which is a
  total order fixed by Unicode scalar values and independent of libc: for strings `a`, `b`,
  `a < b iff codepoint(a) < codepoint(b)`, so a glibc upgrade cannot change it. Case mapping
  and regex classes depend on PostgreSQL's Unicode tables, which change only at a major
  version, and `pg_upgrade` detects objects depending on them when the Unicode version changes.
- **Space bound for a chain**: storage cost is `S(n) = size(full) + Σ size(incr_i) + retained WAL`
  with `retained WAL <= wal_summary_keep_time × WAL rate`, so
  the README's 42 MB full versus 22 MB incremental (100k rows, one row changed) shows the
  incremental saving is dominated by the streamed 16 MB WAL segment, not by the changed pages.
- **Relocation invariant**: for a stopped cluster, all stored path references are
  `{postmaster.opts (rewritten), postmaster.pid (absent), pg_tblspc symlinks, user-written
  postgresql.auto.conf entries}`; moving is safe iff each is rewritten or absent, plus the
  package's own lock/socket keys in the runtime directory.

## SOTA synthesis

For each question, the best documented method in 18.6:

- Backups: full + incremental base backups with WAL summaries, combined with `pg_combinebackup`,
  verified with `pg_verifybackup` (documented as verifying all three kinds; the README spiked
  all three as successfully verified).
- Locale: builtin provider with `C.UTF-8` and `LC_COLLATE`/`LC_CTYPE` = `C`, with the UTF-8
  encoding requirement and `pg_upgrade` compatibility recorded.
- Dumps: directory-format `pg_dump -j N` and `pg_restore -j N` for custom/directory formats.
- Relocation: no tool; the README's inventory of path references is the state of the art, and
  it is a procedure the package must implement itself.

## Contested and open questions

- Does a chain spanning a checksum-state change really produce invalid checksums on restore, or
  only a verification warning? The README states the risk; it is not tested end to end.
- `wal_summary_keep_time` (10 days) bounds how old an anchor can be; what happens to a user's
  weekly backup schedule beyond it is not recorded.
- Whether ICU (rejected for ~30 MB per wheel) becomes worth its size as users outside Latin
  collations arrive is an open product question.
- Moving a data directory: the inventory is from reading the server's behaviour; a full
  relocation test (including tablespaces and an absolute `archive_command`) is not recorded.
- Whether parallel dump actually improves this package's dump paths at realistic sizes is not
  measured.

## Implications for design

- `basebackup()` enabling `summarize_wal` itself is the right side of the failure: the cost of
  forgetting is discovered at the first incremental, after the anchor is unusable.
- `enable_checksums()` must invalidate existing incremental chains, and the documentation must
  say so beside the method.
- A default locale is a persisted compatibility promise: changing it later changes user results,
  so it deserves the HANDOFF's "open decision" status rather than an implicit inheritance.
- The relocation procedure should be a checked function with a pre-move inventory, not a README
  paragraph, because every path it misses is a corrupted cluster.
- Parallel dump needs only correct format pairing; the value is in the default chosen, not in new
  machinery.

## Gaps and next research

- Re-archive the sources the README cites (`sources/postgresql-18.6/` is absent), so its claims
  can be re-read rather than trusted.
- Test the checksum-change chain end to end, and the `wal_summary_keep_time` expiry case.
- Measure dump time with and without `-j` on a representative database.
- Write and execute a relocation test covering tablespaces, a socket directory, and an absolute
  path in `postgresql.auto.conf`.
- Decide the locale default with a written record of the glibc risk it forestalls, and revisit
  ICU's size tradeoff when non-Latin users appear.
