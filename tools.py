
import json
import re
import requests

from urllib.parse import urljoin, urlparse, urldefrag
from bs4 import BeautifulSoup
from crewai.tools import tool

from config import (
    HEADERS,
    REQUEST_TIMEOUT,
    MAX_URLS_PER_STARTING_PAGE,
    MAX_CONTENT_LENGTH
)


# TOOL 1: Discover website URLs

@tool("discover_urls")
def discover_urls(base_url: str) -> str:
    """
    Discover unique links from the same website.
    Returns a JSON array of URLs.
    """

    try:
        response = requests.get(
            base_url,
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "")

        if "html" not in content_type.lower():
            return json.dumps([])

        soup = BeautifulSoup(response.text, "html.parser")

        base_domain = urlparse(base_url).netloc.lower()

        discovered = []

        for link in soup.find_all("a", href=True):

            url = urljoin(base_url, link["href"])
            url, _ = urldefrag(url)

            parsed = urlparse(url)

            if parsed.scheme not in ("http", "https"):
                continue

            if parsed.netloc.lower() != base_domain:
                continue

            if url not in discovered:
                discovered.append(url)

            if len(discovered) >= MAX_URLS_PER_STARTING_PAGE:
                break

        return json.dumps(discovered, ensure_ascii=False)

    except requests.RequestException as exc:

        return json.dumps({
            "error": str(exc),
            "url": base_url
        })


# TOOL 2: Extract webpage content

@tool("extract_content")
def extract_content(url: str) -> str:
    """
    Extract the webpage title and readable text.
    Returns a JSON object.
    """

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "")

        if "html" not in content_type.lower():
            return json.dumps({
                "url": url,
                "error": "The URL did not return an HTML page."
            })

        soup = BeautifulSoup(response.text, "html.parser")

        title = (
            soup.title.get_text(" ", strip=True)
            if soup.title
            else ""
        )

        # Remove unnecessary webpage sections
        for tag in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "aside",
            "noscript",
            "svg",
            "form"
        ]):
            tag.decompose()

        main = soup.find("main") or soup.find("article") or soup.body

        if main:
            text = main.get_text(" ", strip=True)
        else:
            text = soup.get_text(" ", strip=True)

        # Clean extra spaces
        text = re.sub(r"\s+", " ", text).strip()

        return json.dumps({
            "url": url,
            "title": title,
            "content": text[:MAX_CONTENT_LENGTH]
        }, ensure_ascii=False)

    except requests.RequestException as exc:

        return json.dumps({
            "url": url,
            "error": str(exc)
        })
