# src-prometheus-exposition

- title: Prometheus documentation: Exposition formats
- publisher: Prometheus project
- url: https://prometheus.io/docs/instrumenting/exposition_formats/
- fetched: 2026-12-18
- sha256: b03bce87b634df2661b1df5bb19761932914f5f47306df6d7766cecdd8040a97
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'exposition format' selected from the stored markdown (passage 1)"

> However, the targets should expose metrics in the exposition format with the absolute, response content-type (e.g. `application/openmetrics-text;version=1.0.0`

## Passage 2
- locator: "keyword 'exposition format' selected from the stored markdown (passage 2)"

> Utilizing the OpenMetrics format allows for the exposition and querying of Exemplars . Exemplars provide a point in time snapshot related to a metric set for an otherwise summarized MetricFamily. Additionally, they may have a Trace ID attached to them which when used to together with a tracing system can provide more detailed information related to the specific service.

## Claim

Prometheus scrapes targets that expose metrics in a documented exposition format with its content type.

## Stop

Nothing about the embedded Postgres use case.
