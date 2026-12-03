---
title: Configure Logging for IndexNow Submissions
description: Learn how to enable Python logging for HTTP requests and endpoint fallback in IndexNow for Python.
tags:
    - Tutorial
    - Error Handling
    - Logging
---

# Logging

IndexNow for Python uses Python's standard `logging` module to report HTTP request results and endpoint fallback decisions. The package does not configure logging for your application, so you choose the log level and output format.

To see informational messages and warnings, configure logging in your application before calling a submission method:

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s %(name)s: %(message)s",
)
```

Use `logging.DEBUG` to include details about each request and endpoint attempt:

```python
logging.basicConfig(level=logging.DEBUG)
```

The package logs HTTP methods, response status codes, request exception types, and fallback decisions. It does not log request payloads or the URL submitted for indexing. Fallback messages include the configured endpoint, so avoid putting credentials or other secrets in a custom endpoint URL.

You can configure logging more selectively by setting the `index_now` logger's level or attaching a handler to it:

```python
import logging

logger = logging.getLogger("index_now")
logger.setLevel(logging.INFO)
```

Configure handlers and formatting in your application as needed. The package leaves existing terminal progress and result messages unchanged.
