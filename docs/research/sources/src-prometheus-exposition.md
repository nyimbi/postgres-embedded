# src-prometheus-exposition
- title: Prometheus documentation: Exposition formats
- publisher: Prometheus project
- url: https://prometheus.io/docs/instrumenting/exposition_formats/
- fetched: 2026-12-18
- sha256: b03bce87b634df2661b1df5bb19761932914f5f47306df6d7766cecdd8040a97
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'However, the targets should expose metri' in the stored markdown"
- locator: "passage starting 'However, the targets should expose metri' in the stored markdown"

## Passage 1
- locator: "passage starting 'However, the targets should expose metri' in the stored markdown"

> However, the targets should expose metrics in the exposition format with the absolute, response content-type (e.g. `application/openmetrics-text;version=1.0.0`

## Passage 2
- locator: "passage starting 'Utilizing the OpenMetrics format allows ' in the stored markdown"

> Utilizing the OpenMetrics format allows for the exposition and querying of Exemplars . Exemplars provide a point in time snapshot related to a metric set for an otherwise summarized MetricFamily. Additionally, they may have a Trace ID attached to them which when used to together with a tracing system can provide more detailed information related to the specific service.

## Passage 3
- locator: "passage starting 'OpenMetrics is an effort to standardize ' in the stored markdown"

> OpenMetrics is an effort to standardize metric wire formatting built off of Prometheus text format. It is possible to scrape targets, and it is also available to use for federating metrics since Prometheus v2.23.0.

## Claim

Prometheus scrapes targets that expose metrics in a documented exposition format with its content type.

## Stop

Nothing about the embedded Postgres use case.
