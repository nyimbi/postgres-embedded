# src-pgbench
- title: PostgreSQL documentation: pgbench
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/pgbench.html
- fetched: 2026-12-18
- sha256: c0640e31b910a38ff93a194fd087a1278e30224dd51a08419307a5a8066ef667
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'starting vacuum...end. transaction type:' in the stored markdown"
- locator: "passage starting 'starting vacuum...end. transaction type:' in the stored markdown"
- locator: "passage starting 'starting vacuum...end. transaction type:' in the stored markdown"
- locator: "passage starting 'starting vacuum...end. transaction type:' in the stored markdown"
- locator: "passage starting 'starting vacuum...end. transaction type:' in the stored markdown"
- locator: "passage starting 'starting vacuum...end. transaction type:' in the stored markdown"
- locator: "passage starting 'starting vacuum...end. transaction type:' in the stored markdown"
- locator: "passage starting 'starting vacuum...end. transaction type:' in the stored markdown"
- locator: "passage starting 'starting vacuum...end. transaction type:' in the stored markdown"

## Passage 1
- locator: "passage starting 'starting vacuum...end. transaction type:' in the stored markdown"

> starting vacuum...end. transaction type: <builtin: TPC-B (sort of)> scaling factor: 1 query mode: simple number of clients: 10 number of threads: 1 maximum number of tries: 10 number of transactions per client: 1000 number of transactions actually processed: 6317/10000 number of failed transactions: 3683 (36.830%) number of transactions retried: 7667 (76.670%) total number of retries: 45339 number of transactions above the 50.0 ms latency limit: 106/6317 (1.678 %) latency average = 17.016 ms latency stddev = 13.283 ms initial connection time = 45.017 ms tps = 186.792667 (without initial connection time) statement latencies in milliseconds, failures and retries: 0.006 0 0 \set aid random(1, 100000 * :scale) 0.001 0 0 \set bid random(1, 1 * :scale) 0.001 0 0 \set tid random(1, 10 * :scale) 0.001 0 0 \set delta random(-5000, 5000) 0.385 0 0 BEGIN; 0.773 0 1 UPDATE pgbench_accounts SET abalance = abalance + :delta WHERE aid = :aid; 0.624 0 0 SELECT abalance FROM pgbench_accounts WHERE aid = :aid; 1.098 320 3762 UPDATE pgbench_tellers SET tbalance = tbalance + :delta WHERE tid = :tid; 0.582 3363 41576 UPDATE pgbench_branches SET bbalance = bbalance + :delta WHERE bid = :bid; 0.465 0 0 INSERT INTO pgbench_history (tid, bid, aid, delta, mtime) VALUES (:tid, :bid, :aid, :delta, CURRENT_TIMESTAMP); 1.933 0 0 END;

## Passage 2
- locator: "passage starting 'starting vacuum...end. transaction type:' in the stored markdown"

> starting vacuum...end. transaction type: <builtin: TPC-B (sort of)> scaling factor: 1 query mode: simple number of clients: 10 number of threads: 1 maximum number of tries: 1 number of transactions per client: 1000 number of transactions actually processed: 10000/10000 number of failed transactions: 0 (0.000%) number of transactions above the 50.0 ms latency limit: 1311/10000 (13.110 %) latency average = 28.488 ms latency stddev = 21.009 ms initial connection time = 69.068 ms tps = 346.224794 (without initial connection time) statement latencies in milliseconds and failures: 0.012 0 \set aid random(1, 100000 * :scale) 0.002 0 \set bid random(1, 1 * :scale) 0.002 0 \set tid random(1, 10 * :scale) 0.002 0 \set delta random(-5000, 5000) 0.319 0 BEGIN; 0.834 0 UPDATE pgbench_accounts SET abalance = abalance + :delta WHERE aid = :aid; 0.641 0 SELECT abalance FROM pgbench_accounts WHERE aid = :aid; 11.126 0 UPDATE pgbench_tellers SET tbalance = tbalance + :delta WHERE tid = :tid; 12.961 0 UPDATE pgbench_branches SET bbalance = bbalance + :delta WHERE bid = :bid; 0.634 0 INSERT INTO pgbench_history (tid, bid, aid, delta, mtime) VALUES (:tid, :bid, :aid, :delta, CURRENT_TIMESTAMP); 1.957 0 END;

## Passage 3
- locator: "passage starting '\\set aid random(1, 100000 * :scale) \\set' in the stored markdown"

> \set aid random(1, 100000 * :scale) \set bid random(1, 1 * :scale) \set tid random(1, 10 * :scale) \set delta random(-5000, 5000) BEGIN; UPDATE pgbench_accounts SET abalance = abalance + :delta WHERE aid = :aid; SELECT abalance FROM pgbench_accounts WHERE aid = :aid; UPDATE pgbench_tellers SET tbalance = tbalance + :delta WHERE tid = :tid; UPDATE pgbench_branches SET bbalance = bbalance + :delta WHERE bid = :bid; INSERT INTO pgbench_history (tid, bid, aid, delta, mtime) VALUES (:tid, :bid, :aid, :delta, CURRENT_TIMESTAMP); END;

## Passage 4
- locator: "passage starting 'so that values drawn more often are not ' in the stored markdown"

> so that values drawn more often are not trivially correlated. For instance, the following pgbench script simulates a possible real world workload typical for social media and blogging platforms where a few accounts generate excessive load:

## Passage 5
- locator: "passage starting 'A successful run will exit with status 0' in the stored markdown"

> A successful run will exit with status 0. Exit status 1 indicates static problems such as invalid command-line options or internal errors which are supposed to never occur. Early errors that occur when starting benchmark such as initial connection failures also exit with status 1. Errors during the run such as database errors or problems in the script will result in exit status 2. In the latter case, pgbench will print partial results if `--exit-on-abort`

## Passage 6
- locator: "passage starting 'Before PostgreSQL 9.6, SQL commands in s' in the stored markdown"

> Before PostgreSQL 9.6, SQL commands in script files were terminated by newlines, and so they could not be continued across lines. Now a semicolon is *required* to separate consecutive SQL commands (though an SQL command does not need one if it is followed by a meta command). If you need to create a script file that works with both old and new versions of pgbench, be sure to write each SQL command on a single line ending with a semicolon.

## Passage 7
- locator: "passage starting 'Remember to take the sampling rate into ' in the stored markdown"

> Remember to take the sampling rate into account when processing the log file. For example, when computing TPS values, you need to multiply the numbers accordingly (e.g., with 0.01 sample rate, you'll only get 1/100 of the actual TPS).

## Passage 8
- locator: "passage starting 'UPDATE pgbench_accounts SET abalance = a' in the stored markdown"

> UPDATE pgbench_accounts SET abalance = abalance + :delta WHERE aid = :aid RETURNING abalance \gset -- compound of two queries SELECT 1 \; SELECT 2 AS two, 3 AS three \gset p_ SELECT 4 AS four \; SELECT 5 AS five \aset

## Passage 9
- locator: "passage starting '#Perform no vacuuming before running the' in the stored markdown"

> #Perform no vacuuming before running the test. This option is *necessary* if you are running a custom test scenario that does not include the standard tables `pgbench_accounts`

## Claim

pgbench runs a scripted workload against PostgreSQL (TPC-B-like built-in) for benchmarking and stress.

## Stop

Nothing about the wrapper.
