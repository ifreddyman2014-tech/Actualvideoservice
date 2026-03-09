"""Scrapers package — swap mock for real platform clients here."""
from scrapers.base_scraper import BaseScraper, ScrapedVideo
from scrapers.mock_scraper import MockScraper

__all__ = ["BaseScraper", "ScrapedVideo", "MockScraper"]
