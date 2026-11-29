# Changelog

## Unreleased

- Add the Grafana Alloy host agent, selectable with `monitoring_agent` (`alloy` or `beats`, default `beats`)
- Rename the `legacy` molecule scenario to `beats` and add an `alloy` scenario
- Install the monitoring CLI from a locally built wheel in molecule runs
- Install Vector packages from the GitHub release assets
- Add Vector remap language (VRL) unit tests, run with `just check vector`
- Add renovate configuration and the `just renovate` recipe to update component versions
- Replace the `configure` recipe with release defaults, checked with `just check defaults`
