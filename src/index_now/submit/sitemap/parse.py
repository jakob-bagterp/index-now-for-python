import logging
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from enum import StrEnum, auto, unique
from itertools import repeat
from typing import Any, cast

import lxml.etree
from colorist import Color

from ...utility.cpu import get_number_of_cpu_cores
from .get import get_sitemap_xml

logger = logging.getLogger(__name__)


@dataclass(slots=True, frozen=True)
class SitemapUrl:
    """Reprensents an `<url>...</url>` element in an XML sitemap file so it can be parsed in a data structure.

    Attributes:
        loc (str): The location of the URL.
        lastmod (str | None): The last modification date of the URL. Optional.
        changefreq (str | None): The change frequency of the URL. Optional.
        priority (float | None): The priority of the URL. Optional.
    """

    loc: str
    lastmod: str | None = None
    changefreq: str | None = None
    priority: float | None = None


@unique
class SitemapEntryType(StrEnum):
    SITEMAP = auto()
    URL = auto()


SITEMAP_SCHEMA_NAMESPACE = {"ns": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def parse_sitemap_xml_and_get_xpath_objects(
    sitemap_content: str | bytes | Any, type: SitemapEntryType, loc_only: bool
) -> Any:
    """Parse the contents of an XML sitemap file and get the URLs or nested XML sitemaps from it.

    Args:
        content (str | bytes | Any): The content of the XML sitemap file.
        type (SitemapEntryType): Type of sitemap element to parse, e.g. URL or a nested XML sitemap.
        loc_only (bool): Return only the location/URL of the sitemap element or all the sitemap element attributes for further processing.

    Returns:
        _XPathObject: The XPath object containing the URLs or nested XML sitemap. If no elements are found, the XPath object will be empty.
    """

    def define_xpath(type: SitemapEntryType, loc_only: bool) -> str:
        base_xpath = f"//ns:{type}"
        return f"{base_xpath}/ns:loc/text()" if loc_only else base_xpath

    xpath = define_xpath(type, loc_only)
    sitemap_tree = lxml.etree.fromstring(sitemap_content)
    return sitemap_tree.xpath(xpath, namespaces=SITEMAP_SCHEMA_NAMESPACE)


def parse_sitemap_xml_and_get_urls_as_elements(sitemap_content: str | bytes | Any) -> list[SitemapUrl]:
    """Parse the contents of an XML sitemap file, e.g. from a response, and retrieve all the URLs from it as `SitemapUrl` elements.

    Args:
        content (str | bytes | Any): The content of the XML sitemap file.

    Returns:
        list[SitemapUrl]: List of SitemapUrl objects found in the XML sitemap file, or empty list if no URLs are found.
    """

    try:
        urls: list[SitemapUrl] = []
        sitemap_elements = parse_sitemap_xml_and_get_xpath_objects(
            sitemap_content, SitemapEntryType.URL, loc_only=False
        )
        for sitemap_element in sitemap_elements:
            loc = sitemap_element.xpath("ns:loc/text()", namespaces=SITEMAP_SCHEMA_NAMESPACE)[0].strip()
            lastmod = next(iter(sitemap_element.xpath("ns:lastmod/text()", namespaces=SITEMAP_SCHEMA_NAMESPACE)), None)
            changefreq = next(
                iter(sitemap_element.xpath("ns:changefreq/text()", namespaces=SITEMAP_SCHEMA_NAMESPACE)), None
            )
            priority = next(
                iter(sitemap_element.xpath("ns:priority/text()", namespaces=SITEMAP_SCHEMA_NAMESPACE)), None
            )
            url = SitemapUrl(
                loc=str(loc),
                lastmod=str(lastmod) if lastmod else None,
                changefreq=str(changefreq) if changefreq else None,
                priority=float(priority) if priority is not None else None,
            )
            urls.append(url)
        return urls
    except Exception as error:
        logger.warning("Invalid sitemap XML (%s)", type(error).__name__)
        print(
            f"{Color.YELLOW}Invalid sitemap format. The XML could not be parsed. Please check the location of the sitemap.{Color.OFF}"
        )
        return []


def parse_sitemap_xml_and_get_urls(sitemap_content: str | bytes | Any) -> list[str]:
    """Fastest method to parse the contents of an XML sitemap file, e.g. from a response, and retrieve all the URLs from it.

    Args:
        content (str | bytes | Any): The content of the XML sitemap file.

    Returns:
        list[str]: List of the URLs found in the XML sitemap file. If no URLs are found, the list will be empty.
    """

    try:
        sitemap_urls = parse_sitemap_xml_and_get_xpath_objects(sitemap_content, SitemapEntryType.URL, loc_only=True)
        if not isinstance(sitemap_urls, list):
            return []
        return [url.strip() for url in cast(list[object], sitemap_urls) if isinstance(url, str)]
    except Exception as error:
        logger.warning("Invalid sitemap XML (%s)", type(error).__name__)
        print(
            f"{Color.YELLOW}Invalid sitemap format. The XML could not be parsed. Please check the location of the sitemap.{Color.OFF}"
        )
        return []


def parse_sitemap_xml_and_get_nested_sitemap_links(sitemap_content: str | bytes | Any) -> list[str]:
    """Parse the contents of an XML sitemap file, e.g. from a response, and retrieve all the nested sitemap links from it.

    Args:
        content (str | bytes | Any): The content of the XML sitemap file.

    Returns:
        list[str]: List of the nested sitemap links found in the XML sitemap file. If no links are found, the list will be empty.
    """

    try:
        sitemap_links = parse_sitemap_xml_and_get_xpath_objects(
            sitemap_content, SitemapEntryType.SITEMAP, loc_only=True
        )
        if not isinstance(sitemap_links, list):
            return []
        return [link.strip() for link in cast(list[object], sitemap_links) if isinstance(link, str)]
    except Exception as error:
        logger.warning("Invalid sitemap XML (%s)", type(error).__name__)
        print(
            f"{Color.YELLOW}Invalid sitemap format. The XML could not be parsed. Please check the location of the sitemap.{Color.OFF}"
        )
        return []


def worker_get_urls_from_sitemap_xml(sitemap_location: str, as_elements: bool, retries: int = 0) -> list[Any]:
    sitemap_content = get_sitemap_xml(sitemap_location, retries=retries)
    if as_elements:
        return parse_sitemap_xml_and_get_urls_as_elements(sitemap_content)
    return parse_sitemap_xml_and_get_urls(sitemap_content)


def controller_parse_sitemap_xml_and_get_urls(
    sitemap_content: str | bytes | Any, as_elements: bool, retries: int = 0
) -> list[Any]:
    """Parse the contents of an XML sitemap file and get the URLs from it, including any nested XML sitemaps.

    Args:
        content (str | bytes | Any): The content of the XML sitemap file.
        as_elements (bool): If `True`, return the URLs as `SitemapUrl` elements instead of strings. If `False`, return the URLs as strings.
        retries (int): Number of retries to use when requesting nested sitemaps.

    Returns:
        list[str] | list[SitemapUrl]: List of the URLs or URL elements found in the XML sitemap file. If no URLs are found, the list will be empty.
    """

    first_level_urls = (
        parse_sitemap_xml_and_get_urls_as_elements(sitemap_content)
        if as_elements
        else parse_sitemap_xml_and_get_urls(sitemap_content)
    )
    # Note that only level 2 sitemaps are supported, not level 3 or beyond, so no recursion is needed:
    nested_sitemap_links = parse_sitemap_xml_and_get_nested_sitemap_links(sitemap_content)

    # Quick exits if there are no URLs or nested sitemap links to process:
    if not first_level_urls and not nested_sitemap_links:
        return []
    if not nested_sitemap_links:
        return first_level_urls

    # We now need to process and merge URLs from multiple sitemaps:
    multiple_nested_sitemap_urls: list[list[Any]] = []
    if len(nested_sitemap_links) == 1:
        multiple_nested_sitemap_urls = worker_get_urls_from_sitemap_xml(nested_sitemap_links[0], as_elements, retries)
    else:
        max_workers = min(max(1, get_number_of_cpu_cores() - 1), len(nested_sitemap_links))
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            multiple_nested_sitemap_urls = list(
                executor.map(
                    worker_get_urls_from_sitemap_xml, nested_sitemap_links, repeat(as_elements), repeat(retries)
                )
            )

    all_urls = first_level_urls
    for nested_sitemap_urls in multiple_nested_sitemap_urls:
        all_urls.extend(nested_sitemap_urls)
    return all_urls
