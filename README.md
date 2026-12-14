# ObserveX-Telemetry-Platform


Track per-service rolling latency, error rates and service-level alerts using a thread-safe event window.

## Run the examples and tests

Python 3.11+ with the standard library. From the repository root run

```sh
python -m doctest -v examples.txt
```

## Example session

```pycon
>>> from telemetry import *
>>> now = 0
>>> m = Monitor(clock=lambda: now)
>>> m.record("api", 100)
>>> now = 10
>>> m.record("api", 300, True)
>>> m.report("api")
{'count': 2, 'p95_ms': 300, 'error_rate': 0.5, 'state': 'alert'}
>>> m.report("db")
{'count': 0, 'state': 'no data'}
>>> now = 60
>>> m.report("api")["count"]
1
>>> m.record("api", -1)
Traceback (most recent call last):
...
ValueError: Invalid latency
```

## Design and limits

Exact nearest-rank percentiles sort the live samples on demand. Memory grows with events in the window. Use one monotonic clock for all calls.

This standalone engineering demo runs without a Salesforce org.
