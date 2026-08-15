"""Smoke tests for the Olostep components."""

from __future__ import annotations

from components.lfx_olostep.olostep_components import (
    OlostepAnswerComponent,
    OlostepCrawlComponent,
    OlostepMapComponent,
    OlostepScrapeComponent,
)


def test_components_have_display_names() -> None:
    assert OlostepScrapeComponent().display_name == "Olostep Scrape"
    assert OlostepAnswerComponent().display_name == "Olostep Answer"
    assert OlostepCrawlComponent().display_name == "Olostep Crawl"
    assert OlostepMapComponent().display_name == "Olostep Map"


def test_components_have_outputs() -> None:
    assert OlostepScrapeComponent().outputs[0].name == "content"
    assert OlostepAnswerComponent().outputs[0].name == "answer"
    assert OlostepCrawlComponent().outputs[0].name == "pages"
    assert OlostepMapComponent().outputs[0].name == "urls"