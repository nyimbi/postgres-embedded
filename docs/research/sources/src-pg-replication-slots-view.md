# src-pg-replication-slots-view
- title: PostgreSQL documentation: pg_replication_slots
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/view-pg-replication-slots.html
- fetched: 2026-12-18
- sha256: 31be7f96ab4bc7596f92d6bfff573e0fa256dba46acf708f2759ef3d24408076
- conversion: trafilatura 2.0 (markdown)
- locator: "keyword selection from the stored markdown"
- locator: "keyword selection from the stored markdown"

## Passage 1
- locator: "selected from the stored markdown"

> | True if this is a logical slot that was synced from a primary server. On a hot standby, the slots with the synced column marked as true can neither be used for logical decoding nor dropped manually. The value of this column has no meaning on the primary server; the column value on the primary is default false for all slots but may (if leftover from a promoted standby) also be true.                                                                                                                                                                                                                                                                                                 |

## Passage 2
- locator: "selected from the stored markdown"

> The reason for the last slot synchronization skip. Slot synchronization occurs only on standby servers and thus this column has no meaning on the primary server. It is relevant mainly for logical slots on standby servers whose

## Passage 3
- locator: "selected from the stored markdown"

> | The address (`LSN`{.literal}) of oldest WAL which still might be required by the consumer of this slot and thus won\'t be automatically removed during checkpoints unless this LSN gets behind more than [max_slot_wal_keep_size](runtime-config-replication.html#GUC-MAX-SLOT-WAL-KEEP-SIZE){.xref} from the current LSN. `NULL`{.literal} if the `LSN`{.literal} of this slot has never been reserved.                                                                                                                                                                                                                                                                                         |

## Passage 4
- locator: "selected from the stored markdown"

> | `safe_wal_size`{.structfield} `int8`{.type}                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |

## Claim

pg_replication_slots shows each slot's active state and the LSNs (restart_lsn, confirmed_flush_lsn) that determine retained WAL.

## Stop

Nothing about consuming the changes.
