"""
SWARM GENESIS v7.0 — Testes do Engine
Cobertura: ciclos, feedbacks, sucessos, falhas, regras, agentes,
debates, experimentos, HIP, memoria (3 camadas), checkpoints,
code changes, action log.
"""

import os
import sys
import json
import pytest
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from engine import SwarmDB


@pytest.fixture
def db():
    """Cria banco temporario para cada teste."""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "db" / "test.db"
        db_path.parent.mkdir(parents=True)
        # Copiar schema para o tmpdir
        schema_src = Path(__file__).parent / "db" / "schema.sql"
        schema_dst = Path(tmpdir) / "db" / "schema.sql"
        schema_dst.parent.mkdir(parents=True, exist_ok=True)
        import shutil
        shutil.copy2(schema_src, schema_dst)
        # SwarmDB espera schema em BASE_DIR/db/schema.sql
        # Mas podemos passar db_path e copiar o schema manualmente
        import sqlite3
        conn = sqlite3.connect(db_path)
        conn.executescript(schema_src.read_text(encoding="utf-8"))
        conn.commit()
        conn.close()
        instance = SwarmDB(db_path=db_path)
        yield instance


class TestCycles:
    def test_start_cycle(self, db):
        cid = db.start_cycle()
        assert cid >= 1
        current = db.get_current_cycle()
        assert current is not None
        assert current["status"] == "running"

    def test_end_cycle(self, db):
        cid = db.start_cycle()
        db.end_cycle(cid, summary="Teste completo", score_global=75.0)
        current = db.get_current_cycle()
        assert current is None  # nenhum running
        history = db.get_cycle_history()
        assert len(history) == 1
        assert history[0]["summary"] == "Teste completo"
        assert history[0]["score_global"] == 75.0

    def test_multiple_cycles(self, db):
        c1 = db.start_cycle()
        db.end_cycle(c1, summary="Ciclo 1", score_global=50.0)
        c2 = db.start_cycle()
        db.end_cycle(c2, summary="Ciclo 2", score_global=60.0)
        history = db.get_cycle_history()
        assert len(history) == 2
        assert history[0]["id"] == c2  # mais recente primeiro


class TestFeedbacks:
    def test_register_feedback(self, db):
        cid = db.start_cycle()
        fid = db.register_feedback(
            source="curiosa", topic="auth", question="Como funciona?",
            answer="Via JWT", confidence=0.8, cycle_id=cid
        )
        assert fid >= 1
        feedbacks = db.get_recent_feedbacks(10)
        assert len(feedbacks) == 1
        assert feedbacks[0]["topic"] == "auth"

    def test_feedbacks_by_topic(self, db):
        db.register_feedback("a", "auth_jwt", "q1", "a1")
        db.register_feedback("b", "database", "q2", "a2")
        db.register_feedback("c", "auth_oauth", "q3", "a3")
        results = db.get_feedbacks_by_topic("auth")
        assert len(results) == 2

    def test_feedback_increments_cycle_counter(self, db):
        cid = db.start_cycle()
        db.register_feedback("a", "t", "q", "a", cycle_id=cid)
        db.register_feedback("b", "t2", "q2", "a2", cycle_id=cid)
        cycle = db.get_current_cycle()
        assert cycle["total_feedbacks"] == 2


class TestSucessos:
    def test_register_success(self, db):
        fid = db.register_feedback("a", "t", "q", "a")
        sid = db.register_success(fid, "t", "Insight importante", evidence="prova")
        assert sid >= 1
        top = db.get_top_successes()
        assert len(top) == 1

    def test_dedup_success(self, db):
        fid = db.register_feedback("a", "t", "q", "a")
        s1 = db.register_success(fid, "t", "Mesmo insight")
        s2 = db.register_success(fid, "t", "Mesmo insight")
        assert s1 == s2  # dedup
        top = db.get_top_successes()
        assert top[0]["times_confirmed"] == 2


class TestFalhas:
    def test_register_failure(self, db):
        fid = db.register_feedback("a", "t", "q", "a")
        fail_id = db.register_failure(fid, "auth", "Token expirado")
        assert fail_id >= 1
        unresolved = db.get_unresolved_failures()
        assert len(unresolved) == 1

    def test_resolve_failure(self, db):
        fid = db.register_feedback("a", "t", "q", "a")
        fail_id = db.register_failure(fid, "auth", "Token expirado")
        db.mark_failure_resolved(fail_id, "Adicionado refresh token")
        unresolved = db.get_unresolved_failures()
        assert len(unresolved) == 0

    def test_dedup_failure(self, db):
        fid = db.register_feedback("a", "t", "q", "a")
        f1 = db.register_failure(fid, "auth", "Token expirado")
        f2 = db.register_failure(fid, "auth", "Token expirado")
        assert f1 == f2
        unresolved = db.get_unresolved_failures()
        assert unresolved[0]["times_failed"] == 2


class TestRules:
    def test_create_rule(self, db):
        rid = db.create_rule("Sempre validar input", source="analista")
        assert rid >= 1
        rules = db.get_active_rules()
        assert any(r["id"] == rid for r in rules)

    def test_update_rule_stats_success(self, db):
        rid = db.create_rule("Regra teste", source="test", confidence=0.5)
        db.update_rule_stats(rid, succeeded=True)
        rules = db.get_active_rules()
        rule = [r for r in rules if r["id"] == rid][0]
        assert rule["times_succeeded"] == 1
        assert rule["confidence"] == 0.55

    def test_auto_deprecate_rule(self, db):
        rid = db.create_rule("Regra ruim", source="test", confidence=0.3)
        db.update_rule_stats(rid, succeeded=False)  # conf 0.2
        db.update_rule_stats(rid, succeeded=False)  # conf 0.1
        db.update_rule_stats(rid, succeeded=False)  # conf 0.0, times_failed=3
        rules = db.get_active_rules()
        assert not any(r["id"] == rid for r in rules)
        deprecated = db.get_deprecated_rules()
        assert any(r["id"] == rid for r in deprecated)


class TestAgents:
    def test_agents_exist(self, db):
        agents = db.get_all_agents()
        assert len(agents) >= 20  # fundadores

    def test_register_agent_dedup(self, db):
        id1 = db.register_agent("test-agent", "Tester")
        id2 = db.register_agent("test-agent", "Tester 2")
        assert id1 == id2

    def test_update_fitness_promotion(self, db):
        db.register_agent("promo-agent", "Test", fitness_score=80.0)
        db.update_agent_fitness("promo-agent", delta=10.0,
                                outcome="success", action="test")
        agent = db.get_agent_fitness("promo-agent")
        assert agent["fitness_score"] == 90.0
        assert agent["status"] == "ELITE"

    def test_update_fitness_demotion(self, db):
        db.register_agent("weak-agent", "Test", fitness_score=35.0)
        db.update_agent_fitness("weak-agent", delta=-10.0,
                                outcome="failure", action="test")
        agent = db.get_agent_fitness("weak-agent")
        assert agent["fitness_score"] == 25.0
        assert agent["status"] == "WEAK"

    def test_retire_agent(self, db):
        db.register_agent("old-agent", "Test")
        db.retire_agent("old-agent", "Baixo fitness")
        retired = db.get_retired_agents()
        assert any(a["name"] == "old-agent" for a in retired)
        active = db.get_all_agents()
        assert not any(a["name"] == "old-agent" for a in active)


class TestDebates:
    def test_debate_lifecycle(self, db):
        did = db.open_debate("Tema", "Proposta", "curiosa")
        assert did >= 1
        db.vote_debate(did, "critic", "for", "Concordo", weight=1.0)
        db.vote_debate(did, "developer", "against", "Discordo", weight=1.0)
        db.close_debate(did, "Aprovado por maioria")


class TestExperiments:
    def test_experiment_lifecycle(self, db):
        eid = db.create_experiment("Teste X", "Se X entao Y",
                                   proposed_by="cientista")
        assert eid >= 1
        db.close_experiment(eid, "CONFIRMED",
                            metrics_after={"score": 80},
                            conclusion="Hipotese confirmada")


class TestHIP:
    def test_human_question_lifecycle(self, db):
        qid = db.save_human_question("Qual framework?",
                                      level="IMPORTANTE", theme="tech")
        assert qid >= 1
        pending = db.get_pending_human_questions()
        assert len(pending["IMPORTANTE"]) == 1
        db.answer_human_question(qid, "FastAPI")
        pending = db.get_pending_human_questions()
        assert len(pending["IMPORTANTE"]) == 0

    def test_human_question_dedup(self, db):
        q1 = db.save_human_question("Mesma pergunta?", level="IMPORTANTE")
        q2 = db.save_human_question("Mesma pergunta?", level="IMPORTANTE")
        assert q1 == q2

    def test_human_preferences(self, db):
        db.save_human_preference("perfil", "nivel", "iniciante", 0.8)
        prefs = db.get_human_preferences()
        assert prefs["perfil"]["nivel"]["value"] == "iniciante"
        # Upsert
        db.save_human_preference("perfil", "nivel", "intermediario", 0.9)
        prefs = db.get_human_preferences()
        assert prefs["perfil"]["nivel"]["value"] == "intermediario"


class TestDNA:
    def test_immutable_rules(self, db):
        rules = db.get_dna_rules()
        immutable = [r for r in rules if r["immutable"]]
        assert len(immutable) == 10

    def test_cannot_change_immutable(self, db):
        with pytest.raises(PermissionError):
            db.update_dna_rule("no_delete_tests", "Nova regra",
                               "test", "tentativa")


class TestMemoryEpisodic:
    def test_save_and_get_episode(self, db):
        cid = db.start_cycle()
        eid = db.save_episode("curiosa", "explore", target="engine.py",
                              result="success", cycle_id=cid)
        assert eid >= 1
        episodes = db.get_episodes(cycle_id=cid)
        assert len(episodes) == 1
        assert episodes[0]["agent_name"] == "curiosa"


class TestMemorySemantic:
    def test_save_and_get_knowledge(self, db):
        db.save_knowledge("arquitetura", "banco", "PostgreSQL")
        knowledge = db.get_knowledge(category="arquitetura")
        assert len(knowledge) == 1
        assert knowledge[0]["value"] == "PostgreSQL"

    def test_upsert_knowledge(self, db):
        db.save_knowledge("arch", "db", "MySQL")
        db.save_knowledge("arch", "db", "PostgreSQL")
        knowledge = db.get_knowledge(category="arch")
        assert len(knowledge) == 1
        assert knowledge[0]["value"] == "PostgreSQL"


class TestMemoryPatterns:
    def test_save_pattern(self, db):
        pid = db.save_pattern("bug", "Timeout em conexoes Redis")
        assert pid >= 1
        patterns = db.get_patterns()
        assert len(patterns) == 1

    def test_dedup_pattern(self, db):
        p1 = db.save_pattern("bug", "Mesmo bug")
        p2 = db.save_pattern("bug", "Mesmo bug")
        assert p1 == p2
        patterns = db.get_patterns()
        assert patterns[0]["occurrences"] == 2


class TestAreaScores:
    def test_save_and_get_scores(self, db):
        cid = db.start_cycle()
        db.save_area_score(cid, "auth", 45.0, "Precisa melhorar")
        db.save_area_score(cid, "vendas", 70.0, "Bom")
        scores = db.get_area_scores(cycle_id=cid)
        assert len(scores) == 2

    def test_area_evolution(self, db):
        c1 = db.start_cycle()
        db.end_cycle(c1)
        c2 = db.start_cycle()
        db.save_area_score(c1, "auth", 40.0)
        db.save_area_score(c2, "auth", 55.0)
        evolution = db.get_area_evolution("auth")
        assert len(evolution) == 2
        assert evolution[1]["score"] > evolution[0]["score"]


class TestCheckpoints:
    def test_save_and_get_checkpoint(self, db):
        cid = db.start_cycle()
        cpid = db.save_checkpoint(cid, "exploration",
                                   progress={"step": 3, "pending": ["q1"]})
        assert cpid >= 1
        last = db.get_last_checkpoint()
        assert last is not None
        assert last["phase"] == "exploration"
        progress = json.loads(last["progress_json"])
        assert progress["step"] == 3

    def test_resume_checkpoint(self, db):
        cid = db.start_cycle()
        cpid = db.save_checkpoint(cid, "validation")
        db.mark_checkpoint_resumed(cpid)
        last = db.get_last_checkpoint()
        assert last is None  # nenhum nao-retomado


class TestCodeChanges:
    def test_register_and_test_change(self, db):
        cid = db.start_cycle()
        chid = db.register_code_change(cid, "developer", "auth.py", "modify",
                                        description="Fix token")
        assert chid >= 1
        db.mark_change_tested(chid, True)
        pending = db.get_pending_changes()
        assert len(pending) == 0

    def test_rollback_change(self, db):
        cid = db.start_cycle()
        chid = db.register_code_change(cid, "developer", "service.py", "edit")
        db.rollback_change(chid, reason="Testes falharam")
        history = db.get_change_history()
        assert history[0]["rolled_back"] == 1


class TestActionLog:
    def test_log_and_get_actions(self, db):
        cid = db.start_cycle()
        lid = db.log_action(cid, "curiosa", "read_file",
                            target="engine.py", tokens_used=100)
        assert lid >= 1
        log = db.get_action_log(cycle_id=cid)
        assert len(log) == 1

    def test_token_usage(self, db):
        cid = db.start_cycle()
        db.log_action(cid, "curiosa", "read", tokens_used=100)
        db.log_action(cid, "respondedora", "answer", tokens_used=200)
        usage = db.get_token_usage()
        assert usage["total_tokens"] == 300
        assert usage["by_agent"]["curiosa"] == 100


class TestContext:
    def test_get_context_returns_all_keys(self, db):
        ctx = db.get_context()
        expected_keys = [
            "stats", "current_cycle", "top_successes", "unresolved_failures",
            "unanswered_questions", "active_rules", "recent_feedbacks",
            "recent_consensus", "all_agents", "human_questions",
            "human_preferences", "dna_rules", "patterns", "knowledge_summary",
            "area_scores", "last_checkpoint", "pending_code_changes",
            "recent_action_log", "token_usage"
        ]
        for key in expected_keys:
            assert key in ctx, f"Missing key: {key}"


class TestExport:
    def test_export_all(self, db):
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = db.export_all(output_dir=Path(tmpdir))
            assert os.path.exists(filepath)
            with open(filepath, encoding="utf-8") as f:
                data = json.load(f)
            assert "stats" in data
            assert "agents" in data
            assert data["version"] == "7.0"


class TestStats:
    def test_stats_keys(self, db):
        stats = db.get_stats()
        assert "total_feedbacks" in stats
        assert "total_code_changes" in stats
        assert "total_actions_logged" in stats
        assert "total_tokens_used" in stats
        assert "active_checkpoints" in stats


class TestEdgeCases:
    def test_unicode_feedback(self, db):
        fid = db.register_feedback(
            "curiosa", "autenticação", "Como funciona o módulo?",
            "Via JWT com refresh token e expiração"
        )
        fb = db.get_feedbacks_by_topic("autenticação")
        assert len(fb) == 1
        assert "módulo" in fb[0]["question"]

    def test_unicode_knowledge(self, db):
        db.save_knowledge("arquitetura", "descrição", "Sistema de gestão de vendas")
        k = db.get_knowledge(category="arquitetura")
        assert "gestão" in k[0]["value"]

    def test_empty_cycle_history(self, db):
        history = db.get_cycle_history()
        assert history == []

    def test_nonexistent_agent(self, db):
        agent = db.get_agent_fitness("nao_existe")
        assert agent is None

    def test_update_fitness_nonexistent(self, db):
        # Should not crash
        db.update_agent_fitness("fantasma", 10, "success", "test")

    def test_large_json_in_checkpoint(self, db):
        cid = db.start_cycle()
        big_data = {"items": [f"item_{i}" for i in range(1000)]}
        cpid = db.save_checkpoint(cid, "exploration", progress=big_data)
        cp = db.get_last_checkpoint()
        progress = json.loads(cp["progress_json"])
        assert len(progress["items"]) == 1000

    def test_concurrent_cycles(self, db):
        c1 = db.start_cycle()
        c2 = db.start_cycle()
        # Both should be running
        current = db.get_current_cycle()
        assert current is not None
        db.end_cycle(c1)
        db.end_cycle(c2)
