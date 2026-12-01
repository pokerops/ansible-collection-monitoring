import datetime
import json
import platform
from enum import Enum

import ntplib
import pokerops.monitoring.tools as tools
import typer

app = typer.Typer(help="NTP monitoring commands")


class Output(str, Enum):
    json = "json"
    prometheus = "prometheus"


@app.command("drift")
def ntp_drift_cmd(
    peer: str = typer.Option("time.cloudflare.com", help="NTP peer address"),  # pyright: ignore[reportCallInDefaultInitializer]
    location: str = typer.Option("", help="Location identifier"),  # pyright: ignore[reportCallInDefaultInitializer]
    environment: str = typer.Option("", help="Environment name"),  # pyright: ignore[reportCallInDefaultInitializer]
    function: str = typer.Option("", help="Function identifier"),  # pyright: ignore[reportCallInDefaultInitializer]
    log_id: str = typer.Option("ntp-drift", help="Log identifier"),  # pyright: ignore[reportCallInDefaultInitializer]
    output: Output = typer.Option("json", help="Output format, a json event or prometheus text exposition"),  # noqa: B008  # pyright: ignore[reportCallInDefaultInitializer]
) -> None:
    return ntp_drift(peer, location, environment, function, log_id, output.value)


def prometheus_label(value: str) -> str:
    """Escape a label value as required by the prometheus text exposition format"""
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def prometheus_metric(offset: float, peer: str, location: str, environment: str, function: str) -> str:
    """Render the offset as a prometheus gauge, labelled like the alloy host metrics"""
    labels = {
        "instance": platform.node(),
        "peer": peer,
        "location": location,
        "environment": environment,
        "function": function,
    }
    rendered = ",".join(f'{key}="{prometheus_label(value)}"' for key, value in labels.items() if value != "")
    name = "ntp_peer_offset_seconds"
    return "\n".join(
        [
            f"# HELP {name} Absolute offset between the host clock and the NTP peer",
            f"# TYPE {name} gauge",
            f"{name}{{{rendered}}} {offset}",
        ]
    )


def ntp_drift(
    peer: str,
    location: str,
    environment: str,
    function: str,
    log_id: str = "ntp-drift",
    output: str = "json",
) -> None:
    client = ntplib.NTPClient()
    reply = client.request(peer)  # pyright: ignore[reportUnknownMemberType]
    offset = abs(reply.offset)
    if output == Output.prometheus.value:
        print(prometheus_metric(offset, peer, location, environment, function))
        return
    drift = {
        "ntp_peer_address": peer,
        "ntp_peer_offset": offset,
    }
    data = {
        **drift,
        **tools.metadata(
            timestamp=datetime.datetime.fromtimestamp(reply.tx_time, datetime.timezone.utc),
            location=location,
            environment=environment,
            function=function,
            log_id=log_id,
            msg=f"ntp offset {offset}s from {peer}",
        ),
    }
    print(json.dumps(data))
