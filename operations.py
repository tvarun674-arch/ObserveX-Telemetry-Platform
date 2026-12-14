"""Service health|Record samples|Enter latencies in milliseconds. A trailing ! marks a failed request. Reports cover the last 60 seconds for this service."""
from math import isfinite
from telemetry import Monitor

DEFAULTS = dict(service="checkout", samples="85, 122, 97, 320!", target_ms="250")
monitor = Monitor()


def execute(service, samples, target_ms):
    target = float(target_ms)
    rows = [(float(s.strip().removesuffix("!")), s.strip().endswith("!"))
            for s in samples.split(",")]
    if not all(isfinite(n) and n >= 0 for n in [target] + [n for n, _ in rows]):
        raise ValueError("Use finite nonnegative durations")
    for latency, failed in rows:
        monitor.record(service, latency, failed)
    return monitor.report(service, target)
