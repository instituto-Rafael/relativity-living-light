# VORTEX P0 — RECEIPT DE EXECUÇÃO E READBACK

- Record ID: VORTEX-P0-CONTRACT-20261228-S1
- Data: 2026-12-28
- Estado: TESTED_LOCAL / PASS_SCOPED_WITH_TYPED_BLOCKERS
- claim_allowed: false
- Predecessor: GAP_REGISTRY_VORTEX_20261228_S1.md
- Branch: research/vortex-matrix-spiral-overlap-20261228
- Merge: não executado

## Execução local

Comando:

python3 validate_vortex_p0.py

Classificação:

TESTED_LOCAL

Resultado:

- checks_passed: 12
- checks_total: 12
- overall: PASS_SCOPED_WITH_TYPED_BLOCKERS
- claim_allowed: false

## Checks aprovados

- schema_present
- claim_closed
- observable_complete
- recluse_unknown_typed
- duplicate_values_keep_identity
- index_preserved
- f0_volume_separated
- vector_order_explicit
- authority_remains_blocked
- physical_boundary_closed
- roundtrip_canonical
- gate_states_typed

## Gates

- P0-1: PASS_SCOPED — O, H, Phi_t e R explícitos para round-trip formal limitado.
- P0-2: BLOCKED_TOKEN_VAZIO_RECURRENCE — a sequência R não recebeu regra inventada.
- P0-3: PASS_SCOPED — identidade, índice, shape e ordem vetorial explícitos.
- P0-4: PASS_SCOPED — embedding alternativo e F0/V0 separados.
- P0-5: BLOCKED_TOKEN_VAZIO_AUTHORITY_UNVERIFIED — produtor cross-source ainda não verificado.
- P0-6: PASS_SCOPED — claims físicos permanecem fail-closed.

## Hashes locais

vortex_p0_contract.json
64e08f218dce585561b501856f2bd0d8c445d57d786360ee3fe2b376d278b4c1

validate_vortex_p0.py
306e2a2f4a129b2a4981ed5fcc33ebf65a1734763061bfcf06e9fb1f64ed5100

## Lacunas que permanecem abertas

- G003 / P0-2: recorrência de R.
- G002 / P0-5: authority graph.
- G028: μID cross-source.
- G029: hash cross-source.
- G050: dependências P0→P1→P2→P3.

## Não promovido

- nenhum vórtice físico;
- nenhuma equivalência esfera-toro;
- nenhum claim cosmológico;
- nenhum efeito de observador;
- nenhuma prova acadêmica global.

## Próximo passo autorizado

Executar P1 somente depois de readback deste receipt:
1. F/R/L com colisão de índice;
2. embeddings comparáveis;
3. parametrização do toro e projeções;
4. round-trip completo;
5. testes negativos;
6. reprodução independente.

## R3

F_ok: contrato P0 executado com 12/12 checks locais.
F_gap: dois gates P0 permanecem bloqueados de forma honesta.
F_next: registrar autoridade e μID; depois iniciar P1.
