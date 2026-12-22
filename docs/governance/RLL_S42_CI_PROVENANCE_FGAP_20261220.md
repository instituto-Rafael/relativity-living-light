# RLL — S42: falhas verificadas e rota fail-closed (2026-12-20)

Status: **DIAGNOSTICADO / PENDENTE DE CORREÇÃO E CI**. `claim_allowed=false`; nenhuma alegação de validação cosmológica, publicação ou promoção.

## Autoridade e genealogia

- Produtor: `instituto-Rafael/relativity-living-light`, `AGENTS.md` em `rll/lab`.
- Artefato atual: branch de trabalho criada **a partir de `rll/lab`**, para PR de revisão ao próprio `rll/lab`. Não alterar `main`, `rll/release`, regras de proteção nem histórico negativo.
- Fonte da divergência: PR [#1289](https://github.com/instituto-Rafael/relativity-living-light/pull/1289), base `main`, HEAD `cd94064e42f3abfb63f43d608d15d853f002fdef`; **não integrada** no momento desta leitura.
- A PR #1289 altera apenas `docs/research/RLL_MODERN_LITERATURE_MERGE_GATES_20261219.md` (36 adições). A diferença 135/136 na base **não decorre dessa alteração documental**, mas de deriva preexistente no inventário de workflows do HEAD examinado.

## Observações dos workflows (HEAD exato)

| Prova | Run | Resultado observado |
|---|---|---|
| Branch Maturity Gate V2 | [50559260091](https://github.com/instituto-Rafael/relativity-living-light/actions/runs/50559260091) | FAIL: `INVALID_BRANCH_TRANSITION`; pesquisa diretamente para `main` |
| Python tests | [50559260107](https://github.com/instituto-Rafael/relativity-living-light/actions/runs/50559260107) | FAIL: 2 testes de `test_validate_workflow_docs.py`, erro `WF_COUNT_MISMATCH`; **2395 passed / 2 failed / 1 skipped / 83 subtests passed** |
| Transit Tower | [50559260176](https://github.com/instituto-Rafael/relativity-living-light/actions/runs/50559260176) | FAIL: maturidade, documentação e estágio; execução de trânsito pulada |
| Canonical Institute Authority Guard | [50559260087](https://github.com/instituto-Rafael/relativity-living-light/actions/runs/50559260087) | SUCCESS nesse workflow somente |

O contador de contrato no HEAD é `.github/workflow-contract.yml: inventory.active_workflows=135`; `tools/validate_workflow_docs.py` contabilizou **136** arquivos `.github/workflows/*.{yml,yaml}`. O próprio sincronizador `tools/workflow_contract_sync.py` declara que `--write` é uma operação **local** e que o resultado deve seguir por branch revisada, sem push ou merge automático.

**Não alterar 135→136 às cegas.** Antes disso, registrar lista completa dos 136 paths, identificar o item adicional por sua proveniência (arquivo, commit, gatilho, permissões e efeito de execução) e conferir que o inventário do `rll/lab` é distinto: nessa branch o contrato tem **124**, não 135. Resolver diferenças por produtor e branch exata, jamais copiar o número de uma branch para outra.

## Dependências e critérios de saída (F_gap / F_next)

1. **P0 — `TOKEN_VAZIO_WORKFLOW_136_ID`**. Produzir o relatório read-only `python tools/workflow_contract_sync.py --write-report` e confrontar o conjunto de nomes com a versão precedente; classificar o arquivo excedente. Se legítimo, propor atualização do contrato na branch que o contém, sujeito a revisão; se indevido, examinar origem e impacto sem excluí-lo automaticamente.
2. **P0 — `TOKEN_VAZIO_ROUTE_ELIGIBILITY`**. Reconstruir o conteúdo de #1289 como sucessor de trabalho sobre `rll/lab` e passar por `lab→integration→release→main`, usando os gates autorizados. A origem `research/…→main` não pode ser promovida diretamente.
3. **P0 — `TOKEN_VAZIO_CI_PASS_ON_NEW_HEAD`**. Reexecutar Python tests, Branch Maturity e Transit Tower no HEAD sucessor elegível; registrar jobs, conclusões, artefatos e falhas negativas. Somente `PASS_SCOPED` se os gates exigidos demonstrarem sucesso.
4. **P0 — `TOKEN_VAZIO_EXTERNAL_SCIENCE`**. Reproduzir observáveis cosmológicos, baselines e revisão independente antes de qualquer claim científico do RLL.
5. **P1 — `TOKEN_VAZIO_RUNTIME_SETTINGS`**. Evidência da plataforma/branch protection deve vir de fonte autorizada; o contrato documental não prova aplicação das regras externas.

## Critério de controle e rollback

- Nenhum `main` ou regra de ACL alterada por este dossiê.
- Evidências negativas originais e PR #1289 preservadas; nenhum rerun que destrua histórico.
- O resultado deste PR documental é **DIAGNOSTICADO**, não **CORRIGIDO**, **TESTADO** nem **MERGED**.
- Rollback: novo commit/PR de sucessão, sem apagar origem ou recibos.
- Relação: `SOURCE ≠ ARTIFACT ≠ EXECUTION ≠ EVIDENCE ≠ CLAIM`.

## R3

- **F_ok**: causas do bloqueio extraídas dos próprios logs de CI e caminhos de reparo classificados.
- **F_gap**: inventário 136, transição inválida, dois testes reprovados, revisão científica e settings externos.
- **F_next**: obter lista de workflows e remediar por PR elegível, com testes e readback.

`AUTHORITY=RLL_PRODUCER`; `claim_allowed=false`; `scope=CI_AND_PROVENANCE_ONLY`.
