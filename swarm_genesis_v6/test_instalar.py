"""
SWARM GENESIS v7.0 — Testes do Instalador
Testa: deteccao de stack, validacao de ambiente, validacao pos-install,
backup de CLAUDE.md, estrutura de pastas, instalacao completa.
"""

import os
import sys
import shutil
import sqlite3
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from instalar import (
    validate_environment, detect_stack, backup_claude_md,
    create_structure, copy_files, init_database, update_gitignore,
    validate_installation, LEARNING_FOLDER,
)


@pytest.fixture
def project_dir():
    """Cria diretorio de projeto temporario."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def installed_project(project_dir):
    """Cria projeto com instalacao completa para testes de validacao."""
    target = project_dir / LEARNING_FOLDER
    create_structure(target)
    copy_files(target, "test-project", "Python")
    init_database(target)
    return target


class TestValidateEnvironment:
    def test_valid_environment(self, project_dir):
        # Criar .git para evitar warning
        (project_dir / ".git").mkdir()
        problems = validate_environment(project_dir)
        errors = [p for p in problems if "recomendado" not in p.lower()]
        assert len(errors) == 0

    def test_nonexistent_dir(self):
        problems = validate_environment(Path("/nao_existe_xyz_123"))
        assert any("nao encontrado" in p for p in problems)

    def test_no_git(self, project_dir):
        problems = validate_environment(project_dir)
        warnings = [p for p in problems if "recomendado" in p.lower()]
        assert any("git" in p.lower() for p in warnings)


class TestDetectStack:
    def test_python_project(self, project_dir):
        (project_dir / "requirements.txt").write_text("flask\n")
        stack = detect_stack(project_dir)
        assert "Python" in stack

    def test_node_project(self, project_dir):
        (project_dir / "package.json").write_text("{}\n")
        stack = detect_stack(project_dir)
        assert "Node.js" in stack

    def test_multi_stack(self, project_dir):
        (project_dir / "requirements.txt").write_text("django\n")
        (project_dir / "Dockerfile").write_text("FROM python:3.12\n")
        stack = detect_stack(project_dir)
        assert "Python" in stack
        assert "Docker" in stack

    def test_unknown_stack(self, project_dir):
        stack = detect_stack(project_dir)
        assert stack == "Desconhecido"


class TestBackupClaudeMd:
    def test_backup_existing(self, project_dir):
        claude_md = project_dir / "CLAUDE.md"
        claude_md.write_text("# Test Project\n")
        result = backup_claude_md(project_dir)
        assert result is True
        backups = list(project_dir.glob("CLAUDE_backup_*.md"))
        assert len(backups) == 1
        assert backups[0].read_text() == "# Test Project\n"

    def test_no_claude_md(self, project_dir):
        result = backup_claude_md(project_dir)
        assert result is False


class TestCreateStructure:
    def test_all_dirs_created(self, project_dir):
        target = project_dir / LEARNING_FOLDER
        create_structure(target)
        expected = ["db", "agents", "planos", "docs", "logs", "exports", "backups"]
        for d in expected:
            assert (target / d).is_dir(), f"Missing dir: {d}"

    def test_subdirs(self, project_dir):
        target = project_dir / LEARNING_FOLDER
        create_structure(target)
        assert (target / "planos" / "aprovados").is_dir()
        assert (target / "planos" / "rejeitados").is_dir()


class TestCopyFiles:
    def test_core_files_copied(self, project_dir):
        target = project_dir / LEARNING_FOLDER
        create_structure(target)
        copy_files(target, "test-proj", "Python + Docker")
        assert (target / "engine.py").exists()
        assert (target / "loop_runner.py").exists()
        assert (target / "db" / "schema.sql").exists()
        assert (target / "INSTRUCOES_IA.md").exists()

    def test_placeholders_replaced(self, project_dir):
        target = project_dir / LEARNING_FOLDER
        create_structure(target)
        copy_files(target, "MeuProjeto", "Python + FastAPI")
        content = (target / "INSTRUCOES_IA.md").read_text(encoding="utf-8")
        assert "MeuProjeto" in content
        assert "Python + FastAPI" in content
        assert "{project_name}" not in content
        assert "{tech_stack}" not in content

    def test_agents_copied(self, project_dir):
        target = project_dir / LEARNING_FOLDER
        create_structure(target)
        copy_files(target, "test", "Python")
        agent_files = list((target / "agents").glob("*.md"))
        assert len(agent_files) >= 16


class TestInitDatabase:
    def test_db_created(self, project_dir):
        target = project_dir / LEARNING_FOLDER
        create_structure(target)
        # Copy schema
        kit_dir = Path(__file__).parent
        shutil.copy2(kit_dir / "db" / "schema.sql",
                      target / "db" / "schema.sql")
        result = init_database(target)
        assert result is True
        assert (target / "db" / "learning.db").exists()

    def test_agents_registered(self, project_dir):
        target = project_dir / LEARNING_FOLDER
        create_structure(target)
        kit_dir = Path(__file__).parent
        shutil.copy2(kit_dir / "db" / "schema.sql",
                      target / "db" / "schema.sql")
        init_database(target)
        conn = sqlite3.connect(target / "db" / "learning.db")
        count = conn.execute("SELECT COUNT(*) FROM agents").fetchone()[0]
        conn.close()
        assert count >= 20


class TestUpdateGitignore:
    def test_creates_gitignore(self, project_dir):
        update_gitignore(project_dir)
        gi = project_dir / ".gitignore"
        assert gi.exists()
        content = gi.read_text()
        assert "SWARM GENESIS" in content
        assert "_auto_learning/db/learning.db" in content

    def test_appends_to_existing(self, project_dir):
        gi = project_dir / ".gitignore"
        gi.write_text("node_modules/\n.env\n")
        update_gitignore(project_dir)
        content = gi.read_text()
        assert "node_modules/" in content
        assert "SWARM GENESIS" in content

    def test_no_duplicate(self, project_dir):
        update_gitignore(project_dir)
        update_gitignore(project_dir)
        content = (project_dir / ".gitignore").read_text()
        assert content.count("SWARM GENESIS") == 1


class TestValidateInstallation:
    def test_valid_installation(self, installed_project):
        issues = validate_installation(installed_project)
        # ATIVAR.md not created by copy_files, so filter that
        real_issues = [i for i in issues if "ATIVAR.md" not in i]
        assert len(real_issues) == 0, f"Issues: {real_issues}"

    def test_missing_file(self, installed_project):
        (installed_project / "engine.py").unlink()
        issues = validate_installation(installed_project)
        assert any("engine.py" in i for i in issues)

    def test_missing_agents(self, installed_project):
        # Remove all agent files
        for f in (installed_project / "agents").glob("*.md"):
            f.unlink()
        issues = validate_installation(installed_project)
        assert any("agentes" in i.lower() for i in issues)

    def test_corrupt_db(self, project_dir):
        target = project_dir / LEARNING_FOLDER
        create_structure(target)
        kit_dir = Path(__file__).parent
        shutil.copy2(kit_dir / "db" / "schema.sql", target / "db" / "schema.sql")
        # Create a corrupt db file
        db_path = target / "db" / "learning.db"
        db_path.write_bytes(b"not a real database file")
        # Also need INSTRUCOES, engine, etc for the other checks
        for f in ["engine.py", "loop_runner.py", "desinstalar.py"]:
            (target / f).write_text("# placeholder")
        (target / "INSTRUCOES_IA.md").write_text("# placeholder")
        (target / "ATIVAR.md").write_text("# placeholder")
        issues = validate_installation(target)
        assert any("banco" in i.lower() or "erro" in i.lower() for i in issues)
