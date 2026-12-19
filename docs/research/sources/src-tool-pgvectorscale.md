# src-tool-pgvectorscale

- title: pgvectorscale README
- publisher: the project's maintainers
- url: https://github.com/timescale/pgvectorscale
- fetched: 2026-12-18
- sha256: b0c32fbb1afe5f0deb7a875f9aa6f37a31ac6d5556fe145494db4324928bd8df
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'The StreamingDiskANN index comes with **' in the stored markdown"

> The StreamingDiskANN index comes with **smart defaults** but also the ability to customize its behavior. There are two types of parameters: index build-time parameters that are specified when an index is created and query-time parameters that can be tuned when querying an index.

## Passage 2
- locator: "passage starting 'This parameter controls the maximum amou' in the stored markdown"

> This parameter controls the maximum amount of memory to be used by maintenance operations, including index builds. The default value is typically 64MB, which may be too low for building StreamingDiskANN indexes on large datasets.

## Claim

pgvectorscale adds StreamingDiskANN and statistical binary quantization to pgvector for larger vector workloads.

## Stop

Nothing about embedding lifecycle.
