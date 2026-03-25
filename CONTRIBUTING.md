# Contribuindo para o SWARM GENESIS

## Como contribuir

1. Fork o repositorio
2. Crie uma branch: `git checkout -b feature/minha-feature`
3. Faca suas mudancas
4. Rode os testes: `cd swarm_genesis_v6 && python -m pytest -q`
5. Commit: `git commit -m "feat: descricao"`
6. Push: `git push origin feature/minha-feature`
7. Abra um Pull Request

## Regras

- **Testes obrigatorios**: toda mudanca no engine/loop_runner/instalar deve ter teste
- **154 testes devem passar** antes de merge
- **Sem secrets**: nunca commitar .env, tokens, API keys
- **Conventional Commits**: `feat:`, `fix:`, `chore:`, `refactor:`, `docs:`

## Estrutura de testes

```
swarm_genesis_v6/
├── test_engine.py          49 testes (SwarmDB)
├── test_loop_runner.py     28 testes (CLI via subprocess)
├── test_instalar.py        23 testes (instalador)
├── ekas/test_ekas_engine.py      41 testes (EkasDB)
└── ekas/test_ekas_integration.py 13 testes (integracao)
```

## Rodar testes

```bash
cd swarm_genesis_v6
python -m pytest -q                    # todos
python -m pytest test_engine.py -v     # so engine
python -m pytest -k "test_unicode" -v  # filtrar por nome
```

## Areas que precisam de ajuda

- Mock tests para EKAS collectors (YouTube, Web, GitHub)
- Dashboard web para visualizar scores
- CI/CD pipeline
- Documentacao com exemplos reais
