---
title: Configure Logging for IndexNow Submissions
description: Learn how to enable Python logging for HTTP requests and endpoint fallback in IndexNow for Python.
tags:
    - Tutorial
    - Error Handling
    - Logging
---

# Logging

In addition to its existing success and failure messages, IndexNow for Python can log HTTP request results and endpoint fallbacks to your application's logging system. Configure Python's standard `logging` module to choose which messages to display and where they go. These logs can help with debugging and monitoring submissions.

To see informational messages and warnings, configure logging in your application before calling a submission method:

```python linenums="1"
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s %(name)s: %(message)s",
)
```

Use `logging.DEBUG` to include details about each request and endpoint attempt:

```python linenums="3" hl_lines="2"
logging.basicConfig(
    level=logging.DEBUG,
    format="%(levelname)s %(name)s: %(message)s",
)
```

!!! info "Logging Suppressed by Default"
    If your application has not configured logging, the package suppresses its log output by default. When you configure a logging handler, package messages propagate to it.

## Example Log Output

For a successful submission to the default endpoint with no retries, the log output at `INFO` level is:

```shell title="Log Output Example"
INFO index_now.submit.fallback: Submission accepted with HTTP status 200 on endpoint https://api.indexnow.org/indexnow
```

At `DEBUG` level, the same submission includes request and endpoint details:

```shell title="Debug Output Example"
DEBUG index_now.submit.fallback: Trying endpoint 1 of 1: https://api.indexnow.org/indexnow
DEBUG index_now.utility.http_client: Sending GET request (configured retries: 0)
DEBUG index_now.utility.http_client: GET request completed with HTTP status 200
INFO index_now.submit.fallback: Submission accepted with HTTP status 200 on endpoint https://api.indexnow.org/indexnow
```

The examples show only log records. Each submission also prints the package's existing terminal messages.

The package logs HTTP methods, response status codes, request exception types, and endpoint fallbacks. It does not log request payloads or the URL submitted for indexing. Fallback messages include the configured endpoint, so avoid putting credentials or other secrets in a custom endpoint URL.

You can configure logging more selectively by setting the `index_now` logger's level or attaching a handler to it:

```python
import logging

logger = logging.getLogger("index_now")
logger.setLevel(logging.INFO)
```

Configure handlers and formatting in your application as needed.
