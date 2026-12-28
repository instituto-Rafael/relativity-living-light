# VORTEX P1 — RECEIPT DE EXECUÇÃO, FALHA E CORREÇÃO

- Record ID: VORTEX-P1-RECEIPT-20261228-S1
- Predecessor: VORTEX-P0-RECEIPT-20261228-S1
- Estado: TESTED_LOCAL / PASS_SCOPED_WITH_TYPED_UNKNOWN
- claim_allowed: false
- Branch: research/vortex-matrix-spiral-overlap-20261228
- Merge: não executado

## Primeira execução

Resultado inicial: 11/12
Falha observada: F03_TORUS_RADIAL_BOUNDS=false

Causa identificada no readback local:
o validator calculava o raio projetado usando a coordenada z no lugar da coordenada y.

Classificação da falha:
EXECUTION_BUG_IN_VALIDATOR
Não foi promovida como falha da geometria.

## Correção

Alteração:
radial = [hypot(x,y) for x,y,_ in samples]

Nova execução:

- checks_passed: 12
- checks_total: 12
- overall: PASS_SCOPED_WITH_TYPED_UNKNOWN
- claim_allowed: false

## Checks P1

- F01 identidade e índice únicos: PASS_SCOPED
- F01 valores duplicados não colapsam estados: PASS_SCOPED
- F02 metadata de embedding preservada: PASS_SCOPED
- F03 limites radiais do toro: PASS_SCOPED
- F04 relação área da coroa/superfície: PASS_SCOPED
- F05 ângulos -30°, 0°, +30° tipados: PASS_SCOPED
- F06 projeção reconhecida como não injetiva: PASS_SCOPED
- F07 objetos de Poincaré distintos: PASS_SCOPED
- F08 round-trip de estados: PASS_SCOPED
- F09 unidades e domínios presentes: PASS_SCOPED
- F10 claim físico fechado: PASS_SCOPED
- controle negativo sem identidade produz colisão: PASS_SCOPED

## Hash

validate_vortex_p1.py
e2ec1162e68a907015c57a835e1be867812296a076b560504a21bbd70cb14754

## Desconhecidos tipados mantidos

- recorrência da sequência R;
- mecanismo físico do vórtice;
- back-action do observador;
- autoridade cross-source.

## Próximo

P2 de custódia somente após readback:
μID cross-source, hash cross-source, PR, rollback e changelog.
