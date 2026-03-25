# SWARM GENESIS v7.0

Sistema autonomo de auto-aprendizado com IA para qualquer projeto de software.

Instale em qualquer projeto. O sistema analisa o codigo, encontra problemas, corrige bugs, aprende com cada acao, e evolui sozinho — tudo automaticamente.

## Instalacao (1 comando)

```bash
python swarm_genesis_v6/instalar.py /caminho/do/seu/projeto
```

Com inteligencia competitiva (EKAS):
```bash
python swarm_genesis_v6/instalar.py /caminho/do/seu/projeto --with-ekas
```

## O que ele faz?

### Ciclo de Aprendizado (autonomo)
1. **Exploracao** — Le o codigo, forma hipoteses, gera perguntas
2. **Validacao** — Responde e confronta as respostas (debate entre agentes)
3. **Correcao** — Edita codigo com backup automatico + rollback se falhar
4. **Sintese** — Gera regras aprendidas e padroes (a cada 5 ciclos)
5. **Evolucao** — Melhora agentes, cria novos, planeja (a cada 5-10 ciclos)

### 24 Agentes Especializados
- **Learning** (4): curiosa, respondedora, confrontadora, analista
- **Development** (9): orchestrator, critic, developer, tester, researcher, documenter, founder, api-specialist, security-agent
- **Evolution** (7): meta-agente, criador, mediador, cientista, destilador, interrogador-hip, orquestrador-v5
- **Intelligence** (4): scout, analyst-external, competitor-tracker, strategist

### Memoria em 3 Camadas
- **Episodica** — o que aconteceu (acoes e resultados)
- **Semantica** — o que sabe (fatos sobre o projeto)
- **Padroes** — o que se repete (bugs recorrentes, solucoes)

### 56 Comandos CLI
```bash
python _auto_learning/loop_runner.py help
```

## Requisitos
- Python 3.8+
- SQLite (incluido no Python)
- Git (recomendado)

## Testes
```bash
cd swarm_genesis_v6
python -m pytest -q    # 154 testes
```

## Desinstalacao
```bash
python _auto_learning/desinstalar.py
```
Exporta todos os dados antes de remover. Nada se perde.

## Licenca
MIT
