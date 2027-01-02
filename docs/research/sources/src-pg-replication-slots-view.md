# src-pg-replication-slots-view
- title: PostgreSQL documentation: pg_replication_slots
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/view-pg-replication-slots.html
- fetched: 2026-12-18
- sha256: 31be7f96ab4bc7596f92d6bfff573e0fa256dba46acf708f2759ef3d24408076
- conversion: trafilatura 2.0 (markdown)
- locator: "keyword selection from the stored markdown"

## Passage 1 (restart_lsn / max_slot_wal_keep_size)
- locator: "selected from the stored markdown"

> | The address (`LSN`{.literal}) of oldest WAL which still might be required by the consumer of this slot and thus won\'t be automatically removed during checkpoints unless this LSN gets behind more than [max_slot_wal_keep_size](runtime-config-replication.html#GUC-MAX-SLOT-WAL-KEEP-SIZE){.xref} from the current LSN. `NULL`{.literal} if the `LSN`{.literal} of this slot has never been reserved. |

## Passage 2 (wal_status)
- locator: "selected from the stored markdown"

> | `wal_status`{.structfield} `text`{.type} |
>
> - `unreserved`{.literal} means that the slot no longer retains the required WAL files and some of them are to be removed at the next checkpoint. This typically occurs when [max_slot_wal_keep_size](runtime-config-replication.html#GUC-MAX-SLOT-WAL-KEEP-SIZE){.xref} is set to a non-negative value. This state can return to `reserved`{.literal} or `extended`{.literal}.

## Passage 3 (safe_wal_size)
- locator: "selected from the stored markdown"

> | `safe_wal_size`{.structfield} `int8`{.type} |
>
> The number of bytes that can be written to WAL such that this slot is not in danger of getting in state \"lost\". It is NULL for lost slots, as well as if `max_slot_wal_keep_size`{.varname} is `-1`{.literal}.

## Claim

`pg_replication_slots` shows each slot's active state and the LSNs (`restart_lsn`, `confirmed_flush_lsn`) that determine retained WAL, plus `wal_status`, `safe_wal_size`, and the `max_slot_wal_keep_size` bound that governs when retained WAL may be removed / when a slot is in danger of being lost.

## Stop

Nothing about consuming the changes.
