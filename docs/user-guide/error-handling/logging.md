---
title: Configure Logging for IndexNow Submissions
description: Learn how to enable Python logging for HTTP requests and endpoint fallback in IndexNow for Python.
tags:
    - Tutorial
    - Error Handling
    - Logging
---

# Logging
In addition to existing success and failure messages in the terminal, IndexNow for Python can log HTTP request results and endpoint fallbacks to your application's logging system. Configure Python's standard `logging` module to choose which messages to display and where they go. These logs can help with debugging and monitoring submissions.

## Configuration
To see informational messages and warnings from this package only, attach a handler to the `index_now` logger before calling a submission method:

```python linenums="1"
import logging

logger = logging.getLogger("index_now")
logger.setLevel(logging.INFO)

handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
logger.addHandler(handler)
logger.propagate = False
```

How it works:

* The `setLevel` controls which messages pass through.
* The `handler` controls where they go and how they are formatted.
* The `propagate` setting prevents these messages from also reaching handlers on the root logger.

These examples configure only the `index_now` logger. Logs from other libraries, for example `urllib3` or other packages, follow your application's logging configuration.

!!! info "Logging Suppressed by Default"
    If your application has not configured logging, the package suppresses its log output by default. The handler above receives only `index_now` records.

### Controling Log Level
Set the logger to `logging.DEBUG` to include details about each request and endpoint attempt:

```python linenums="4"
logger.setLevel(logging.DEBUG)
```

### Sending Logs to a File
To send package logs to a file instead, replace the `StreamHandler` with a `FileHandler` instead:

```python linenums="6"
handler = logging.FileHandler("index-now.log")
```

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

## What Is Logged?

| Type | Details |
| --- | --- |
| **Logged** | HTTP methods, retry counts, and response status codes<br>Exception types<br>Fallback activity and endpoint locations<br>Sitemap locations, nested sitemap URLs for failed HTTP requests, filter settings, and URL counts when relevant |
| **Not logged** | By this package: request payloads, API keys sent with requests, submitted URLs, and sitemap contents<br>Exception messages or response bodies |

!!! warning "Avoid Sensitive Information in Input Values"
    Some log messages include sitemap locations, filter settings, and fallback endpoints as supplied. When a nested sitemap request from a sitemap index returns an HTTP error, the log includes that nested sitemap URL. The package logs only the exception type for connection errors and timeouts. Do not include credentials or other sensitive information in these values or in URLs referenced by sitemap indexes. For example, avoid passing URLs like these:

    ```text title=""
    https://example.com/sitemap.xml?api_key=SECRET_KEY
    https://example.com/login?username=USER&password=PASSWORD
    ```
