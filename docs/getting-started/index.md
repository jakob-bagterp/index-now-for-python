---
title: Get Started with IndexNow in 3 Easy Steps
description: Quick guide to installing and using IndexNow for Python, so you can submit your first URLs within minutes. Includes code examples for beginners and advanced users.
tags:
    - Tutorial
    - Installation
    - Authentication
    - API Key
    - PyPI
    - uv
---

# Get Started in 3 Easy Steps 🚀
Ready to try the easy way to submit URLs to the IndexNow API of various search engines? Let's get started:

## 1. Install IndexNow for Python Package
Assuming that [Python](https://www.python.org/) is already installed, execute this command in the terminal to install the IndexNow for Python package:

=== "pip"

    ```shell title=""
    pip install index-now-for-python
    ```

=== "uv"

    Requires a uv project. If you don't have one yet, create it with `uv init` first. Then run your scripts in the project environment with `uv run python script.py`.

    ```shell title=""
    uv add index-now-for-python
    ```

=== "brew"

    Homebrew is available for macOS and Linux. It installs the package for its own Python 3.11, so run your scripts with `"$(brew --prefix python@3.11)/bin/python3.11" script.py`.

    ```shell title=""
    brew tap jakob-bagterp/index-now-for-python
    brew install index-now-for-python
    ```

Find more details in the [installation guide](installation.md).

## 2. Set Up an API Key
To verify ownership of your domain, you need to create an API key. This key is hosted on your website so that the IndexNow API service can authenticate your requests. The API key is required each time you submit a URL to the IndexNow API.

For more information about the API key, see the [official IndexNow documentation](https://www.indexnow.org/api-key) or the [getting started guide from Microsoft Bing](https://www.bing.com/indexnow/getstarted#implementation). Or learn [how to generate your own API key](../user-guide/tips-and-tricks/generate-api-keys.md).

## 3. First Script
You're now ready to submit your first URL to the IndexNow API. Simply adjust the code below to match your website's domain and API key, then run it:

```python linenums="1"
from index_now import submit_url_to_index_now, IndexNowAuthentication

authentication = IndexNowAuthentication(
    host="example.com",
    api_key="a1b2c3d4",
    api_key_location="https://example.com/a1b2c3d4.txt",
)

submit_url_to_index_now(authentication, "https://example.com/page1")
```

## Next Steps
Find more usage examples and tutorials in the [user guide](../user-guide/index.md) section.

## Support the Project
If you have already downloaded and tried the package – maybe even used it in a production environment – perhaps you would like to support its development?

!!! tip "Become a Sponsor"
    If you find this project helpful, please consider supporting its development. Your donations will help keep it alive and growing. Every contribution makes a difference, whether you buy a coffee or support with a monthly donation. Find your tier here:

    [Donate on GitHub Sponsors](https://github.com/sponsors/jakob-bagterp){ .md-button .md-button--primary }

    Thank you for your support! 🙌
