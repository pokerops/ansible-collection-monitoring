# Changelog

## Unreleased

- Add the Grafana Alloy host agent, selectable with `monitoring_agent` (`alloy` or `beats`, default `beats`)
- Add Alloy uptime probes (http, tcp and icmp) with the blackbox exporter, configured with `monitoring_alloy_probes`
- Add `monitoring_metrics_endpoint` and `monitoring_logging_endpoint`, the remote destinations required for alloy hosts, and the `monitoring_metrics_buffer_*` and `monitoring_logging_buffer_*` disk buffer settings. Alloy metrics are forwarded through Vector to the metrics endpoint
- Collect logs with Vector on alloy hosts, configured with `monitoring_logging_sources`, with the mongodb and mysqlrouter parsers of the beats pipeline
- Add `--output` (`json` or `prometheus`) to `monitor ntp drift`, and query the requested `--peer` instead of always using time.cloudflare.com
- Add the `node`, `log_format`, `level` and `msg` fields to monitor, RabbitMQ and collected log events
- Route alloy host data by signal, NTP offsets and filesystem file counts to the metrics endpoint and RabbitMQ messages to the logging endpoint, and never render Elasticsearch sinks for alloy hosts
- Rename the `legacy` molecule scenario to `beats` and add `alloy` and `migrate` scenarios, the latter switches agents on the same hosts
- Install the monitoring CLI from a locally built wheel in molecule runs
- Install Vector packages from the GitHub release assets
- Add Vector remap language (VRL) unit tests, run with `just check vector`
- Add renovate configuration and the `just renovate` recipe to update component versions
- Replace the `configure` recipe with release defaults, checked with `just check defaults`
