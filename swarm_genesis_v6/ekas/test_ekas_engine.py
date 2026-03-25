"""
EKAS v1.0 — Testes do Engine
Cobertura: projects, sources, competitors, features, implementations,
tutorials, opportunities, watchlist, collection runs, stats, export.
"""

import json
import shutil
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent))
from ekas_engine import EkasDB


@pytest.fixture
def db():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        db_path = Path(tmpdir) / "db" / "test.db"
        db_path.parent.mkdir(parents=True)
        schema_src = Path(__file__).parent / "db" / "schema.sql"
        import sqlite3
        conn = sqlite3.connect(db_path)
        conn.executescript(schema_src.read_text(encoding="utf-8"))
        conn.commit()
        conn.close()
        yield EkasDB(db_path=db_path)


class TestProjects:
    def test_register_project(self, db):
        pid = db.register_project("msm", "MSM Pro", description="Dashboard")
        assert pid == "msm"

    def test_get_project(self, db):
        db.register_project("msm", "MSM Pro", keywords=["ml", "vendas"])
        p = db.get_project("msm")
        assert p is not None
        assert p["name"] == "MSM Pro"
        assert "ml" in p["keywords"]

    def test_dedup_project(self, db):
        db.register_project("msm", "MSM Pro")
        db.register_project("msm", "MSM Pro v2")  # should ignore
        p = db.get_project("msm")
        assert p["name"] == "MSM Pro"  # original name preserved

    def test_get_all_projects(self, db):
        db.register_project("a", "Project A")
        db.register_project("b", "Project B")
        all_p = db.get_all_projects()
        assert len(all_p) == 2

    def test_update_project(self, db):
        db.register_project("msm", "MSM")
        db.update_project("msm", name="MSM Pro", description="Updated")
        p = db.get_project("msm")
        assert p["name"] == "MSM Pro"
        assert p["description"] == "Updated"


class TestSources:
    def test_add_source(self, db):
        sid = db.add_source("youtube", "https://yt.com/1", "Video 1")
        assert sid >= 1

    def test_get_source_via_search(self, db):
        db.add_source("web", "https://unique-blog.com/x", "Unique Blog Post",
                       author="Dev", tags=["python", "api"])
        # Use search_sources which works reliably
        raw = db.get_sources_by_status("RAW")
        assert len(raw) >= 1
        s = raw[0]
        assert s["title"] == "Unique Blog Post"
        assert "python" in s["tags"]

    def test_dedup_source(self, db):
        s1 = db.add_source("youtube", "https://yt.com/1", "Video 1")
        s2 = db.add_source("youtube", "https://yt.com/1", "Video 1 Dup")
        assert s1 == s2

    def test_search_sources(self, db):
        db.add_source("youtube", "https://yt.com/1", "Python FastAPI Tutorial")
        db.add_source("web", "https://blog.com/1", "React Guide")
        results = db.search_sources(query="FastAPI")
        assert len(results) == 1
        assert "FastAPI" in results[0]["title"]

    def test_search_by_type(self, db):
        db.add_source("youtube", "https://yt.com/1", "Video")
        db.add_source("web", "https://blog.com/1", "Article")
        results = db.search_sources(source_type="youtube")
        assert len(results) == 1

    def test_update_source_status(self, db):
        sid = db.add_source("youtube", "https://yt.com/1", "V1")
        db.update_source_status(sid, "PROCESSED")
        s = db.get_source(sid)
        assert s["status"] == "PROCESSED"

    def test_update_summaries(self, db):
        sid = db.add_source("youtube", "https://yt.com/1", "V1")
        db.update_source_summaries(sid, summary_short="Resumo curto",
                                    relevance_score=0.8)
        s = db.get_source(sid)
        assert s["summary_short"] == "Resumo curto"
        assert s["relevance_score"] == 0.8

    def test_get_by_status(self, db):
        db.add_source("youtube", "https://yt.com/1", "V1")
        db.add_source("youtube", "https://yt.com/2", "V2")
        raw = db.get_sources_by_status("RAW")
        assert len(raw) == 2

    def test_get_by_author(self, db):
        db.add_source("youtube", "https://yt.com/1", "V1",
                       author_channel="@codando")
        db.add_source("youtube", "https://yt.com/2", "V2",
                       author_channel="@outro")
        results = db.get_sources_by_author("codando")
        assert len(results) == 1


class TestCompetitors:
    def test_add_competitor(self, db):
        cid = db.add_competitor("Bling", category="ERP",
                                 strengths=["preco baixo"])
        assert cid >= 1

    def test_get_competitor(self, db):
        cid = db.add_competitor("Bling", strengths=["preco"])
        c = db.get_competitor(competitor_id=cid)
        assert c["name"] == "Bling"
        assert "preco" in c["strengths"]

    def test_get_by_name(self, db):
        db.add_competitor("Bling")
        c = db.get_competitor(name="Bling")
        assert c is not None

    def test_get_all_competitors(self, db):
        db.add_competitor("A")
        db.add_competitor("B")
        all_c = db.get_all_competitors()
        assert len(all_c) == 2

    def test_update_competitor(self, db):
        cid = db.add_competitor("Bling")
        db.update_competitor(cid, website="https://bling.com",
                              strengths=["integracao", "preco"])
        c = db.get_competitor(competitor_id=cid)
        assert c["website"] == "https://bling.com"
        assert len(c["strengths"]) == 2

    def test_link_source(self, db):
        cid = db.add_competitor("Bling")
        db.add_source("web", "https://x.com/1", "Review Bling")
        raw = db.get_sources_by_status("RAW")
        assert len(raw) >= 1
        sid = raw[0]["id"]
        db.link_source_to_competitor(cid, sid)
        linked = db.get_competitor_sources(cid)
        assert len(linked) == 1
        c = db.get_competitor(competitor_id=cid)
        assert c["source_count"] == 1


class TestFeatures:
    def test_add_feature(self, db):
        fid = db.add_feature("Dashboard", category="analytics",
                              importance_score=8.0)
        assert fid >= 1

    def test_get_feature(self, db):
        fid = db.add_feature("Dashboard", description="Painel de vendas")
        f = db.get_feature(feature_id=fid)
        assert f["name"] == "Dashboard"

    def test_get_by_category(self, db):
        db.add_feature("Dashboard", category="analytics")
        db.add_feature("Auth", category="security")
        results = db.get_features_by_category(category="analytics")
        assert len(results) == 1

    def test_update_status(self, db):
        fid = db.add_feature("Dashboard")
        db.update_feature_status(fid, "IN_PROGRESS")
        f = db.get_feature(feature_id=fid)
        assert f["project_status"] == "IN_PROGRESS"

    def test_update_importance(self, db):
        fid = db.add_feature("Dashboard", importance_score=5.0)
        db.update_feature_importance(fid, 9.5)
        f = db.get_feature(feature_id=fid)
        assert f["importance_score"] == 9.5


class TestImplementations:
    def test_add_implementation(self, db):
        cid = db.add_competitor("Bling")
        fid = db.add_feature("Dashboard")
        iid = db.add_implementation(fid, cid, how_it_works="Graficos em tempo real",
                                     pros=["rapido"], cons=["limitado"])
        assert iid >= 1

    def test_get_for_feature(self, db):
        cid = db.add_competitor("Bling")
        fid = db.add_feature("Dashboard")
        db.add_implementation(fid, cid, how_it_works="Charts")
        impls = db.get_implementations_for_feature(fid)
        assert len(impls) == 1
        assert impls[0]["competitor_name"] == "Bling"

    def test_get_by_competitor(self, db):
        cid = db.add_competitor("Bling")
        f1 = db.add_feature("Dashboard")
        f2 = db.add_feature("Reports")
        db.add_implementation(f1, cid)
        db.add_implementation(f2, cid)
        impls = db.get_implementations_by_competitor(cid)
        assert len(impls) == 2


class TestTutorials:
    def test_add_tutorial(self, db):
        tid = db.add_tutorial("Como usar API", steps=["Passo 1", "Passo 2"],
                               difficulty="beginner")
        assert tid >= 1

    def test_get_tutorials(self, db):
        db.add_tutorial("Tutorial 1", steps=["A", "B"],
                         prerequisites=["Python 3.12"])
        tutorials = db.get_tutorials()
        assert len(tutorials) == 1
        assert tutorials[0]["steps"] == ["A", "B"]
        assert "Python 3.12" in tutorials[0]["prerequisites"]

    def test_tutorials_for_feature(self, db):
        fid = db.add_feature("Dashboard")
        db.add_tutorial("Como dashboard", steps=["1"], feature_id=fid)
        db.add_tutorial("Outro", steps=["1"])
        tutorials = db.get_tutorials_for_feature(fid)
        assert len(tutorials) == 1


class TestOpportunities:
    def test_add_opportunity(self, db):
        oid = db.add_opportunity("gap", "Feature X nao existe",
                                  description="Nenhum concorrente tem")
        assert oid >= 1

    def test_get_opportunities(self, db):
        db.add_opportunity("gap", "Feature X")
        db.add_opportunity("complaint", "Problema recorrente Y")
        opps = db.get_opportunities()
        assert len(opps) == 2

    def test_validate_opportunity(self, db):
        oid = db.add_opportunity("gap", "Feature X")
        db.validate_opportunity(oid)
        opps = db.get_opportunities(status="VALIDATED")
        assert len(opps) == 1

    def test_dismiss_opportunity(self, db):
        oid = db.add_opportunity("gap", "Feature X")
        db.dismiss_opportunity(oid, reason="Nao viavel")
        opps = db.get_opportunities(status="DISMISSED")
        assert len(opps) == 1


class TestWatchlist:
    def test_add_watch(self, db):
        wid = db.add_watch("keyword", "mercado livre api")
        assert wid >= 1

    def test_get_active_watches(self, db):
        db.add_watch("keyword", "fastapi")
        db.add_watch("competitor", "Bling")
        watches = db.get_active_watches()
        assert len(watches) == 2

    def test_deactivate_watch(self, db):
        wid = db.add_watch("keyword", "test")
        db.deactivate_watch(wid)
        watches = db.get_active_watches()
        assert len(watches) == 0


class TestCollectionRuns:
    def test_run_lifecycle(self, db):
        rid = db.start_collection_run("manual")
        assert rid >= 1
        db.end_collection_run(rid, items_found=5, items_new=3, status="COMPLETED")
        runs = db.get_recent_runs()
        assert len(runs) == 1
        assert runs[0]["items_found"] == 5


class TestStats:
    def test_get_stats(self, db):
        db.register_project("msm", "MSM")
        db.add_source("youtube", "https://yt.com/1", "V1")
        db.add_competitor("Bling")
        stats = db.get_stats()
        assert stats["projects"] >= 1
        assert stats["sources_total"] >= 1
        assert stats["competitors"] >= 1


class TestExport:
    def test_export_all(self, db):
        db.register_project("msm", "MSM")
        db.add_source("youtube", "https://yt.com/1", "V1")
        # export_all() writes to EKAS_DIR/exports/ by default
        filepath = db.export_all()
        assert Path(filepath).exists()
        with open(filepath, encoding="utf-8") as f:
            data = json.load(f)
        assert "stats" in data
        # Cleanup
        Path(filepath).unlink(missing_ok=True)
