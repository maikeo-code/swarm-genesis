"""
EKAS v1.0 — Testes de Integracao
Testa: base collector, pipeline data classes, integracao SwarmDB+EkasDB,
e o fluxo de dados entre os dois bancos.
"""

import sys
import tempfile
import shutil
import sqlite3
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent))

from collectors.base import RawContent, CollectionResult, BaseCollector
from ekas_engine import EkasDB
from engine import SwarmDB


# ============================================================
# FIXTURES
# ============================================================

@pytest.fixture
def ekas_db():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        db_path = Path(tmpdir) / "ekas.db"
        schema_src = Path(__file__).parent / "db" / "schema.sql"
        conn = sqlite3.connect(db_path)
        conn.executescript(schema_src.read_text(encoding="utf-8"))
        conn.commit()
        conn.close()
        yield EkasDB(db_path=db_path)


@pytest.fixture
def swarm_db():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        db_path = Path(tmpdir) / "learning.db"
        schema_src = Path(__file__).parent.parent / "db" / "schema.sql"
        conn = sqlite3.connect(db_path)
        conn.executescript(schema_src.read_text(encoding="utf-8"))
        conn.commit()
        conn.close()
        yield SwarmDB(db_path=db_path)


# ============================================================
# TEST: Base Collector
# ============================================================

class MockCollector(BaseCollector):
    source_type = "mock"

    def search(self, query, filters=None, max_results=10):
        items = [
            RawContent(
                source_type="mock",
                source_url=f"https://mock.com/{i}",
                title=f"Result {i} for {query}",
                raw_text=f"Content about {query} - item {i} " * 20,
            )
            for i in range(min(max_results, 3))
        ]
        return CollectionResult(items=items, total_found=len(items))

    def fetch(self, url_or_id):
        return RawContent(
            source_type="mock",
            source_url=url_or_id,
            title=f"Fetched: {url_or_id}",
            raw_text="Full content " * 20,
        )


class TestBaseCollector:
    def test_search(self):
        c = MockCollector()
        result = c.search("fastapi")
        assert len(result.items) == 3
        assert result.success

    def test_fetch(self):
        c = MockCollector()
        item = c.fetch("https://mock.com/test")
        assert item.title.startswith("Fetched:")

    def test_fetch_batch(self):
        c = MockCollector()
        result = c.fetch_batch(["url1", "url2"])
        assert len(result.items) == 2

    def test_validate_content(self):
        c = MockCollector()
        valid = RawContent("mock", "url", "Title", raw_text="x" * 100)
        assert c.validate_content(valid)
        invalid = RawContent("mock", "url", "", raw_text="")
        assert not c.validate_content(invalid)
        short = RawContent("mock", "url", "Title", raw_text="x" * 10)
        assert not c.validate_content(short)

    def test_empty_search(self):
        c = MockCollector()
        result = c.search("test", max_results=0)
        assert result.success  # no items but no errors


class TestRawContent:
    def test_defaults(self):
        rc = RawContent("youtube", "https://yt.com/1", "Video Test")
        assert rc.language == "pt-BR"
        assert rc.metadata == {}
        assert rc.tags == []
        assert rc.collected_at != ""


class TestCollectionResult:
    def test_success_with_items(self):
        items = [RawContent("mock", "url", "T")]
        r = CollectionResult(items=items, total_found=1)
        assert r.success

    def test_success_no_items_no_errors(self):
        r = CollectionResult(total_found=0)
        assert r.success

    def test_failure_with_errors(self):
        r = CollectionResult(errors=["Something failed"])
        assert not r.success


# ============================================================
# TEST: Integracao SwarmDB + EkasDB
# ============================================================

class TestSwarmEkasIntegration:
    def test_both_dbs_work_independently(self, swarm_db, ekas_db):
        # SwarmDB
        cid = swarm_db.start_cycle()
        assert cid >= 1
        # EkasDB
        ekas_db.register_project("test", "Test Project")
        p = ekas_db.get_project("test")
        assert p is not None

    def test_knowledge_flow(self, swarm_db, ekas_db):
        """Simula o fluxo: EKAS descobre -> salva no SwarmDB como conhecimento"""
        # EKAS descobre um concorrente
        cid_comp = ekas_db.add_competitor("Bling", category="ERP",
                                           strengths=["preco", "suporte"])
        comp = ekas_db.get_competitor(competitor_id=cid_comp)

        # Salva no SwarmDB como conhecimento semantico
        swarm_db.save_knowledge(
            category="concorrentes",
            key=comp["name"],
            value=f"ERP - Pontos fortes: preco, suporte",
            confidence=0.7
        )
        k = swarm_db.get_knowledge(category="concorrentes")
        assert len(k) == 1
        assert k[0]["key"] == "Bling"

    def test_opportunity_to_question(self, swarm_db, ekas_db):
        """Simula: EKAS encontra oportunidade -> gera pergunta no HIP"""
        # EKAS detecta gap
        oid = ekas_db.add_opportunity("gap", "Nenhum concorrente tem relatorio PDF",
                                       description="Oportunidade de diferenciacao")
        # Gera pergunta para o humano
        qid = swarm_db.save_human_question(
            "EKAS detectou gap: nenhum concorrente oferece relatorio PDF. Devemos implementar?",
            level="IMPORTANTE",
            theme="produto",
            context="Detectado pela analise de 3 concorrentes"
        )
        pending = swarm_db.get_pending_human_questions()
        assert len(pending["IMPORTANTE"]) == 1

    def test_feature_tracking_cross_db(self, swarm_db, ekas_db):
        """Simula: feature no EKAS rastreada como area no SwarmDB"""
        fid = ekas_db.add_feature("Dashboard Analytics", category="analytics",
                                    importance_score=8.5)
        ekas_db.update_feature_status(fid, "IN_PROGRESS")

        # SwarmDB rastreia como area
        cid = swarm_db.start_cycle()
        swarm_db.save_area_score(cid, "dashboard_analytics", 45.0,
                                  notes="EKAS: feature IN_PROGRESS, importance 8.5")
        scores = swarm_db.get_area_scores(cycle_id=cid)
        assert len(scores) == 1
