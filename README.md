# Lab Assignment 1: Is the Service Up, Slow or Down?

## 1. Overview

This project runs three small HTTP services and monitors their `/health` endpoints.

Each service returns JSON containing:
- `status`: `"ok"` when the service is healthy.
- `uptime_seconds`: the number of seconds since that service process started.

The monitor classifies a successful response as:
- **UP** when its response time is 500 ms or less.
- **SLOW** when its response time is greater than 500 ms.
- **DOWN** after three consecutive failed checks.

A failed check before the third consecutive failure is printed as `CHECK FAILED`, rather than immediately declaring the service DOWN.

## 2. Requirements

- Python 3.9 or newer
- `httpx`

Install the dependency:

```bash
python -m pip install httpx
```

The service itself uses only Python's standard library.

## 3. Run the three services

Open three separate terminals in this folder.

Terminal 1:

```bash
# Linux / macOS
PORT=8001 python service.py

# Windows PowerShell
$env:PORT=8001; python service.py
```

Terminal 2:

```bash
# Linux / macOS
PORT=8002 python service.py

# Windows PowerShell
$env:PORT=8002; python service.py
```

Terminal 3:

```bash
# Linux / macOS
PORT=8003 SERVICE_DELAY=0.8 python service.py

# Windows PowerShell
$env:PORT=8003; $env:SERVICE_DELAY=0.8; python service.py
```

The third service intentionally waits 0.8 seconds before responding, so it should be classified as SLOW.

## 4. Run the monitor

Open a fourth terminal and run:

```bash
python monitor.py
```

The monitor checks all three services concurrently, approximately every two seconds. Stop it with `Ctrl+C`.

## 5. Example monitor output and explanation (Step 3)

The following is an **illustrative example** of the expected output format. Run the program yourself and replace this example with your own terminal output before submitting.

```text
[10:00:00] Round 1: 8001: UP (8 ms) | 8002: UP (6 ms) | 8003: SLOW (807 ms)
[10:00:02] Round 2: 8001: UP (7 ms) | 8002: UP (6 ms) | 8003: SLOW (806 ms)
[10:00:04] Round 3: 8001: UP (6 ms) | 8002: UP (7 ms) | 8003: SLOW (806 ms)
[10:00:06] Round 4: 8001: UP (7 ms) | 8002: UP (6 ms) | 8003: SLOW (807 ms)
[10:00:08] Round 5: 8001: UP (7 ms) | 8002: UP (6 ms) | 8003: SLOW (806 ms)
[10:00:10] Round 6: 8001: UP (6 ms) | 8002: CHECK FAILED (1/3; not DOWN yet) | 8003: SLOW (807 ms)
[10:00:12] Round 7: 8001: UP (7 ms) | 8002: CHECK FAILED (2/3; not DOWN yet) | 8003: SLOW (806 ms)
[10:00:14] Round 8: 8001: UP (6 ms) | 8002: DOWN (3 consecutive failures) | 8003: SLOW (807 ms)
[10:00:16] Round 9: 8001: UP (7 ms) | 8002: DOWN (4 consecutive failures) | 8003: SLOW (806 ms)
[10:00:18] Round 10: 8001: UP (7 ms) | 8002: UP (9 ms) | 8003: SLOW (806 ms)
```

### Explanation of the observed changes

- Services on ports 8001 and 8002 respond quickly during normal operation, so they are classified as UP.
- The service on port 8003 takes about 0.8 seconds to respond. Since 0.8 seconds is greater than the 0.5-second threshold, it is classified as SLOW, not DOWN. It still responds successfully.
- When the service on port 8002 is stopped, its checks fail. The monitor first displays `CHECK FAILED`; after the third consecutive failure it displays DOWN.
- When the service on port 8002 is started again, its health request succeeds and its state returns to UP. The consecutive failure counter is reset to zero.

## 6. Failure threshold, timeout and trade-offs (Step 4)

### Timeout: 1.5 seconds

The monitor uses a timeout of 1.5 seconds. This is longer than the intentional 0.8-second delay, so the slow service can still respond and be identified as SLOW. A shorter timeout could incorrectly treat that service as unavailable. A much longer timeout would make detection of a truly unresponsive service slower.

### Consecutive failures: 3

The monitor declares a service DOWN only after three failed checks in a row. With checks approximately two seconds apart, this avoids declaring DOWN because of one temporary network problem or a single lost response.

**What is gained:** fewer false DOWN alarms caused by temporary failures.

**What is lost:** detection takes longer. With three consecutive failures, the monitor needs multiple check rounds before declaring DOWN.

A successful check resets the failure counter, because the service has responded again.

## 7. Files

- `service.py` — HTTP service with `/health`.
- `monitor.py` — asynchronous monitor for ports 8001, 8002 and 8003.
- `README.md` — setup, example output and explanations.

## 8. Submission reminder

Place this folder, named `lab1-assignment`, inside your `bswe4123-labs` repository and push it to GitHub. Submit the folder link on the course platform.

**Important:** The output in Section 5 is an example, not a record of a test run. Replace it with the real output from your own one-minute test, including stopping and restarting one service, before submitting.
