# SWARM GENESIS v7.0 — COMO USAR

## O que e isso?

Um sistema de auto-aprendizado que voce instala em qualquer projeto.
Ele analisa o codigo, encontra problemas, corrige bugs, aprende com cada acao,
e evolui sozinho — tudo automaticamente.

## Instalacao (1 comando)

```bash
python instalar.py C:\caminho\do\seu\projeto
```

Ou na pasta atual:
```bash
python instalar.py .
```

O instalador:
- Valida seu ambiente (Python, SQLite, Git)
- Detecta a stack do projeto automaticamente
- Cria a pasta `_auto_learning/` com tudo dentro
- Faz backup do CLAUDE.md existente (nunca perde nada)
- Inicializa o banco com 18 tabelas e 20 agentes
- Adiciona secao no CLAUDE.md do projeto
- Atualiza o .gitignore

## Ativacao

1. Abra o terminal na pasta do projeto
2. Execute `claude` (Claude Code)
3. Cole o conteudo de `_auto_learning/ATIVAR.md`
4. O loop comeca automaticamente

## O que ele faz?

### Ciclo de Aprendizado (5 fases)
1. **Exploracao** — Le o codigo, gera perguntas
2. **Validacao** — Responde e confronta as respostas
3. **Correcao** — Edita codigo com backup automatico (NOVO v6)
4. **Sintese** — Gera regras e padroes (a cada 5 ciclos)
5. **Evolucao** — Melhora agentes, cria novos (a cada 5 ciclos)

### 20 Agentes especializados
- 4 agentes de aprendizado (curiosa, respondedora, confrontadora, analista)
- 9 agentes de desenvolvimento (orchestrator, critic, developer, tester, etc)
- 7 agentes de evolucao (meta-agente, criador, mediador, etc)

### Memoria em 3 camadas
- **Episodica** — o que aconteceu (acoes e resultados)
- **Semantica** — o que sabe (fatos sobre o projeto)
- **Padroes** — o que se repete (bugs recorrentes, solucoes)

## Novidades da v7

| Feature | Descricao |
|---------|-----------|
| Metacognicao avancada | Ciclo mental obrigatorio antes de cada acao |
| Auto-modificacao | Sistema pode reescrever seus proprios prompts e instrucoes |
| 56 comandos CLI | 6 novos comandos sobre v6 |
| Raciocinio em cadeia | 5 por ques para chegar na raiz de cada problema |
| Aprendizado por analogia | Compara problemas novos com padroes antigos |
| Planejamento estrategico | A cada 10 ciclos, plano de 5 ciclos |
| Criatividade direcionada | Brainstorm com 4 tecnicas a cada 10 ciclos |

### Herdado da v6
| Correcao de codigo | Sistema pode editar arquivos (com backup + rollback) |
| Checkpoints | Salva estado para retomar sessao |
| Log de acoes | Registra tudo que o sistema faz |
| Controle de tokens | Rastreia uso de tokens por agente/ciclo |

## Comandos uteis

```bash
# Ver status atual
python _auto_learning/loop_runner.py status

# Gerar relatorio completo
python _auto_learning/loop_runner.py report

# Ver perguntas pendentes para voce
python _auto_learning/loop_runner.py get-human-questions

# Responder uma pergunta
python _auto_learning/loop_runner.py answer-human-question '{"question_id":1,"answer":"Sim, use JWT"}'

# Retomar sessao anterior
python _auto_learning/loop_runner.py get-checkpoint

# Exportar todos os dados
python _auto_learning/loop_runner.py export

# Ver todos os 50+ comandos
python _auto_learning/loop_runner.py help
```

## Desinstalacao

```bash
python _auto_learning/desinstalar.py
```

Exporta todos os dados antes de remover. Nada se perde.

## Uso em multiplos projetos

Instale em cada projeto separadamente:
```bash
python instalar.py C:\projeto1
python instalar.py C:\projeto2
python instalar.py C:\projeto3
```

Cada projeto tem seu proprio banco, agentes e memoria — completamente isolados.
