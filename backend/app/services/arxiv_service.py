import logging
import time
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Optional

import httpx
import feedparser

from app.config import settings

logger = logging.getLogger(__name__)

ARXIV_NAMESPACES = {
    "atom": "http://www.w3.org/2005/Atom",
    "arxiv": "http://arxiv.org/schemas/atom",
    "opensearch": "http://a9.com/-/spec/opensearch/1.1/",
}


class ArxivImportService:
    def __init__(self):
        self.base_url = settings.ARXIV_BASE_URL

    async def fetch_recent(self, category: str = "cs.*",
                            max_results: int = 100,
                            start: int = 0) -> list[dict]:
        query = f"cat:{category}"
        url = (
            f"{self.base_url}?search_query={query}"
            f"&start={start}&max_results={max_results}"
            f"&sortBy=submittedDate&sortOrder=descending"
        )

        logger.info(f"Fetching from arXiv: {url}")
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.get(url)
            response.raise_for_status()
            return self._parse_response(response.text)

    async def search(self, query: str, max_results: int = 100,
                      start: int = 0) -> list[dict]:
        url = (
            f"{self.base_url}?search_query=all:{query}"
            f"&start={start}&max_results={max_results}"
            f"&sortBy=relevance&sortOrder=descending"
        )

        logger.info(f"Searching arXiv: {url}")
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.get(url)
            response.raise_for_status()
            return self._parse_response(response.text)

    async def fetch_by_ids(self, arxiv_ids: list[str]) -> list[dict]:
        id_list = ",".join(arxiv_ids)
        url = f"{self.base_url}?id_list={id_list}"
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.get(url)
            response.raise_for_status()
            return self._parse_response(response.text)

    def _parse_response(self, xml_data: str) -> list[dict]:
        feed = feedparser.parse(xml_data)
        papers = []

        for entry in feed.entries:
            try:
                paper = self._parse_entry(entry)
                if paper:
                    papers.append(paper)
            except Exception as e:
                logger.warning(f"Failed to parse arXiv entry: {e}")
                continue

        logger.info(f"Parsed {len(papers)} papers from arXiv response")
        return papers

    def _parse_entry(self, entry) -> Optional[dict]:
        arxiv_id = entry.get("id", "").split("/")[-1].split("v")[0] if entry.get("id") else None
        if not arxiv_id:
            return None

        title = entry.get("title", "").replace("\n", " ").strip()
        summary = entry.get("summary", "").replace("\n", " ").strip()

        published = self._parse_date(entry.get("published"))
        updated = self._parse_date(entry.get("updated"))

        authors = []
        for author in entry.get("authors", []):
            authors.append({
                "name": author.get("name", ""),
                "affiliation": None,
            })

        categories = []
        for link in entry.get("links", []):
            if link.get("type") == "application/pdf":
                pdf_url = link.get("href")
                break
        else:
            pdf_url = None

        if hasattr(entry, "arxiv_primary_category"):
            cat = entry.arxiv_primary_category.get("term")
            if cat:
                categories.append(cat)

        if hasattr(entry, "tags"):
            for tag in entry.tags:
                term = tag.get("term")
                if term and term not in categories:
                    categories.append(term)

        doi = None
        if hasattr(entry, "arxiv_doi"):
            doi = entry.arxiv_doi

        return {
            "arxiv_id": arxiv_id,
            "title": title,
            "abstract": summary,
            "authors": authors,
            "categories": categories,
            "published_date": published or datetime.utcnow(),
            "updated_date": updated,
            "citation_count": 0,
            "pdf_url": pdf_url,
            "source_url": entry.get("id"),
            "doi": doi,
        }

    def _parse_date(self, date_str: Optional[str]) -> Optional[datetime]:
        if not date_str:
            return None
        try:
            return datetime.strptime(date_str[:10], "%Y-%m-%d")
        except (ValueError, IndexError):
            try:
                return datetime.strptime(date_str, "%Y-%m-%dT%H:%M:%SZ")
            except (ValueError, IndexError):
                return None
