# src-paper-crashconsistency

- title: All File Systems Are Not Created Equal: On the Complexity of Crafting Crash-Consistent Applications (OSDI'14)
- publisher: the authors
- url: https://www.usenix.org/system/files/conference/osdi14/osdi14-paper-pillai.pdf
- fetched: 2026-12-18
- sha256: 44dd92938871b09d3233a09ca1234313e920c451863eb85e5cc719b61ccfc18b
- conversion: pdftotext

## Passage 1
- locator: "passage starting 'these applications is highly sensitive t' in the stored markdown"

> these applications is highly sensitive to the specific persistence properties of the underlying file system. In general, if application correctness depends on a specific filesystem persistence property, we say the application contains a crash vulnerability; running the application on a

## Passage 2
- locator: "passage starting 'system, appending to a file can result i' in the stored markdown"

> system, appending to a file can result in the file containing either a prefix of the data persisted, with random data intermixed with file data, or various combinations thereof. A LICE uses file-system Abstract Persistence Models (APMs) to define the exact crash states

## Claim

Applications make assumptions about file-system crash behaviour that are often wrong, so crash consistency must be tested empirically.

## Stop

A long systems paper: only the opening pages were sampled.
