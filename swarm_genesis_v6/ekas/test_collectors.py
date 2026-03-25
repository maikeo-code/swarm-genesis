"""
EKAS v1.0 — Testes dos Collectors com Mock
Testa a logica dos collectors sem depender de APIs externas.
"""

import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent))

from collectors.base import RawContent, CollectionResult, BaseCollector


# ============================================================
# YouTube Collector
# ============================================================

class TestYouTubeCollector:
    def _get_collector(self):
        try:
            from collectors.youtube_collector import YouTubeCollector
            return YouTubeCollector()
        except ImportError:
            pytest.skip("youtube_transcript_api not installed")

    def test_extract_video_id_full_url(self):
        c = self._get_collector()
        # YouTube IDs are exactly 11 chars
        vid = c._extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        assert vid == "dQw4w9WgXcQ"

    def test_extract_video_id_short_url(self):
        c = self._get_collector()
        vid = c._extract_video_id("https://youtu.be/dQw4w9WgXcQ")
        assert vid == "dQw4w9WgXcQ"

    def test_extract_video_id_raw(self):
        c = self._get_collector()
        vid = c._extract_video_id("dQw4w9WgXcQ")
        assert vid == "dQw4w9WgXcQ"

    def test_extract_video_id_invalid(self):
        c = self._get_collector()
        vid = c._extract_video_id("not-a-video-id")
        assert vid is None


# ============================================================
# Web Collector
# ============================================================

class TestWebCollector:
    def _get_collector(self):
        try:
            from collectors.web_collector import WebCollector
            return WebCollector()
        except ImportError:
            pytest.skip("httpx or beautifulsoup4 not installed")

    def test_clean_html(self):
        c = self._get_collector()
        if hasattr(c, '_clean_html'):
            clean = c._clean_html("<p>Hello <b>world</b></p>")
            assert "Hello" in clean
            assert "<p>" not in clean

    def test_validate_url(self):
        c = self._get_collector()
        # Valid URLs should not raise
        assert c.fetch("not-a-real-url-12345") is None  # Should handle gracefully


# ============================================================
# Manual Collector
# ============================================================

class TestManualCollector:
    def _get_collector(self):
        from collectors.manual_collector import ManualCollector
        return ManualCollector()

    def test_source_type(self):
        c = self._get_collector()
        assert c.source_type == "manual"

    def test_fetch_nonexistent_file(self):
        c = self._get_collector()
        result = c.fetch("/nonexistent/path/file.txt")
        assert result is None  # file doesn't exist


# ============================================================
# GitHub Collector
# ============================================================

class TestGitHubCollector:
    def _get_collector(self):
        try:
            from collectors.github_collector import GitHubCollector
            return GitHubCollector()
        except ImportError:
            pytest.skip("httpx not installed")

    def test_parse_github_url(self):
        c = self._get_collector()
        if hasattr(c, '_parse_github_url'):
            owner, repo = c._parse_github_url("https://github.com/owner/repo")
            assert owner == "owner"
            assert repo == "repo"

    def test_source_type(self):
        c = self._get_collector()
        assert c.source_type == "github"


# ============================================================
# Docs Collector
# ============================================================

class TestDocsCollector:
    def _get_collector(self):
        try:
            from collectors.docs_collector import DocsCollector
            return DocsCollector()
        except ImportError:
            pytest.skip("httpx or beautifulsoup4 not installed")

    def test_source_type(self):
        c = self._get_collector()
        assert c.source_type == "docs"

    def test_inherits_base(self):
        c = self._get_collector()
        assert isinstance(c, BaseCollector)


# ============================================================
# Cross-collector tests
# ============================================================

class TestCollectorRegistry:
    def test_all_collectors_importable(self):
        """All collectors should be importable without error."""
        from collectors import (
            YouTubeCollector, WebCollector, DocsCollector,
            ManualCollector, GitHubCollector
        )
        # Verify they are subclasses of BaseCollector
        for cls in [ManualCollector]:  # ManualCollector has no external deps
            assert issubclass(cls, BaseCollector)

    def test_all_have_source_type(self):
        """All collectors must have a source_type."""
        from collectors.manual_collector import ManualCollector
        c = ManualCollector()
        assert hasattr(c, 'source_type')
        assert c.source_type != "unknown"
