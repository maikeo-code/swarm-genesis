# Changelog — SWARM GENESIS

## v7.0 (2026-03-25)
### Added
- Metacognicao avancada: ciclo mental obrigatorio antes de cada acao
- Auto-modificacao: sistema pode reescrever seus proprios prompts e instrucoes
- 56 comandos CLI (6 novos sobre v6)
- Raciocinio em cadeia (5 por ques)
- Aprendizado por analogia
- Planejamento estrategico (a cada 10 ciclos)
- Criatividade direcionada (4 tecnicas de brainstorm)
- Validacao pos-instalacao (10+ checks de integridade)
- EKAS integrado no instalador (--with-ekas)
- Hooks Claude Code (protecao de .env/.db + status na sessao)
- 134 testes automatizados (engine + CLI + instalador + EKAS)
- 4 prompts de agentes criados (mediador, cientista, destilador, orquestrador-v5)

### Fixed
- session-start.sh usando API obsoleta (db.conn → db.get_last_checkpoint)
- get_action_log sem filtro action_type
- Versao inconsistente v6/v7 em todos os arquivos

## v6.0 (2026-03-21)
### Added
- Checkpoints de sessao (save/get/resume)
- Rastreamento de alteracoes de codigo (backup + rollback)
- Log de acoes completo com contagem de tokens
- Constituicao ampliada (10 regras imutaveis)
- 3 novas tabelas: session_checkpoints, code_changes, action_log
- Instalador com validacao de ambiente
- Desinstalador com export antes de remover
- .gitignore automatico

## v5.0
### Added
- Memoria em 3 camadas (episodica, semantica, padroes)
- Modulo HIP (perguntas ao humano)
- DNA do sistema (regras constitucionais)
- Debates / parlamento de agentes
- Experimentos controlados
- Scores por area
- 20 agentes fundadores
- 15 tabelas SQLite

## v4.0
- Fusao Auto-Learning + SWARM v3.1

## v3.1 (HIP)
- Modulo de perguntas ao humano

## v3.0 (Genesis)
- Parlamento de agentes
- Sistema de fitness

## v1-v2
- Aprendizado basico com feedbacks e regras
