"""Olostep components for Langflow — web scraping, answers, crawling, and site mapping."""

from __future__ import annotations

from lfx.custom.custom_component.component import Component
from lfx.io import IntInput, MessageTextInput, Output, SecretStrInput
from lfx.schema.message import Message


def _unwrap(response):
    """Return the inner result object, whether the SDK nests it under
    `.result` or exposes fields directly on the response."""
    return getattr(response, "result", response)


def _client(api_key: str):
    from olostep import Olostep

    return Olostep(api_key=api_key)


class OlostepScrapeComponent(Component):
    display_name = "Olostep Scrape"
    description = "Scrape a single URL and return its content as clean markdown."
    icon = "globe"

    inputs = [
        SecretStrInput(
            name="api_key",
            display_name="Olostep API Key",
            info="Get one at https://www.olostep.com/dashboard/api-keys",
            required=True,
        ),
        MessageTextInput(
            name="url",
            display_name="URL",
            info="The URL to scrape.",
            required=True,
        ),
    ]
    outputs = [Output(display_name="Content", name="content", method="build")]

    def build(self) -> Message:
        response = _client(self.api_key).scrapes.create(
            url_to_scrape=self.url,
            formats=["markdown"],
        )
        result = _unwrap(response)
        content = getattr(result, "markdown_content", "") or ""
        return Message(text=content)


class OlostepAnswerComponent(Component):
    display_name = "Olostep Answer"
    description = "Get an AI-grounded answer to a question, synthesized from live web sources."
    icon = "message-circle"

    inputs = [
        SecretStrInput(
            name="api_key",
            display_name="Olostep API Key",
            info="Get one at https://www.olostep.com/dashboard/api-keys",
            required=True,
        ),
        MessageTextInput(
            name="task",
            display_name="Question",
            info="The question or task to answer.",
            required=True,
        ),
    ]
    outputs = [Output(display_name="Answer", name="answer", method="build")]

    def build(self) -> Message:
        response = _client(self.api_key).answers.create(task=self.task)
        result = _unwrap(response)
        content = getattr(result, "json_content", None)
        if content is None:
            content = getattr(result, "markdown_content", None)
        if content is None:
            content = getattr(result, "answer", "") or ""
        return Message(text=str(content))


class OlostepCrawlComponent(Component):
    display_name = "Olostep Crawl"
    description = "Crawl a website from a start URL and return the pages' content."
    icon = "spider"

    inputs = [
        SecretStrInput(
            name="api_key",
            display_name="Olostep API Key",
            info="Get one at https://www.olostep.com/dashboard/api-keys",
            required=True,
        ),
        MessageTextInput(
            name="start_url",
            display_name="Start URL",
            info="The URL to start crawling from.",
            required=True,
        ),
        IntInput(
            name="max_pages",
            display_name="Max Pages",
            info="Maximum number of pages to crawl.",
            value=20,
        ),
    ]
    outputs = [Output(display_name="Pages", name="pages", method="build")]

    def build(self) -> Message:
        client = _client(self.api_key)
        crawl = client.crawls.create(
            start_url=self.start_url,
            max_pages=self.max_pages,
        )
        pages_content = []
        for page in crawl.pages():
            retrieved = client.retrieve(
                retrieve_id=page.retrieve_id,
                formats=["markdown"],
            )
            result = _unwrap(retrieved)
            content = getattr(result, "markdown_content", "") or ""
            page_url = getattr(page, "url", "") or ""
            pages_content.append(f"# {page_url}\n\n{content}")
        return Message(text="\n\n---\n\n".join(pages_content))


class OlostepMapComponent(Component):
    display_name = "Olostep Map"
    description = "Discover all the URLs on a website."
    icon = "map"

    inputs = [
        SecretStrInput(
            name="api_key",
            display_name="Olostep API Key",
            info="Get one at https://www.olostep.com/dashboard/api-keys",
            required=True,
        ),
        MessageTextInput(
            name="url",
            display_name="URL",
            info="The site URL to map.",
            required=True,
        ),
    ]
    outputs = [Output(display_name="URLs", name="urls", method="build")]

    def build(self) -> Message:
        sitemap = _client(self.api_key).maps.create(url=self.url)
        raw_urls = sitemap.urls
        if callable(raw_urls):
            raw_urls = raw_urls()
        url_strings = []
        for u in raw_urls:
            if isinstance(u, str):
                url_strings.append(u)
            else:
                url_strings.append(getattr(u, "url", str(u)))
        return Message(text="\n".join(url_strings))