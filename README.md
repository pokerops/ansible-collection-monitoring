# Ansible Collection - pokerops.monitoring

[![Build Status](https://github.com/pokerops/ansible-collection-monitoring/actions/workflows/build.yml/badge.svg)](https://github.com/pokerops/ansible-collection-monitoring/actions/workflows/build.yml)
[![Ansible Galaxy](http://img.shields.io/badge/ansible--galaxy-pokerops.monitoring-blue.svg)](https://galaxy.ansible.com/ui/repo/published/pokerops/monitoring/)

An Ansible collection to deploy and manage monitoring infrastructure using Elastic Beats (Filebeat, Metricbeat, Heartbeat, Packetbeat) or Grafana Alloy as host agents, and Vector for log/metric collection and forwarding.

## Description

This collection provides roles and playbooks for setting up comprehensive monitoring and observability infrastructure. It includes support for:

- [**Filebeat**](https://www.elastic.co/beats/filebeat): Lightweight shipper for forwarding and centralizing log data
- [**Metricbeat**](https://www.elastic.co/beats/metricbeat): Lightweight shipper for metrics collection
- [**Heartbeat**](https://www.elastic.co/beats/heartbeat): Uptime monitoring for services
- [**Alloy**](https://grafana.com/docs/alloy/latest/): Grafana's OpenTelemetry-compatible collector, used as the host metrics agent
- [**Vector**](https://vector.dev/): High-performance observability data pipeline

## ToDo

- Move Vector tasks to standalone role
- Add playbook for server side deployment
- (Optional) Add Helm chart for deployment of server side components

## Installation

### From Ansible Galaxy

```bash
ansible-galaxy collection install pokerops.monitoring
```

### From Source

```bash
git clone https://github.com/pokerops/ansible-collection-monitoring.git
cd ansible-collection-monitoring
devbox run make install
```

## Playbooks

The collection provides the following playbooks for common operations:

- `playbooks/install.yml`: Agent install playbook
- `playbooks/uninstall.yml`: Agent uninstallation playbook
- `playbooks/alloy/install.yml`, `playbooks/alloy/uninstall.yml`: Alloy agent playbooks
- `playbooks/beats/install.yml`, `playbooks/beats/uninstall.yml`: Beats agent playbooks
- `playbooks/vector/install.yml`, `playbooks/vector/uninstall.yml`: Vector playbooks

## Usage Examples

### Basic Filebeat Installation

```yaml
---
- name: Deploy Filebeat
  hosts: servers
  become: true
  vars:
    filebeat_package_state: latest
    filebeat_conf_manage: true
    filebeat_conf:
      fields:
        environment: production
      filebeat.inputs:
        - type: log
          enabled: true
          paths:
            - /var/log/syslog
            - /var/log/auth.log
      output.elasticsearch:
        hosts: ["https://elasticsearch.example.com:9200"]
        username: "elastic"
        password: "changeme"
      setup.kibana:
        host: "https://kibana.example.com:5601"
  roles:
    - pokerops.monitoring.filebeat
```

### Metricbeat with Auto-detection

```yaml
---
- name: Deploy Metricbeat
  hosts: servers
  become: true
  vars:
    metricbeat_package_state: present
    metricbeat_conf_manage: true
    metricbeat_conf_docker_hosts:
      - unix:///var/run/docker.sock
    metricbeat_conf_postgresql_hosts:
      - postgres://localhost:5432
    metricbeat_conf_postgresql_user: monitoring
    metricbeat_conf_postgresql_pass: "{{ vault_postgres_password }}"
  roles:
    - pokerops.monitoring.metricbeat
```

### Heartbeat for Service Monitoring

```yaml
---
- name: Deploy Heartbeat
  hosts: monitoring_servers
  become: true
  vars:
    heartbeat_conf:
      heartbeat.monitors:
        - type: http
          schedule: "@every 60s"
          urls: ["https://example.com"]
          check.response.status: 200
        - type: icmp
          schedule: "@every 5s"
          hosts: ["192.168.1.1"]
      output.elasticsearch:
        hosts: ["https://elasticsearch.example.com:9200"]
  roles:
    - pokerops.monitoring.heartbeat
```

## Monitoring Agents

The host monitoring agent is selected per host or group with `monitoring_agent`, so an environment can migrate one host at a time:

| Value   | Agent                                              |
| ------- | -------------------------------------------------- |
| `beats` | Filebeat, Metricbeat and Heartbeat (default)       |
| `alloy` | Grafana Alloy, collecting host and process metrics |

The install playbooks uninstall the other agent from hosts that switch, so running `playbooks/install.yml` after changing `monitoring_agent` migrates the host. Both agents ship through the local Vector instance. Alloy remote-writes to Vector on `127.0.0.1:9205` (`monitoring_vector_alloy_port`); the only Vector output for Alloy metrics at present is the local file sink enabled with `monitoring_vector_output_file_enable`.

### Common variables

| Variable                       | Default | Description                                               |
| ------------------------------ | ------- | --------------------------------------------------------- |
| `monitoring_agent`             | `beats` | Host monitoring agent, `alloy` or `beats`                 |
| `monitoring_agent_location`    | `""`    | Location label attached to agent data, required           |
| `monitoring_agent_environment` | `""`    | Environment label attached to agent data, required        |
| `monitoring_agent_function`    | `""`    | Function label attached to agent data, required           |

### Alloy variables

| Variable                          | Default                  | Description                                                    |
| --------------------------------- | ------------------------ | -------------------------------------------------------------- |
| `monitoring_alloy_version`        | see `defaults/main.yml`  | Alloy release installed from the GitHub release package        |
| `monitoring_alloy_scrape_interval`| `15s`                    | Host metrics scrape interval                                   |
| `monitoring_alloy_process_enable` | `true`                   | Collect per-process metrics in addition to host metrics        |
| `monitoring_vector_alloy_port`    | `9205`                   | Local Vector port that receives Alloy remote write requests    |

## Role Variables

Each role has extensive configuration options. Please refer to the `defaults/main.yml` file in each role directory for detailed variable documentation:

- [filebeat defaults](roles/filebeat/defaults/main.yml)
- [metricbeat defaults](roles/metricbeat/defaults/main.yml)
- [heartbeat defaults](roles/heartbeat/defaults/main.yml)
- [packetbeat defaults](roles/packetbeat/defaults/main.yml)

## Python CLI Tool

This collection includes a Python CLI tool for monitoring operations. See the [Python module README](python/README.md) for details on:

- Installation and usage
- Development and testing
- Adding new commands

## Testing

This collection uses Molecule for testing. To run tests:

```bash
devbox shell
make install
make test
```

### Tested Distributions

Roles are tested against:

- Ubuntu Noble (24.04)
- Ubuntu Jammy (22.04)
- Ubuntu Bionic (20.04)

## Development

This collection is developed using [Devbox](https://devbox.sh) for a consistent development environment.
Default build and test dependencies and tasks are managed with [ansible-utils plugin ](https://github.com/pokerops/ansible-utilspokerops/ansible-utils.git)

To set up a local development environment:

```bash
devbox shell
devbox make install
devbox make create prepare converge verify
```

The collection structure is as follows after import of external roles:

```
pokerops.monitoring/
├── galaxy.yml              # Collection metadata
├── requirements.yml        # Collection dependencies
├── roles/                  # Ansible roles
│   ├── defaults/          # Shared defaults
│   ├── elastic_repo/      # Elastic repository setup
│   ├── filebeat/          # Filebeat role
│   ├── heartbeat/         # Heartbeat role
│   ├── metricbeat/        # Metricbeat role
│   └── packetbeat/        # Packetbeat role
├── playbooks/             # Ready-to-use playbooks
│   ├── alloy/            # Alloy playbooks
│   ├── beats/            # Beat-specific playbooks
│   ├── vector/           # Vector playbooks
│   ├── check.yml         # Status checks
│   ├── install.yml       # Main installation
│   └── uninstall.yml     # Main removal
└── extensions/           # Molecule scenarios
    └── molecule/
        ├── common/       # Shared test files
        ├── beats/        # Beats agent test scenario
        └── alloy/        # Alloy agent test scenario
```

## License

This project is licensed under the terms of the [MIT License](https://opensource.org/license/mit).

## Author

Ted Cook <358176+teddyphreak@users.noreply.github.com>

## Support

- **Issues**: [GitHub Issues](https://github.com/pokerops/ansible-collection-monitoring/issues)
- **Repository**: [GitHub](https://github.com/pokerops/ansible-collection-monitoring)
- **Documentation**: [GitHub Docs](https://github.com/pokerops/ansible-collection-monitoring)

## Acknowledgments

This collection builds upon and includes modified versions of roles from the nephelaiio namespace, adapted for the pokerops infrastructure requirements.
