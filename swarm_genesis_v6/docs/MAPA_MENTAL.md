# MAPA MENTAL — SWARM GENESIS v7.0
> Gerado pelo Destilador no Ciclo 5 (Sintese)
> Ultima atualizacao: 2026-03-25

## ARQUITETURA

```
swarm_genesis_v6/
├── engine.py (1165L)          ← Motor principal — SwarmDB com 18 tabelas
├── loop_runner.py (1004L)     ← CLI com 56 comandos — interface humano/IA
├── instalar.py (~510L)        ← Instalador com 8 etapas + validacao pos-install
├── desinstalar.py (191L)      ← Desinstalador com export antes de remover
├── db/
│   ├── schema.sql (502L)      ← Schema v7 — 18 tabelas, 20 agentes, 10 DNA
│   └── learning.db            ← Banco SQLite principal (WAL mode)
├── templates/agents/ (20 .md) ← Prompts dos agentes fundadores
├── ekas/                      ← EKAS v1.0 — Inteligencia Externa
│   ├── ekas_engine.py (1757L) ← Motor EKAS — projetos, fontes, concorrentes
│   ├── ekas_runner.py (1092L) ← CLI EKAS com 40+ comandos
│   ├── db/schema.sql (373L)   ← Schema EKAS separado
│   ├── collectors/ (5)        ← web, docs, github, manual, youtube
│   ├── processors/            ← pipeline, report_generator
│   └── intelligence/          ← query_engine
├── .claude/hooks/             ← Hooks Claude Code (protecao + status)
├── test_engine.py (42 testes)
├── test_loop_runner.py (28 testes)
├── test_instalar.py (23 testes)
└── ekas/test_ekas_engine.py (41 testes)
```

Total: ~6600 linhas Python/SQL | 134 testes | 24 agentes

## MEMORIA DE 3 CAMADAS
- **Episodica**: o que aconteceu (acoes + resultados por ciclo)
- **Semantica**: fatos sobre o projeto (upsert por category+key)
- **Padroes**: bugs/sucessos recorrentes (dedup com incremento)

## FLUXO DE DADOS
```
Humano → loop_runner.py (CLI) → engine.py (SwarmDB) → learning.db (SQLite)
                                      ↕
                              session_checkpoints ← retomada de sessao
                              code_changes ← backup/rollback
                              action_log ← auditoria + tokens
```

## REGRAS APRENDIDAS (4 ativas)
1. Ao mudar API, verificar TODOS consumidores (conf: 0.85)
2. INSERT OR IGNORE falha silenciosamente com CHECK constraint (conf: 0.80)
3. Nova versao = atualizar TODOS os arquivos com referencia (conf: 0.90)
4. Criar testes ANTES de mudar modulos core (conf: 0.75)

## PADROES DETECTADOS (3 ativos)
1. **bug**: Camadas desalinhadas (hooks/CLI vs engine) — fix: verificar consumidores
2. **bug**: INSERT OR IGNORE silencioso com CHECK — fix: validar inputs
3. **bug**: Agentes sem prompt .md — fix: validacao pos-install

## PONTOS FORTES
- Engine robusto com dedup, upsert, auto-deprecate
- CLI completo (56 comandos) com validacao de inputs
- Instalador funciona em Windows/Linux/Mac
- EKAS completo para inteligencia competitiva
- 134 testes com 100% pass rate

## DIVIDA TECNICA
- EKAS nao e instalado junto (ekas/ nao copiado no instalar.py)
- Nenhum CI/CD pipeline
- Hooks session-start.sh assume bash (nao funciona em PowerShell nativo)
- Pasta ainda se chama "swarm_genesis_v6" mas conteudo e v7

## SCORE GLOBAL: 86/100

| Area | Score | Status |
|------|-------|--------|
| testes | 95 | Excelente |
| consistencia_versao | 95 | Excelente |
| engine | 82 | Bom |
| loop_runner | 82 | Bom |
| ekas | 82 | Bom |
| instalador | 82 | Bom |
| hooks | 80 | Bom |
| documentacao | 75 | Bom |
| agentes | 72 | Aceitavel |
