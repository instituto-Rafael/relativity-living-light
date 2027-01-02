# 001 PONTEIRO — RLL finalização e reconciliação atual

## Ponteiro

- `status`: `OBSERVED_CURRENT_PARTIAL`
- `claim_allowed`: `false`
- `baseline`: `rll/lab@8bc07e2d4f6b7a931845eb99d8e306a696ae6966`
- `artifact`: `docs/governance/RLL_FINALIZACAO_RECONCILIACAO_20270102_V1.md`
- `machine_record`: `data/governance/RLL_FINALIZACAO_RECONCILIACAO_20270102_V1.json`
- `predecessors`:
  - `AGENTS.md`
  - `001_PONTEIRO/RLL_STATE_RECONCILIATION_V1_CURRENT.md`
  - `docs/governance/RLL_MAIN_LAB_RECONCILIATION_PLAN_V1.md`
- `successor_rule`: qualquer mudança de HEAD, base, check ou autorização cria um novo registro; não sobrescrever este.

## Ordem operacional

`rll/lab HEAD exato → PR #1346 → checks frescos → PR #1348 → checks frescos → PR #1349 após teste → refresh PR #1341 → reconciliação main/lab por lotes → fechamento científico separado → receipt final`

## Estado resumido

- Realizado: baseline, inventário dos quatro PRs, checks observados e divergência `main`/`lab`.
- Urgente: bloquear #1341 stale e evitar merge amplo.
- Pendente: revisão humana, revalidação após cada base nova, teste do #1349, refresh do #1341 e gates científicos.
- Lacunas: DAG semântico, proteção efetiva, frescor do censo histórico e dados/covariância/reprodução/dispositivo.
- Desconhecidos: preservar os `TOKEN_VAZIO_*` do registro JSON.

## R3

- `F_ok`: rota de finalização segura registrada.
- `F_gap`: nenhum gate global ou claim científico fechado.
- `F_next`: seguir a ordem operacional com receipts e readback em cada delta.
