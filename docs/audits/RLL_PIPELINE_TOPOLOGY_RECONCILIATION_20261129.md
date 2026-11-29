# RLL Ω — reconciliação de branches, workflows e pipeline (2026-11-29)

**Escopo:** observação de fontes executáveis atuais e implementação de um preflight read-only sem novo dispatch de children. `claim_allowed=false`; `merge_allowed=false`; efeitos físicos e biomédicos: `NOT_RUN`.

## Proveniência direta (GitHub API)

| Branch | Commit observado |
|---|---|
| `main` | `99ecccfe2e10c12e4caab635fddbe0df1639ae35` |
| `rll/lab` | `2d2fcda39910caad48399d2d9e02c0817f367545` |
| `rll/integration` | `9d6f7d74db4d66323420eb6947c9bff3f7d8658e` |
| `rll/release` | `2cb3e3e88677ea9ac1f263377114b539db7bc47f` |

O grafo Git consultado indica: `main ↔ rll/lab` divergentes (992 commits exclusivos de main; 1401 exclusivos de lab), `lab ↔ integration` divergentes (28 exclusivos de lab; 1 de integration), `integration` contém 2.286 commits não presentes em `release` e `main` contém 2.722 commits não presentes em `release`. Essas contagens representam ancestrais diferentes, não conteúdo exclusivo nem conflitos de merge provados. Nenhum merge, rebase ou reset foi feito.

`org` foi consultado como ref literal e retornou 404: `TOKEN_VAZIO_BRANCH_NAME_ORG`. Organização GitHub e branch não são equivalentes.

## Fonte executável vence documentação

- Inventário `main`: **136** YAMLs ativos observados; `.github/workflow-contract.yml` declara **135** → `WORKFLOW_INVENTORY_DRIFT_MAIN`. Esse dado não é corrigido via branch de trabalho direcionada a `rll/lab`.
- Inventário `rll/lab`: **124** workflows e contrato **124** → `PASS_SCOPED_INVENTORY_LAB`.
- `.github/workflow-orchestrator/catalog.yml` é catálogo histórico v1. `session.yml` v3 e os manifests em `workflows/tower` e `workflows/research` constituem a rota de sessão ativa.
- `unified-workflow-session-orchestrator.yml` é a orquestração de trânsito; `rll-pipeline-linear-completo.yml` é o gate determinístico; `real-data-complete-execution.yml` governa dados reais; as rotas especializadas continuam suas próprias fontes.
- O `case` executável para `profile=auto` em `main` e `rll/release` aponta `transit_refactor`, não `full_session`. Corrigida a tabela de maturidade no delta.
- `real-data-contract-ci.yml` tem PR path filtrado a `main`, uma cobertura diferente do gate canônico de dados reais. Não inferir equivalência de cobertura sem execução de ambos.

## Reconstrução de menor delta seguro

`tools/rll_pipeline_reconciliation_gate.py` reutiliza os produtores `tools/workflow_orchestrator.py`, `tools/workflow_contract_sync.py` e `tools/branch_maturity_gate.py`: não redefine perfis, políticas, limiares ou contagens.

Recebe os arquivos executáveis do checkout e produz:
1. SHA-256 e proveniência das entradas canônicas;
2. conjunto de nós YAML principais, triggers, dependências `needs` e chamadas reutilizáveis locais;
3. inventário YAML × contrato; catálogo habilitado, perfis, orçamento acumulado e manifests;
4. verificação positiva e negativa da topologia de maturidade;
5. ancestralidade local quando refs `origin/*` existem; caso contrário, `TOKEN_VAZIO_BRANCH_ANCESTRY_NOT_FETCHED`, **nunca zero**;
6. `RECEIPT.json` e `R3.md` com `claim_allowed=false`.

Conecta-se ao **workflow já existente**, tanto em `transit-preflight` para PR quanto no `workflow_dispatch` antes de autorizar child dispatch. Não cria agendamento, novo workflow, credencial ou permissão.

## Falsificadores, negativos e rollback

- Falsificadores de regressão: arquivo crítico ausente, catálogo duplicado/inválido, drift do contador de YAMLs, trigger obrigatório ausente, dependência `needs` inexistente/cíclica, workflow reutilizável inexistente ou sem `workflow_call`, promoção fora da topologia.
- Distinções tipadas: `ABSENT`, `NULL`, `EMPTY_STRING`, `WHITESPACE`, `EXPLICIT_FALSE`, `EXPLICIT_ZERO`, `NOT_FETCHED`, `BLOCKED_STRUCTURE`. `PASS_SCOPED_STRUCTURE` nunca equivale a CI, execução científica ou autorização de merge.
- Validação local do executor: testes `unittest` em `tests/test_rll_pipeline_reconciliation_gate.py`. CI do PR, integração real e comportamento de branches requerem execuções no commit exato.
- Rollback: reverter o conjunto de commits desta PR, sem excluir dados, históricos, outputs anteriores ou alterar regras de branches.

## Critério acadêmico / transdisciplinar

O pipeline reconciliado só governa rotas, fontes, inferências e evidências. Biomarcadores, fonemas, Libras, musicoterapia e hipóteses cosmológicas conservam contratos, datasets e testes distintos. O registro desta operação não substitui a replicação das 28 hipóteses da PR #1262, não cria likelihood de RLL-BG/GR/CMB, não executa dispositivo físico e não promove `claim_allowed`.

**F_ok** = estruturas lidas e delta cirúrgico em PR; **F_gap** = conflitos semânticos entre branches, cobertura do CI no HEAD, exceções de ancestralidade e evidência física; **F_next** = rodar CI do patch, analisar receipts, fechar somente os gates verificáveis e decidir promoções por etapa com autoria e revisão.
