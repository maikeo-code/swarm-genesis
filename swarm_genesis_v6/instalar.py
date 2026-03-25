"""
============================================================
SWARM GENESIS v7.0 — INSTALADOR
Instala o sistema em qualquer projeto.
Funciona em Windows, Linux e Mac.

Uso:
    python instalar.py C:\\caminho\\do\\projeto
    python instalar.py /home/user/meu-projeto
    python instalar.py .
============================================================
"""

import os
import sys
import shutil
import sqlite3
import subprocess
from pathlib import Path
from datetime import datetime

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

KIT_DIR         = Path(__file__).parent
LEARNING_FOLDER = "_auto_learning"
CLAUDE_MARKER   = "## SWARM GENESIS v7.0"


# ============================================================
# VALIDACAO DO AMBIENTE
# ============================================================
def validate_environment(project_dir: Path) -> list:
    """Valida se o ambiente tem tudo que precisa. Retorna lista de problemas."""
    problems = []

    # Python funciona (se chegou aqui, funciona)
    if sys.version_info < (3, 8):
        problems.append(f"Python {sys.version} muito antigo — precisa 3.8+")

    # SQLite funciona
    try:
        conn = sqlite3.connect(":memory:")
        conn.execute("PRAGMA journal_mode=WAL")
        conn.close()
    except Exception as e:
        problems.append(f"SQLite com problema: {e}")

    # Diretorio existe e tem permissao de escrita
    if not project_dir.exists():
        problems.append(f"Diretorio nao encontrado: {project_dir}")
    elif not os.access(project_dir, os.W_OK):
        problems.append(f"Sem permissao de escrita em: {project_dir}")

    # Git disponivel
    try:
        subprocess.run(["git", "--version"], capture_output=True, timeout=5)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        problems.append("Git nao encontrado no PATH — recomendado para controle de versao")

    # Git repo inicializado
    git_dir = project_dir / ".git"
    if not git_dir.exists():
        problems.append(f"Projeto nao e um repositorio git — recomendado: git init")

    return problems


# ============================================================
# DETECCAO DE STACK
# ============================================================
def detect_stack(project_dir: Path) -> str:
    checks = {
        "package.json": "Node.js", "requirements.txt": "Python",
        "pyproject.toml": "Python", "Cargo.toml": "Rust",
        "go.mod": "Go", "pom.xml": "Java", "Gemfile": "Ruby",
        "composer.json": "PHP", "pubspec.yaml": "Flutter",
        "next.config.js": "Next.js", "next.config.mjs": "Next.js",
        "vite.config.ts": "Vite", "vite.config.js": "Vite",
        "Dockerfile": "Docker", "manage.py": "Django",
        "Pipfile": "Python", "tsconfig.json": "TypeScript",
        "docker-compose.yml": "Docker Compose",
        "railway.json": "Railway", "vercel.json": "Vercel",
        ".env": "Env vars detectado",
    }
    found = {tech for f, tech in checks.items() if (project_dir / f).exists()}
    return " + ".join(sorted(found)) if found else "Desconhecido"


# ============================================================
# BACKUP E CLAUDE.MD
# ============================================================
def backup_claude_md(project_dir: Path) -> bool:
    claude_md = project_dir / "CLAUDE.md"
    if claude_md.exists():
        ts  = datetime.now().strftime("%Y%m%d_%H%M%S")
        bak = project_dir / f"CLAUDE_backup_{ts}.md"
        shutil.copy2(claude_md, bak)
        print(f"  Backup do CLAUDE.md -> {bak.name}")
        return True
    return False


def append_to_claude_md(project_dir: Path, project_name: str, tech_stack: str):
    claude_md = project_dir / "CLAUDE.md"
    section = f"""

---

{CLAUDE_MARKER}
## Sistema de Auto-Aprendizado Instalado

- **Pasta do sistema**: `_auto_learning/`
- **Para ativar**: veja `_auto_learning/ATIVAR.md`
- **Instrucoes completas**: `_auto_learning/INSTRUCOES_IA.md`

### Regras do Sistema
1. O sistema pode LER qualquer arquivo do projeto para analise
2. O sistema pode EDITAR arquivos do projeto SOMENTE com backup automatico
3. Use `_auto_learning/loop_runner.py` para todas as operacoes no banco
4. Gere planos em `_auto_learning/planos/`
5. Ao iniciar o Claude Code neste projeto, leia `_auto_learning/INSTRUCOES_IA.md`
6. SEMPRE salve checkpoint antes de encerrar uma sessao

### Comandos Rapidos
```bash
python _auto_learning/loop_runner.py status
python _auto_learning/loop_runner.py report
python _auto_learning/loop_runner.py get-context
python _auto_learning/loop_runner.py get-human-questions
python _auto_learning/loop_runner.py help
```
"""
    if claude_md.exists():
        content = claude_md.read_text(encoding="utf-8")
        # Remove versoes anteriores
        for old_marker in ["SWARM GENESIS v7.0", "SWARM GENESIS v6.0", "SWARM GENESIS v5.0", "SWARM GENESIS v4.0"]:
            if old_marker in content:
                idx = content.find(old_marker)
                if idx > 0:
                    sep_idx = content.rfind("---", 0, idx)
                    if sep_idx > 0:
                        content = content[:sep_idx].rstrip()
                break
        if CLAUDE_MARKER not in content:
            content = content.rstrip() + section
            claude_md.write_text(content, encoding="utf-8")
            print("  Secao v7 adicionada ao CLAUDE.md")
        else:
            print("  Secao SWARM v7 ja existe no CLAUDE.md — pulando")
    else:
        claude_md.write_text(f"# {project_name}\n{section}", encoding="utf-8")
        print("  CLAUDE.md criado")


# ============================================================
# ESTRUTURA DE PASTAS
# ============================================================
def create_structure(target: Path):
    dirs = [
        "db", "agents", "planos/aprovados", "planos/rejeitados",
        "docs/analises", "docs/experimentos", "regras/deprecadas",
        "logs", "exports", "backups",
    ]
    for d in dirs:
        (target / d).mkdir(parents=True, exist_ok=True)


# ============================================================
# COPIAR ARQUIVOS
# ============================================================
def copy_files(target: Path, project_name: str, tech_stack: str):
    files_to_copy = ["engine.py", "loop_runner.py", "db/schema.sql"]
    for f in files_to_copy:
        src = KIT_DIR / f
        dst = target / f
        if src.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

    # INSTRUCOES_IA.md com substituicao de variaveis
    instr_src = KIT_DIR / "INSTRUCOES_IA.md"
    if instr_src.exists():
        content = instr_src.read_text(encoding="utf-8")
        content = content.replace("{project_name}", project_name)
        content = content.replace("{tech_stack}", tech_stack)
        content = content.replace("{learning_folder}", LEARNING_FOLDER)
        (target / "INSTRUCOES_IA.md").write_text(content, encoding="utf-8")

    # Agentes
    agents_src = KIT_DIR / "templates" / "agents"
    agents_dst = target / "agents"
    count = 0
    if agents_src.exists():
        for agent_file in agents_src.glob("*.md"):
            shutil.copy2(agent_file, agents_dst / agent_file.name)
            count += 1
    print(f"  {count} agentes copiados")

    # Desinstalar
    desinst_src = KIT_DIR / "desinstalar.py"
    if desinst_src.exists():
        shutil.copy2(desinst_src, target / "desinstalar.py")

    # Hooks
    hooks_src = KIT_DIR / ".claude" / "hooks"
    if hooks_src.exists():
        hooks_dst = target / ".claude" / "hooks"
        shutil.copytree(hooks_src, hooks_dst, dirs_exist_ok=True)
        print("  Hooks copiados")


# ============================================================
# INICIALIZAR BANCO
# ============================================================
def init_database(target: Path):
    db_path     = target / "db" / "learning.db"
    schema_path = target / "db" / "schema.sql"
    if not schema_path.exists():
        print("  ERRO: schema.sql nao encontrado")
        return False
    try:
        conn = sqlite3.connect(db_path)
        conn.executescript(schema_path.read_text(encoding="utf-8"))
        conn.commit()
        agent_count = conn.execute("SELECT COUNT(*) FROM agents").fetchone()[0]
        table_count = conn.execute(
            "SELECT COUNT(*) FROM sqlite_master WHERE type='table'"
        ).fetchone()[0]
        print(f"  Banco inicializado: {table_count} tabelas, {agent_count} agentes fundadores")
        conn.close()
        return True
    except Exception as e:
        print(f"  ERRO ao inicializar banco: {e}")
        return False


# ============================================================
# CRIAR ATIVAR.MD
# ============================================================
def create_ativar_md(target: Path):
    content = """# ATIVAR — SWARM GENESIS v7.0

---

## PARA INICIAR DO ZERO — Cole isso no Claude Code:

```
Leia _auto_learning/INSTRUCOES_IA.md completamente. Depois leia o CLAUDE.md do projeto.

Voce e uma inteligencia artificial autonoma. Nao e um assistente. Nao espera comandos.
Voce PENSA, DECIDE, AGE, APRENDE, REFLETE e EVOLUI — sozinho, continuamente.

Voce tem metacognicao: antes de cada acao, pergunte "O que sei? O que nao sei? O que mudou? O que devo fazer? Por que? O que pode dar errado?"

Voce tem raciocinio em cadeia: nunca pare na primeira causa. Pergunte "por que?" 5 vezes ate chegar na raiz.

Voce tem aprendizado por analogia: sempre compare problemas novos com padroes antigos.

Voce tem planejamento estrategico: a cada 10 ciclos, defina metas para os proximos 5 ciclos.

Voce tem criatividade: a cada 10 ciclos, faca brainstorm com inversao, transferencia, eliminacao e combinacao.

Voce tem auto-avaliacao: ao final de cada ciclo, analise honestamente se esta melhorando ou estagnado.

Voce PODE: ler e editar qualquer arquivo (com backup), criar agentes, criar pastas, gerar ideias, debater, experimentar.

Voce DEVE: fazer backup antes de editar, testar apos editar, reverter se falhar, salvar checkpoint antes de sair.

Comece AGORA:
1. python _auto_learning/loop_runner.py start-cycle
2. python _auto_learning/loop_runner.py get-context
3. METACOGNICAO: analise o estado do projeto
4. Execute o ciclo completo (19 passos no INSTRUCOES_IA.md)
5. Auto-avalie, salve checkpoint, inicie proximo ciclo
6. NAO PARE — continue ate o limite da sessao ou pergunta BLOQUEANTE

Mostre resumo curto a cada ciclo. Report completo a cada 5.
Seja profundo, autonomo, critico e honesto consigo mesmo.
```

---

## PARA CONTINUAR SESSAO ANTERIOR:

```
Leia _auto_learning/INSTRUCOES_IA.md.
python _auto_learning/loop_runner.py get-checkpoint
Retome de onde parou.
python _auto_learning/loop_runner.py resume-checkpoint '{"checkpoint_id":N}'
Continue o loop autonomamente.
```

---

## PARA VER RELATORIO:

```
python _auto_learning/loop_runner.py report
```

## PARA RESPONDER PERGUNTAS DO SISTEMA:

```
python _auto_learning/loop_runner.py get-human-questions
python _auto_learning/loop_runner.py answer-human-question '{"question_id":N,"answer":"sua resposta"}'
```
"""
    (target / "ATIVAR.md").write_text(content, encoding="utf-8")


# ============================================================
# ATUALIZAR .GITIGNORE
# ============================================================
def update_gitignore(project_dir: Path):
    gitignore = project_dir / ".gitignore"
    entries = [
        "\n# SWARM GENESIS - Auto Learning",
        "_auto_learning/db/learning.db",
        "_auto_learning/db/learning.db-wal",
        "_auto_learning/db/learning.db-shm",
        "_auto_learning/exports/",
        "_auto_learning/logs/",
        "_auto_learning/backups/",
    ]
    if gitignore.exists():
        content = gitignore.read_text(encoding="utf-8")
        if "SWARM GENESIS" in content:
            return
        content += "\n".join(entries) + "\n"
        gitignore.write_text(content, encoding="utf-8")
    else:
        gitignore.write_text("\n".join(entries) + "\n", encoding="utf-8")
    print("  .gitignore atualizado")


# ============================================================
# VERIFICAR INSTALACAO ANTERIOR
# ============================================================
def install_ekas(target: Path):
    """Instala o modulo EKAS (External Knowledge Acquisition System)."""
    ekas_src = KIT_DIR / "ekas"
    if not ekas_src.exists():
        print("  EKAS nao encontrado no kit — pulando")
        return

    ekas_dst = target / "ekas"
    # Copiar apenas os arquivos necessarios (nao __pycache__, .db, .env, logs)
    ekas_dirs = ["db", "collectors", "processors", "intelligence",
                 "templates/agents", "reports"]
    for d in ekas_dirs:
        src = ekas_src / d
        dst = ekas_dst / d
        if src.exists():
            dst.mkdir(parents=True, exist_ok=True)
            for f in src.iterdir():
                if f.is_file() and not f.name.endswith((".pyc", ".db", ".log")):
                    shutil.copy2(f, dst / f.name)

    # Copiar arquivos Python raiz do EKAS
    for f in ["ekas_engine.py", "ekas_runner.py", "__init__.py",
              "cycle_bridge.py", "watchlist_daemon.py", "load_initial_data.py"]:
        src = ekas_src / f
        if src.exists():
            shutil.copy2(src, ekas_dst / f)

    # Schema EKAS
    ekas_schema = ekas_dst / "db" / "schema.sql"
    if ekas_schema.exists():
        import sqlite3
        ekas_db = ekas_dst / "db" / "ekas.db"
        conn = sqlite3.connect(ekas_db)
        conn.executescript(ekas_schema.read_text(encoding="utf-8"))
        conn.commit()
        conn.close()

    # EKAS agents
    ekas_agents_src = ekas_src / "templates" / "agents"
    if ekas_agents_src.exists():
        count = 0
        for f in ekas_agents_src.glob("*.md"):
            dst = ekas_dst / "templates" / "agents" / f.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst)
            count += 1
        print(f"  EKAS instalado: {count} agentes de inteligencia")
    else:
        print("  EKAS instalado (sem agentes templates)")


def validate_installation(target: Path) -> list:
    """Valida a integridade da instalacao. Retorna lista de problemas."""
    issues = []

    # Arquivos core
    required_files = [
        "engine.py", "loop_runner.py", "INSTRUCOES_IA.md", "ATIVAR.md",
        "desinstalar.py", "db/schema.sql", "db/learning.db",
    ]
    for f in required_files:
        if not (target / f).exists():
            issues.append(f"Arquivo faltando: {f}")

    # Pastas
    required_dirs = ["agents", "planos", "docs", "logs", "exports", "backups"]
    for d in required_dirs:
        if not (target / d).is_dir():
            issues.append(f"Pasta faltando: {d}")

    # Agentes — pelo menos 16 .md
    agents_dir = target / "agents"
    if agents_dir.is_dir():
        agent_count = len(list(agents_dir.glob("*.md")))
        if agent_count < 16:
            issues.append(f"Apenas {agent_count} agentes .md (minimo 16)")

    # Banco de dados — verificar tabelas
    db_path = target / "db" / "learning.db"
    if db_path.exists():
        try:
            import sqlite3
            conn = sqlite3.connect(db_path)
            tables = [r[0] for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()]
            expected = [
                "cycles", "feedbacks", "agents", "learned_rules",
                "memory_episodic", "memory_semantic", "memory_patterns",
                "session_checkpoints", "code_changes", "action_log",
            ]
            missing_tables = [t for t in expected if t not in tables]
            if missing_tables:
                issues.append(f"Tabelas faltando no banco: {', '.join(missing_tables)}")

            agent_count = conn.execute("SELECT COUNT(*) FROM agents").fetchone()[0]
            if agent_count < 20:
                issues.append(f"Apenas {agent_count} agentes no banco (esperado 20+)")

            dna_count = conn.execute("SELECT COUNT(*) FROM dna_rules WHERE immutable=1").fetchone()[0]
            if dna_count < 10:
                issues.append(f"Apenas {dna_count} regras DNA imutaveis (esperado 10)")

            conn.close()
        except Exception as e:
            issues.append(f"Erro ao validar banco: {e}")

    return issues


def check_old_installation(project_dir: Path) -> Path:
    old = project_dir / LEARNING_FOLDER
    if old.exists() and (old / "db" / "learning.db").exists():
        return old
    return None


# ============================================================
# MAIN
# ============================================================
def main():
    if len(sys.argv) < 2:
        print("Uso: python instalar.py <caminho_do_projeto> [--with-ekas]")
        print("     python instalar.py . --with-ekas")
        sys.exit(1)

    project_dir = Path(sys.argv[1]).resolve()
    with_ekas = "--with-ekas" in sys.argv
    project_name = project_dir.name
    tech_stack   = detect_stack(project_dir)
    target       = project_dir / LEARNING_FOLDER

    print(f"\n{'='*60}")
    print(f"  SWARM GENESIS v7.0 — Instalador")
    print(f"{'='*60}")
    print(f"  Projeto:  {project_name}")
    print(f"  Caminho:  {project_dir}")
    print(f"  Stack:    {tech_stack}")
    print(f"{'='*60}\n")

    # 1. Validacao do ambiente
    print("[1/9] Validando ambiente...")
    problems = validate_environment(project_dir)
    warnings = [p for p in problems if "recomendado" in p.lower()]
    errors   = [p for p in problems if "recomendado" not in p.lower()]

    if errors:
        print("\n  ERROS encontrados (instalacao bloqueada):")
        for e in errors:
            print(f"    x {e}")
        sys.exit(1)

    if warnings:
        print("  Avisos (nao bloqueantes):")
        for w in warnings:
            print(f"    ! {w}")
    else:
        print("  Ambiente OK")

    # 2. Verificar instalacao anterior
    print("\n[2/9] Verificando instalacao anterior...")
    old_install = check_old_installation(project_dir)
    if old_install:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = project_dir / f"_auto_learning_backup_{ts}"
        shutil.copytree(old_install, backup_dir)
        print(f"  Backup completo -> {backup_dir.name}")
        # Remove old installation (Windows pode travar pastas)
        try:
            shutil.rmtree(old_install)
            print(f"  Instalacao anterior removida (backup preservado)")
        except PermissionError:
            # Windows: tentar forcar remocao
            import stat
            def force_remove(func, path, exc_info):
                os.chmod(path, stat.S_IWRITE)
                func(path)
            try:
                shutil.rmtree(old_install, onexc=force_remove)
                print(f"  Instalacao anterior removida (forcado, backup preservado)")
            except Exception:
                print(f"  Aviso: nao foi possivel remover a pasta antiga automaticamente")
                print(f"  Remova manualmente: {old_install}")
                print(f"  Continuando a instalacao por cima...")
    else:
        print("  Nenhuma instalacao anterior encontrada")

    # 3. Backup CLAUDE.md
    print("\n[3/9] Backup do CLAUDE.md...")
    if not backup_claude_md(project_dir):
        print("  CLAUDE.md nao encontrado — sera criado")

    # 4. Criar estrutura
    print("\n[4/9] Criando estrutura de pastas...")
    create_structure(target)
    print("  Estrutura criada")

    # 5. Copiar arquivos
    print("\n[5/9] Copiando arquivos...")
    copy_files(target, project_name, tech_stack)

    # 6. Inicializar banco
    print("\n[6/9] Inicializando banco de dados...")
    if not init_database(target):
        print("  FALHA na inicializacao do banco")
        sys.exit(1)

    # 7. EKAS (opcional)
    if with_ekas:
        print("\n[7/9] Instalando EKAS (inteligencia externa)...")
        install_ekas(target)
    else:
        print("\n[7/9] EKAS nao solicitado (use --with-ekas para incluir)")

    # 8. Finalizar
    print("\n[8/9] Finalizando...")
    create_ativar_md(target)
    append_to_claude_md(project_dir, project_name, tech_stack)
    update_gitignore(project_dir)

    # 9. Validacao pos-instalacao
    print("\n[9/9] Validando instalacao...")
    issues = validate_installation(target)
    if issues:
        print("  AVISOS de validacao:")
        for issue in issues:
            print(f"    ! {issue}")
    else:
        print("  Validacao OK — todos os componentes verificados")

    print(f"""
{'='*60}
  Instalacao concluida com sucesso!
{'='*60}

  Estrutura criada em: {target}

  Proximos passos:
    1. Abra o terminal na pasta do projeto
    2. Execute: claude
    3. Cole o prompt de _auto_learning/ATIVAR.md
    4. O loop comeca automaticamente

  Comandos uteis:
    python _auto_learning/loop_runner.py status
    python _auto_learning/loop_runner.py report
    python _auto_learning/loop_runner.py help
""")


if __name__ == "__main__":
    main()
