# SWARM GENESIS v7.0 — Kit de Auto-Aprendizado para IA

Sistema autonomo de auto-aprendizado que se instala em qualquer projeto.
Analisa codigo, encontra problemas, corrige bugs, aprende com cada acao, e evolui sozinho.

## Estrutura

```
ia-autoaprendizado-imp/
├── swarm_genesis_v6/           ← Kit fonte (template para instalar em projetos)
│   ├── engine.py (1165L)       Motor principal — SwarmDB, 18 tabelas SQLite
│   ├── loop_runner.py (1004L)  CLI com 56 comandos
│   ├── instalar.py (~510L)     Instalador (9 etapas + validacao)
│   ├── desinstalar.py (191L)   Desinstalador com export
│   ├── db/schema.sql           Schema v7
│   ├── templates/agents/ (20)  Prompts dos agentes
│   ├── ekas/                   EKAS — inteligencia competitiva externa
│   ├── test_engine.py (49)     Testes do engine
│   ├── test_loop_runner.py (28) Testes do CLI
│   ├── test_instalar.py (23)   Testes do instalador
│   └── ekas/test_*.py (54)     Testes do EKAS
│
├── _auto_learning/             ← Instalacao ativa (auto-analise)
│   ├── engine.py, loop_runner.py, agents/, db/, ekas/
│   ├── INSTRUCOES_IA.md        Protocolo completo de operacao
│   └── ATIVAR.md               Prompt para iniciar o loop
│
└── CLAUDE.md                   ← Este arquivo
```

## Como usar

### Instalar em outro projeto
```bash
cd swarm_genesis_v6
python instalar.py C:\caminho\do\projeto --with-ekas
```

### Rodar testes (154 total)
```bash
cd swarm_genesis_v6
python -m pytest test_engine.py test_loop_runner.py test_instalar.py ekas/test_ekas_engine.py ekas/test_ekas_integration.py -q
```

### Comandos do sistema instalado
```bash
python _auto_learning/loop_runner.py status
python _auto_learning/loop_runner.py report
python _auto_learning/loop_runner.py help
```

## Stack
- Python 3.8+ (sem dependencias externas para o core)
- SQLite (WAL mode, foreign keys)
- pytest (para testes)
- Anthropic API (opcional, apenas para EKAS pipeline)

---

## SWARM GENESIS v7.0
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
