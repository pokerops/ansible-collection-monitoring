# Changelog

## Unreleased

- Install the monitoring CLI from a locally built wheel in molecule runs
- Install Vector packages from the GitHub release assets
- Add Vector remap language (VRL) unit tests, run with `just check vector`
- Update component, role and collection versions with the scheduled renovate workflow
- Replace the `configure` recipe with release defaults, checked with `just check defaults`
- Install collection dependencies from pinned git tags and GitHub release artifacts, without resolving them through Ansible Galaxy
