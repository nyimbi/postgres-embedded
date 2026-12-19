# src-chaos-principles
- title: Principles of Chaos Engineering
- publisher: Principles of Chaos Engineering
- url: https://principlesofchaos.org/
- fetched: 2026-12-18
- sha256: 06bb2df5d5da7442473850d74d911458dba77e0a289b4ebac73c55c4ded1229b
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'Focus on the measurable output of a syst' in the stored markdown"
- locator: "passage starting 'Focus on the measurable output of a syst' in the stored markdown"

## Passage 1
- locator: "passage starting 'Focus on the measurable output of a syst' in the stored markdown"

> Focus on the measurable output of a system, rather than internal attributes of the system. Measurements of that output over a short period of time constitute a proxy for the system’s steady state. The overall system’s throughput, error rates, latency percentiles, etc. could all be metrics of interest representing steady state behavior. By focusing on systemic behavior patterns during experiments, Chaos verifies that the system does work, rather than trying to validate how it works.

## Passage 2
- locator: "passage starting 'Chaos variables reflect real-world event' in the stored markdown"

> Chaos variables reflect real-world events. Prioritize events either by potential impact or estimated frequency. Consider events that correspond to hardware failures like servers dying, software failures like malformed responses, and non-failure events like a spike in traffic or a scaling event. Any event capable of disrupting steady state is a potential variable in a Chaos experiment.

## Passage 3
- locator: "passage starting 'Experimenting in production has the pote' in the stored markdown"

> Experimenting in production has the potential to cause unnecessary customer pain. While there must be an allowance for some short-term negative impact, it is the responsibility and obligation of the Chaos Engineer to ensure the fallout from experiments are minimized and contained.

## Claim

Chaos engineering focuses on measurable steady-state output, with variables reflecting real-world events.

## Stop

Principles only: no tooling or Postgres specifics.
