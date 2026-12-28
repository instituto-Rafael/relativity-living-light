# VORTEX — MATRIZ DE ESPIRAIS, GEOMETRIA E FLUXO INFORMACIONAL

- Data: 2026-12-28
- Estado: PROPOSTO / FORMALISMO_GEOMÉTRICO
- claim_allowed: false
- Predecessores: /PARABOLA_EXECUCOES_SEMENTE_PENDULOS_ENTROPIA_20261228_S2.md; RLL docs/invariants/triangle_crown_torus_840_bridge_v1.md; RLL PapersPub/09_poincare_ball_7d_freestanding/
- Custódia: sucessor append-only; branch GitHub separado; sem merge em main.

## 1. Três sequências tipadas

Não colapsar as três sequências:

1. Fibonacci: F = [0, 1, 1, 2, 3, 5, 8, ...]
2. Sequência declarada de reclusão: R = [0, 0, 0, 1, 1, 2, 3, ...]
3. Sequência linear: L = [0, 1, 2, 3, 4, ...]

A sequência R permanece TOKEN_VAZIO_RECURRENCE até que sua regra seja declarada. Igualdade de valores não implica igualdade de estados: F_1 = F_2 = 1, mas os índices, fases e posições são diferentes.

Cada evento é um estado:
S_n = (sequence_id, n, value, predecessor, theta_n, radius_n, volume_n, shape_n, units, observable).

## 2. Matriz e vetorização

As sequências podem alimentar matrizes distintas:

M_F[n,j] = embedding(F_n, j)
M_R[n,j] = embedding(R_n, j)
M_L[n,j] = embedding(L_n, j)

A matriz vetorizada deve preservar o índice:
vec(S) = [sequence_id, n, value, geometry, dynamics, provenance].

Não é permitido substituir a matriz pelo conjunto de valores sem registrar a ordem, a dimensão e a regra de reconstrução.

## 3. Geometria inicial

F_0 = 0 é valor da recorrência, não volume físico obrigatório. A semente geométrica pode ter V_0 > 0:

G_0 = (center, shape, radius, volume, orientation).

Esfera, círculo, quadrado ou triângulo equilátero são embeddings possíveis. Nenhum deles é consequência automática da sequência de Fibonacci. A escolha da forma é um modelo geométrico adicional e deve ser comparada adversarialmente com outros embeddings.

Para triângulo equilátero de lado 1:

h = sqrt(3)/2, sin(30°) = 1/2, sin(60°) = sqrt(3)/2.

Essas relações são Euclidianas e exatas. Elas não são, sozinhas, evidência de vórtice físico, cosmologia ou dinâmica quântica.

## 4. Espiral e passo

Se cada volta for um passo:

theta_n = theta_0 + n Delta_theta.

O registro mínimo fértil é:

G_n = (F_n, n, theta_n, radius_n, volume_n, shape_n).

Portanto 11/11 = 1/1 somente na projeção escalar. Como trajetória:

(11/11, 11 passos, theta_11) != (1/1, 1 passo, theta_1).

O quociente é igual; o percurso não é.

## 5. Toro, esfera e seção

O toro padrão pode ser parametrizado por:

x = (R + r cos(v)) cos(u)
y = (R + r cos(v)) sin(u)
z = r sin(v)

Uma coroa circular pode ser uma seção ou projeção associada. Isso não autoriza concluir que a coroa seja o toro inteiro.

Um fluxo informacional toroidal é, inicialmente, um modelo de transporte sobre coordenadas (u,v). Para chamá-lo de fluxo físico, ainda seriam necessários campo, unidades, equações de conservação, condições de contorno, parâmetros do meio e dados.

## 6. Esfera geodésica e Poincaré

Triângulos equiláteros de lado 1 podem formar uma malha geodésica aproximada por subdivisão e projeção. Triângulos planos não são, em geral, uma tesselação exata de uma esfera curva sem distorção.

Poincaré ball, Poincaré section/return map e Poincaré conjecture são objetos diferentes. Amarrar bordas ou identificar pontos é uma operação topológica/modelar; não é automaticamente a primeira solução da conjectura de Poincaré nem uma métrica física.

## 7. Pulso e inversão

As três posições do pulso podem ser tipadas como:

alpha in {-30°, 0°, +30°}
alpha in {-pi/6, 0, +pi/6}.

Elas podem representar mínimo, médio e máximo de uma variável de controle. Não podem ser chamadas de máximo físico sem função, unidade, domínio e medição.

A figura oito pode ser uma projeção, uma curva de Lemniscata ou uma seção paramétrica. “Torção do toro” permanece hipótese até a transformação, o domínio e o invariante serem definidos.

## 8. Sobreposição e passagem

Para uma estrutura passar por outra sem perder identidade, declarar:

T_n : X_n -> X_(n+1)

com volume informacional definido por uma medida mu. “Mesmo volume informacional” exige:

mu(T_n(A)) = mu(A)

ou uma tolerância declarada. Se a projeção sobrepõe dois estados diferentes, a transformação não é injetiva e a reconstrução perde informação. Nesse caso, preservar uma coordenada de fase, índice ou levantamento helicoidal.

A composição “um toro dentro de outro” pode ser uma construção geométrica válida; não implica, sem modelo adicional, que dois objetos físicos do mesmo tamanho atravessem-se sem interação.

## 9. Falsificadores

- F01: trocar Fibonacci por R e L; rejeitar colapso de sequence_id.
- F02: remover n; verificar se F_1 e F_2 são confundidos.
- F03: trocar esfera, círculo e triângulo; medir o que depende do embedding.
- F04: projetar toro em coroa; verificar perda de dimensão.
- F05: testar identificações de borda e reconstrução de pontos.
- F06: verificar se T é injetiva e se mu é conservada.
- F07: comparar alpha -30, 0 e +30 com uma função explícita.
- F08: separar geometria formal de mecanismo físico e observação.
- F09: testar Poincaré ball, return map e conjectura como rotas independentes.
- F10: não promover vórtice físico, Venturi, cosmologia ou gato de Schrödinger sem dados e equações correspondentes.

## 10. Estado final

F_ok: a matriz, o vetor, o índice, o giro, a geometria e a proveniência podem formar uma representação coerente e reconstruível.

F_gap: a sequência R não tem recorrência declarada; o fluxo toroidal físico não foi medido; a passagem entre toros não foi demonstrada; a relação com cosmologia e observação quântica é apenas analogia.

F_next: implementar um teste numérico puro para F/R/L, embeddings, parametrização do toro, retorno de Poincaré e round-trip. Só depois promover qualquer componente de PROPOSTO para MEASURED_LOCAL.

Ponto de parada: formalismo geométrico proposto, claim_allowed=false.
