# ObserveX-Telemetry-Platform


Track per-service rolling latency, error rates and service-level alerts using a thread-safe event window.

## Service health

Enter latencies in milliseconds. A trailing ! marks a failed request. Reports cover the last 60 seconds for this service.

Start with Python 3.11 or later. No third-party packages are required.

```sh
python server.py
```

Open [the dashboard](http://127.0.0.1:8080) and select **Record samples**. Set PORT to run multiple projects on separate ports. Each submission calls the same API as this example.

```sh
curl -X POST http://127.0.0.1:8080/api/run -H 'Content-Type: application/json' -d '{"service": "checkout", "samples": "85, 122, 97, 320!", "target_ms": "250"}'
```

All fields are required strings. Invalid bodies return 400, oversized requests 413, unsupported media types 415 and operation validation errors 422. GET /health checks liveness. GET /metrics reports process-local operation counts and last latency, including queue time. Rejected counts cover operation failures after parsing.

## Container and verification

```sh
docker build -t observex .
docker run --rm -p 127.0.0.1:8080:8080 -v observex-data:/data observex
python -m unittest -v
python -m doctest -v examples.txt
```

The container runs as UID 10001. CI runs both suites, builds the image and checks its HTTP endpoint. Integration tests use a temporary working directory.

## Operating limits

This single-process console serializes operations. Keep the unauthenticated interface on localhost and use synthetic data. Add identity, access controls and a production HTTP server before exposing it to other users. Runtime changes reset on restart.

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
