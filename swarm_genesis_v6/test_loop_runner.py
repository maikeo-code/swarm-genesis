"""
SWARM GENESIS v7.0 — Testes do Loop Runner (CLI)
Testa os comandos CLI via subprocess para garantir que
a interface JSON funciona corretamente end-to-end.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

RUNNER = str(Path(__file__).parent / "loop_runner.py")
PYTHON = sys.executable


@pytest.fixture
def cli_env():
    """Cria ambiente temporario com banco limpo para testes CLI."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Copiar arquivos necessarios para o tmpdir
        src_dir = Path(__file__).parent
        for f in ["engine.py", "loop_runner.py"]:
            shutil.copy2(src_dir / f, Path(tmpdir) / f)
        # Copiar schema
        db_dir = Path(tmpdir) / "db"
        db_dir.mkdir()
        shutil.copy2(src_dir / "db" / "schema.sql", db_dir / "schema.sql")
        # Criar pastas necessarias
        (Path(tmpdir) / "docs").mkdir()
        (Path(tmpdir) / "exports").mkdir()
        (Path(tmpdir) / "logs").mkdir()

        runner = str(Path(tmpdir) / "loop_runner.py")
        yield runner, tmpdir


def run_cmd(runner, command, data=None):
    """Executa um comando CLI e retorna o JSON parsed."""
    args = [PYTHON, runner, command]
    if data:
        args.append(json.dumps(data, ensure_ascii=False))
    result = subprocess.run(args, capture_output=True, text=True, timeout=30)
    if result.returncode != 0 and result.stderr:
        print(f"STDERR: {result.stderr}")
    try:
        return json.loads(result.stdout.strip().split("\n")[0])
    except (json.JSONDecodeError, IndexError):
        return {"raw_output": result.stdout, "stderr": result.stderr,
                "returncode": result.returncode}


class TestCLICycles:
    def test_start_and_end_cycle(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "start-cycle")
        assert "cycle_id" in r
        cid = r["cycle_id"]
        r = run_cmd(runner, "end-cycle", {"cycle_id": cid, "summary": "OK", "score_global": 50})
        assert r["ok"] is True

    def test_status(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "status")
        assert "stats" in r


class TestCLIFeedbacks:
    def test_register_and_get(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "register-feedback", {
            "source": "test", "topic": "cli", "question": "Q?", "answer": "A"
        })
        assert "feedback_id" in r
        fid = r["feedback_id"]
        r = run_cmd(runner, "get-feedback", {"feedback_id": fid})
        assert r["topic"] == "cli"


class TestCLISucessosFalhas:
    def test_success_flow(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "register-feedback", {
            "source": "t", "topic": "t", "question": "q", "answer": "a"
        })
        fid = r["feedback_id"]
        r = run_cmd(runner, "register-success", {
            "feedback_id": fid, "topic": "t", "insight": "Funciona"
        })
        assert "success_id" in r

    def test_failure_and_resolve(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "register-feedback", {
            "source": "t", "topic": "t", "question": "q", "answer": "a"
        })
        fid = r["feedback_id"]
        r = run_cmd(runner, "register-failure", {
            "feedback_id": fid, "topic": "t", "what_failed": "Bug X"
        })
        fail_id = r["failure_id"]
        r = run_cmd(runner, "mark-resolved", {
            "failure_id": fail_id, "fix": "Corrigido"
        })
        assert r["ok"] is True


class TestCLIRules:
    def test_create_and_deprecate(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "create-rule", {"rule_text": "Testar sempre"})
        rid = r["rule_id"]
        r = run_cmd(runner, "update-rule", {"rule_id": rid, "succeeded": True})
        assert r["ok"] is True
        r = run_cmd(runner, "deprecate-rule", {"rule_id": rid})
        assert r["ok"] is True


class TestCLIAgents:
    def test_register_and_retire(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "register-agent", {
            "name": "test-bot", "role": "Tester"
        })
        assert "agent_id" in r
        r = run_cmd(runner, "get-agent", {"agent_name": "test-bot"})
        assert r["name"] == "test-bot"
        r = run_cmd(runner, "update-fitness", {
            "agent_name": "test-bot", "delta": 5.0,
            "outcome": "success", "action": "test"
        })
        assert r["ok"] is True
        r = run_cmd(runner, "retire-agent", {"agent_name": "test-bot"})
        assert r["status"] == "RETIRED"


class TestCLIDebates:
    def test_debate_flow(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "open-debate", {
            "topic": "Tema X", "proposal": "Proposta Y",
            "proposed_by": "curiosa"
        })
        did = r["debate_id"]
        r = run_cmd(runner, "vote-debate", {
            "debate_id": did, "agent_name": "critic",
            "vote": "for", "argument": "Concordo"
        })
        assert r["ok"] is True
        r = run_cmd(runner, "close-debate", {
            "debate_id": did, "verdict": "Aprovado"
        })
        assert r["ok"] is True


class TestCLIExperiments:
    def test_experiment_flow(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "create-experiment", {
            "title": "Exp 1", "hypothesis": "Se X entao Y"
        })
        eid = r["experiment_id"]
        r = run_cmd(runner, "close-experiment", {
            "experiment_id": eid, "status": "CONFIRMED",
            "conclusion": "Validado"
        })
        assert r["ok"] is True


class TestCLIHIP:
    def test_human_question_flow(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "save-human-question", {
            "question": "Framework?", "level": "IMPORTANTE"
        })
        qid = r["question_id"]
        r = run_cmd(runner, "get-human-questions")
        assert len(r["IMPORTANTE"]) == 1
        r = run_cmd(runner, "answer-human-question", {
            "question_id": qid, "answer": "FastAPI"
        })
        assert r["ok"] is True

    def test_preferences(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "save-preference", {
            "category": "perfil", "key": "nivel", "value": "iniciante"
        })
        assert r["ok"] is True


class TestCLIDNA:
    def test_get_dna(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "get-dna")
        assert isinstance(r, list)
        assert len(r) >= 10


class TestCLIMemory:
    def test_episodes(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "save-episode", {
            "agent_name": "curiosa", "action": "explore"
        })
        assert "episode_id" in r
        r = run_cmd(runner, "get-episodes")
        assert isinstance(r, list)

    def test_knowledge(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "save-knowledge", {
            "category": "arch", "key": "db", "value": "PostgreSQL"
        })
        assert r["ok"] is True
        r = run_cmd(runner, "get-knowledge")
        assert isinstance(r, list)

    def test_patterns(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "save-pattern", {
            "pattern_type": "bug", "description": "Timeout Redis"
        })
        assert "pattern_id" in r
        r = run_cmd(runner, "get-patterns")
        assert isinstance(r, list)


class TestCLIAreaScores:
    def test_area_scores(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "start-cycle")
        cid = r["cycle_id"]
        r = run_cmd(runner, "save-area-score", {
            "cycle_id": cid, "area_name": "auth", "score": 45.0
        })
        assert r["ok"] is True
        r = run_cmd(runner, "get-area-scores")
        assert isinstance(r, list)


class TestCLICheckpoints:
    def test_checkpoint_flow(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "start-cycle")
        cid = r["cycle_id"]
        r = run_cmd(runner, "save-checkpoint", {
            "cycle_id": cid, "phase": "exploration"
        })
        assert "checkpoint_id" in r
        cpid = r["checkpoint_id"]
        r = run_cmd(runner, "get-checkpoint")
        assert r["phase"] == "exploration"
        r = run_cmd(runner, "resume-checkpoint", {"checkpoint_id": cpid})
        assert r["ok"] is True


class TestCLICodeChanges:
    def test_change_flow(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "start-cycle")
        r = run_cmd(runner, "register-change", {
            "file_path": "test.py", "change_type": "modify"
        })
        assert "change_id" in r
        chid = r["change_id"]
        r = run_cmd(runner, "mark-change-tested", {
            "change_id": chid, "test_passed": True
        })
        assert r["ok"] is True

    def test_rollback(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "register-change", {
            "file_path": "bad.py", "change_type": "edit"
        })
        chid = r["change_id"]
        r = run_cmd(runner, "rollback-change", {"change_id": chid})
        assert r["ok"] is True


class TestCLIActionLog:
    def test_log_action(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "log-action", {
            "action_type": "read_file", "target": "engine.py"
        })
        assert "log_id" in r
        r = run_cmd(runner, "get-action-log")
        assert isinstance(r, list)

    def test_token_usage(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "get-token-usage")
        assert "total_tokens" in r


class TestCLIContextAndExport:
    def test_get_context(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "get-context")
        assert "stats" in r

    def test_export(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "export")
        assert "exported_to" in r


class TestCLIHelp:
    def test_help(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "help")
        assert "commands" in r
        assert r["total_commands"] >= 45

    def test_help_specific(self, cli_env):
        runner, _ = cli_env
        r = run_cmd(runner, "help", {"command": "start-cycle"})
        assert "description" in r


class TestCLIValidation:
    def test_missing_required_field(self, cli_env):
        runner, _ = cli_env
        result = subprocess.run(
            [PYTHON, runner, "register-feedback", "{}"],
            capture_output=True, text=True, timeout=10
        )
        assert result.returncode != 0
        r = json.loads(result.stdout.strip())
        assert "error" in r

    def test_invalid_json(self, cli_env):
        runner, _ = cli_env
        result = subprocess.run(
            [PYTHON, runner, "register-feedback", "not-json"],
            capture_output=True, text=True, timeout=10
        )
        assert result.returncode != 0

    def test_unknown_command(self, cli_env):
        runner, _ = cli_env
        result = subprocess.run(
            [PYTHON, runner, "nao-existe"],
            capture_output=True, text=True, timeout=10
        )
        assert result.returncode != 0
