# RLL S42 — Inventário de workflows: receipt de fonte executada

Status: `SOURCE_READ` / `SCOPED_RECONCILIATION`. `claim_allowed=false`.

## Identidade do produtor e da execução

- Produtor: `instituto-Rafael/relativity-living-light`.
- HEAD da PR [#1289](https://github.com/instituto-Rafael/relativity-living-light/pull/1289): `cd94064e42f3abfb63f43d608d15d853f002fdef`.
- Execução [Transit Tower 50559260176](https://github.com/instituto-Rafael/relativity-living-light/actions/runs/50559260176), artefato **17337569779** (`branch-maturity-50559260176-1.zip`).
- Arquivo extraído, sem executar código do ZIP: `workflow-docs/workflow_registry.json`.
- SHA-256 dos bytes desse JSON: `1a442ba69fa4c6d363641f535fb0038618a529b0666695999e03331979f744d7`.
- SHA-256 da lista **ordenada** de paths, cada um seguido de LF: `e607b8d690cc68d3b44ca5c1649e00497c1c0aec3ac3c2189d585ef9ebe2dfeb`.

## Verificação independente do relatório

- Total de entradas no `registry`: **136**.
- Paths distintos: **136** (duplicados **0**).
- Campo `active_workflows` do relatório: **136**.
- `findings` contém **uma** falha de contrato: `WF_COUNT_MISMATCH`.
- O conteúdo `.github/workflow-contract.yml` no HEAD usa `inventory.active_workflows=135`; a diferença é **+1**.
- A contagem de workflows de `rll/lab` pertence a outra linhagem e seu contrato aponta **124**; não usar como valor de correção para o HEAD de `main`.

## Lógica do bloqueio

O sincronizador oficial `tools/workflow_contract_sync.py` inventaria `.github/workflows/*.{yml,yaml}` e permite `--write` **somente em workspace local**. Não é permitido atualizar manualmente o contador no `main` como substituto da identificação da origem do workflow adicional.

**O que está comprovado:** o conjunto de 136 caminhos foi materializado e não contém duplicações; o contrato textual está desatualizado para esse HEAD.

**O que permanece desconhecido:** `TOKEN_VAZIO_EXTRA_WORKFLOW_PREDECESSOR` (qual arquivo foi acrescentado em relação ao manifesto de referência anterior), `TOKEN_VAZIO_WORKFLOW_LICENSE/OWNER`, `TOKEN_VAZIO_EXTERNAL_BRANCH_PROTECTION`, `TOKEN_VAZIO_REVIEWED_FIX_SHA`.

## Critério de saída

1. Obter a **lista anterior de 135 caminhos** do mesmo lineage; calcular diferença de conjuntos `paths_136 - paths_135`, verificando mudanças simultâneas de nome.
2. Confirmar que o path novo é autorizado, válido e tem permissões mínimas e testes negativos.
3. Aplicar sincronização no workspace de uma **branch elegível**, submeter PR para `rll/lab`, reexecutar testes e conferir materialização/receipt.
4. Executar promoção pelos gates `lab→integration→release→main`, sem pular etapas e sem inventar PASS científico.

A existência de 136 arquivos não implica que todos os workflows possam ser acionados, que sejam seguros, nem que estejam habilitados nas regras da plataforma.

Rollback: correção por novo commit/sucessor na branch de trabalho; não apagar os artefatos negativos históricos.
