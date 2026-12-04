# RLL: ponte modular, icosaédrica e de fase 420

**Data:** 2026-09-05  
**Estado:** \(\texttt{METHODS\_BRIDGE + CLAIM\_GATED}\)  
**Claim científico novo:** não promovido  
**claim_allowed:** \(\texttt{false}\)

## 1. Fonte e escopo

A fonte matemática é o PR 67 de papers:

https://github.com/rafaelmeloreisnovo/papers/pull/67

Ele contém uma nota formal, um ledger de claims, um verificador Python e
um receipt de execução.

Esta nota é uma ponte de método. Ela não é extensão da equação
cosmológica RLL.

\[
\text{método geométrico}
 \not\Rightarrow\text{termo físico}
 \not\Rightarrow\text{modelo validado}.
\]

Ela não altera \(H(z)\), \(\Omega_i\), priors, likelihoods,
covariâncias, \(\chi^2\), AIC/BIC ou resultados RLL.

## 2. Entrada matemática declarada

A ponte pode citar, no domínio estritamente matemático:

- \(0_{\bmod m}\neq TOKEN\_VAZIO\).

- Para \(R_n=F_{n+3}-1\), translação modular preserva
  \(d_m(R_n,R_k)=d_m(F_{n+3},F_{k+3})\).

- A janela \((F_n,\ldots,F_{n+6})\pmod m\) está em
  \((\mathbb Z_m)^7\).

- Sua normalização é um subgrupo finito de
  \(T^7=(\mathbb R/\mathbb Z)^7\), não o toro contínuo inteiro.

- No triângulo central de uma face icosaédrica, a razão arco–corda é
  \(\pi\phi/5\).

- A malha 420 é o refinamento comum de grades de fase 60 e 7.

Essas relações são identidades ou enumerações finitas. Não são
observáveis RLL.

## 3. Uso permitido

A ponte pode ser usada para:

- declarar uma convenção de coordenadas para um fixture discreto;

- testar invariância em código geométrico com hash e baseline;

- representar fases, desde que módulo, orientação e escala sejam
  declarados;

- propor uma feature exploratória antes de um experimento
  pré-registrado.

## 4. Uso bloqueado

A ponte não pode ser usada para:

- inserir um novo termo em \(H(z)\) ou na ação EFT;

- afirmar curvatura física, atratores físicos ou uma lei de primos;

- alegar melhoria de RLL contra \(\Lambda\)CDM ou CPL;

- promover uma analogia geométrica a mecanismo físico.

## 5. Gate para ponte física

Antes de qualquer promoção, são necessários:

1. variável física explícita, com unidade;

2. mapa discreto para essa variável;

3. equação dinâmica, parâmetros e condições iniciais;

4. observável quantitativo pré-registrado;

5. dataset, seleção, likelihood, covariância e ambiente;

6. baseline \(\Lambda\)CDM e concorrentes adequados;

7. ablação com e sem a feature;

8. falsificador definido antes do ajuste;

9. artifacts, hashes, logs e reprodução independente.

Sem todos os itens, a estrutura permanece fora do registry de fórmulas
canônicas.

## 6. TOKEN_VAZIO e falsificação

Os estados abertos são:

- TV-RLL-MODICO-001: falta mapa com unidade entre fase e variável.

- TV-RLL-MODICO-002: falta derivação dinâmica de um termo RLL.

- TV-RLL-MODICO-003: falta previsão quantitativa fora de amostra.

- TV-RLL-MODICO-004: faltam likelihood, covariância e baseline.

- TV-RLL-MODICO-005: falta reprodução cross-host.

- TV-RLL-MODICO-006: novidade permanece bloqueada sem revisão
  primária de anterioridade.

A ponte falha como mecanismo físico se os resultados forem explicados
pela aritmética e geometria declaradas, ou se não melhorar previsão
pré-registrada em comparação adversarial.

## 7. Relações internas

Esta nota complementa:

- "docs/science/MODULAR_FOLD_GAP_RULER_NUCLEAR_BRIDGE_20260902.md";

- "docs/research/OMEGA7_MODULAR_GEODESIC_TOROIDAL_FOCUS_20260818.md";

- "docs/RLL_TRACEABILITY_MAP.md".

O índice de fórmulas canônicas permanece inalterado.

## R3

**F_ok:** matemática finita foi roteada como método sem alterar claims
cosmológicos.

**F_gap:** faltam mapa dimensional, dinâmica, observável e likelihood.

**F_next:** só um experimento pré-registrado, com baseline e artifacts,
pode decidir se existe valor além da geometria.


---

## Adendo independente — RLL Ω: campos matemáticos híbridos, Gabriel e invariantes (2026-12-04)

**μID:** MU-RLL-HYBRID-MATH-20261204-S1  
**Estado:** METHOD_DEFINED / TESTED_LOCAL_SCOPED (somente aritmética dos fixtures)  
**claim_allowed=false.** [C] Adendo de investigação; não substitui as seções anteriores nem é extensão da equação cosmológica. Não implica novidade acadêmica, dimensão física extra, compressão ilimitada ou preferência observacional.

### A. Inventário e operadores

[C] Famílias de análise, não uma classificação universal ou mutuamente exclusiva: álgebra linear, álgebra abstrata, cálculo diferencial, cálculo integral, análise real, análise complexa, geometria euclidiana, geometria diferencial, geometria fractal, topologia, topologia algébrica, teoria dos números, combinatória, teoria dos grafos, hipergrafos, teoria da informação, codificação, probabilidade, estatística, análise harmônica, sistemas dinâmicos, teoria ergódica, teoria das categorias, otimização, análise numérica, complexidade computacional, lógica matemática e matemática discreta.

[E] Para 28 rótulos distintos, C(28,k)=28!/(k!(28-k)!). Para k=1,2,3,4: 28,378,3276,20475; subconjuntos não vazios=268435455. Contagem não implica compatibilidade, independência, utilidade ou cobertura.

[C] Ω7: operador direto T; inverso T^-1 somente quando existente; derivada D; primitiva com condição de integração; recursão x_(n+1)=F(x_n); projeção ortogonal em produto interno definido; composição/integração de operadores compatíveis. Para operadores lineares com domínio comum, [A,B]=AB-BA; comutação não demonstra invertibilidade. Uma propriedade I é invariante de T quando I(Tx)=I(x) no domínio declarado. Invariantes compartilhadas requerem mesmo domínio e identidade da propriedade: interseção de Inv(T_i). Não confundir covariância com invariância.

### B. Gabriel generalizado e fractais

[E] Seja x>=1, alpha>0 e d inteiro >=3, raio r=x^(-alpha) em unidades normalizadas. O sólido de revolução generalizado tem seções de dimensão d-1, volume V_d=k_(d-1) integral de 1 a infinito de x^(-alpha(d-1)) dx, com k_m=pi^(m/2)/Gamma(1+m/2). Área lateral S_d=(d-1)k_(d-1) integral de x^(-alpha(d-2))*sqrt(1+alpha^2*x^(-2alpha-2)) dx. Como o fator da raiz tende a 1 e é limitado, V_d finito e S_d divergente exatamente quando 1/(d-1)<alpha<=1/(d-2). A largura do intervalo é 1/((d-1)(d-2)); o limite inferior é excluído. Para d=3, alpha=1, V=pi e S diverge. Não há inferência sobre dimensão cosmológica.

[E] Sierpinski: N_n=3^n, A_n=A_0*(3/4)^n, P_n=P_0*(3/2)^n (perímetro somado dos triângulos das aproximações finitas), dimensão de Hausdorff log(3)/log(2). A_n tende a zero, P_n diverge. Não identificar P_n com medida de volume. Para somatórios discretos, soma 1/n^2 converge a pi^2/6 e soma 1/n diverge.

[H] Ponte computacional: gerar relações mediante regras e materializar sob demanda pode reduzir custo total, mas não produz informação arbitrária ilimitada. Medir bytes de índices + regras + dados + cache, latência, taxa de reconstrução exata e custo de consulta, frente a baseline explícito. Shannon H=-sum p_i log2(p_i) limita comprimento médio no modelo de fonte; ausência de entropia estimada não prova compressibilidade. Não há benchmark de corpus nesta nota.

### C. Fixtures aritméticos e falsificadores

[C] Matrizes de exemplo transcritas para verificação matemática; não são dado cosmológico, algoritmo Vonict especificado nem tensor integral observado.

A = [[8,13,21,34,34],[55,89,144,233,223],[553,89,197,303,323],[377,610,987,1697,1597]].

[E] Resíduo por linha a_(j+2)-a_(j+1)-a_j: [[0,0,-21],[0,0,-154],[-445,17,-177],[0,100,-1087]]. Cinco zeros em 12 resíduos; sete não nulos. Menor das primeiras quatro colunas=133500; posto real=4; nulidade=1. Desvios não demonstram mensagem oculta.

P = [[0,1,1,0],[0,1,0,1],[1,0,1,1],[0,0,1,1]].

[E] det(P)=-2, posto real=4; em GF(2), posto=3 e núcleo={(0,0,0,0),(0,1,1,1)} por enumeração das 16 entradas. XOR global=1. Se P for usado como verificador linear binário, o vetor não nulo do núcleo é falsificador da detecção universal. Não atribuir este defeito ao algoritmo Vonict sem especificação. [VAZIO] Significado de PAR 640+2, domínios e semântica das camadas 4+2, tensor interno e regras Bitraf/ZRF.

### D. Rotas compostas para o RLL

[C] Métodos candidatos, com falsificadores pré-definidos:

| Composição | Aplicação experimental | Falsificador/controle |
|---|---|---|
| Fibonacci + álgebra + estatística | resíduos de recorrência | sequências perturbadas/aleatórias e permutações |
| FFT + fractais + probabilidade | espectro de resíduos | ruído colorido, janela, amostragem irregular, múltiplas comparações |
| Topologia + grafos + tensores | conectividade persistente | surrogate com seleção e ruído equivalentes |
| Entropia + compressão + recorrência | representação reversível | bytes e reconstrução integral contra baseline |
| Paridade + corpos finitos + hashes | integridade de fixtures | perturbação no núcleo, corrupção deliberada |
| Cálculo + geometria + otimização | limites de integração | quadratura de referência e convergência |
| Derivadas + integrais + memória | reconstrução de estados | condição de contorno ausente, erro acumulado |
| Autovalores + grafos + dinâmica | estabilidade | perturbações, espectro e norma do propagador |
| Combinatória + lógica + complexidade | busca de candidatos | explosão de custo e casos adversariais |
| Fractais + topologia + espectros | consistência multiescala | controles sem fractal e erro de escala finita |
| Congruências + teoria dos números + codificação | invariantes discretas | colisão e dependência de módulo |
| Categorias + álgebra + proveniência | composição tipada | incompatibilidade de domínio, identidade e associatividade |

[H] Pontes observacionais, ainda não executadas: RLL-BG: estudar resíduos de H(z), BAO e SN usando covariância e escala de amostragem explícitas; RLL-GR: crescimento fσ8 e lenteamento apenas com modelo de perturbações e unidades; RLL-CMB: espectros C_l somente com predição física e likelihood adequadas. Comparar ΛCDM e CPL, preservar dados reais e resultados negativos, sem reusar controles sintéticos como observação. FFT em amostragem irregular exige tratamento da janela ou método apropriado; não confundir coordenada, tempo e frequência física. Aplicar métodos ao vetor informacional MVICS sem misturar unidades ou promover metáfora.

[C] Antes de ajuste: fixar dataset/split, seleção, transformações, covariância, baseline, número de parâmetros, multiplicidade e limiar de rejeição; usar ablação, controle negativo e teste fora de amostra. Qualquer feature física exige mapa dimensional, dinâmica, observável novo e falsificador específico conforme §5. Métrica exploratória J=sum w_i q_i somente para métricas normalizadas com pesos pré-definidos; não substituir likelihood nem inferência. Nenhuma alteração em H(z), Ω_i, priors, likelihood, resultados, registry de fórmulas ou workflow real.

### E. Reprodução mínima e registro

[E] Cálculos locais deste ciclo: SymPy (posto, determinantes e resíduos); Python stdlib (enumeração GF(2), combinações e oito verificações racionais de fronteira/ponto médio para d=3,4,5,6,8,10,42,64). Escopo matemático somente; sem CI, dados reais ou validação física.

Reprodução independente (Python 3 + SymPy):

```python
from itertools import product
from math import comb
from fractions import Fraction as F
from sympy import Matrix
A = Matrix([[8,13,21,34,34],[55,89,144,233,223],
            [553,89,197,303,323],[377,610,987,1697,1597]])
P = Matrix([[0,1,1,0],[0,1,0,1],[1,0,1,1],[0,0,1,1]])
assert A[:,:4].det() == 133500 and A.rank() == 4
assert [[r[j+2]-r[j+1]-r[j] for j in range(3)] for r in A.tolist()] == [
    [0,0,-21],[0,0,-154],[-445,17,-177],[0,100,-1087]]
assert P.det() == -2 and P.rank() == 4
kernel = [v for v in product(range(2), repeat=4)
          if all(sum(x*y for x,y in zip(r,v))%2 == 0 for r in P.tolist())]
assert kernel == [(0,0,0,0),(0,1,1,1)]
assert sum(P)%2 == 1
assert [comb(28,k) for k in range(1,5)] == [28,378,3276,20475]
assert sum(comb(28,k) for k in range(1,29)) == 268435455
for d in (3,4,5,6,8,10,42,64):
    l,u = F(1,d-1),F(1,d-2)
    a=(l+u)/2
    assert a*(d-1)>1 and a*(d-2)<=1
    assert l*(d-1)==1 and u*(d-2)==1
```

[C] Referências de método: testes p-series e geometria de revolução (cálculo clássico); K. Falconer, *Fractal Geometry: Mathematical Foundations and Applications*; C. E. Shannon, *A Mathematical Theory of Communication* (1948). Revisão bibliográfica primária de novidade = TOKEN_VAZIO. Rotas produtoras: [MVICS](../canonicos/21_MODELO_VETORIAL_INFORMACIONAL.md), [modelo cosmológico](../canonicos/14_MODELO_COSMOLOGICO_RLL.md), [rastreabilidade](../RLL_TRACEABILITY_MAP.md), [índice mestre, seção 1.2](../INDICE_MESTRE.md). Fonte imediata: investigação matemática solicitada pelo titular em 2026-12-04, fixtures transcritos; originais privados não incluídos.

**R3:** F_ok=derivação e aritmética local scoped; F_gap=CI, especificação de algoritmos, revisão bibliográfica, mapa físico, likelihood e dados reais; F_next=pré-registro de um teste de resíduos com baseline e controles, sem promoção de claim. Rollback=sucessor corretivo ou não integrar branch; preservar histórico.


---

## Sucessor S2 — adaptação autorrelacional com controle de risco

**μID:** MU-RLL-HYBRID-MATH-20261204-S2 | predecessor: MU-RLL-HYBRID-MATH-20261204-S1 (2edeac197a825f6ca3eedcd26ba0c1d3a45057b1).
**Status:** SHADOW_DIAGNOSTIC / TESTED_LOCAL_SCOPED; claim_allowed=false.

[C] Reutilizar, não substituir, os produtores existentes:
- [RLL-LATENTES](../rll_latentes/README.md): triagem ordinal S_L e controles negativos; score não é probabilidade.
- [MVICS](../canonicos/21_MODELO_VETORIAL_INFORMACIONAL.md): estado de fonte, instrumento, covariância e contexto.
- [Espaço-tempo retardado](RLL_RETARDED_SPACETIME_STATE_V1.md): separar emissão, percurso nulo, trajetória de matéria e recepção.
- [Ledger de incerteza](../../data/governance/RLL_UNCERTAINTY_VARIANCE_LEDGER_20260807_V1.json) e [gate](../../scripts/rll_uncertainty_variance_gate.py): nove eixos e estados históricos; não criar ledger concorrente.
- [Identificabilidade SN](../../scripts/rll_sn_identifiability_diagnostics.py): limites e degenerescência.
- [Revisão crítica DESI/Dovekie](../research/RLL_DESI_DOVEKIE_CRITICAL_REVIEW_20261114.md): continuidade e sinal CPL. [Modelo canônico](../canonicos/14_MODELO_COSMOLOGICO_RLL.md) permanece intacto.

### 1. Prioridade física e prova independente

[E] No domínio 0<a<=1, wt>0, 0<=Omega_s<=1, em unidades de densidade crítica atual (pressão em unidades de densidade de energia correspondente, c=1):
f=1/(1+exp((1/a-1-zt)/wt)); df/dln(a)=f(1-f)/(a wt).
rho_s=Omega_s*(f+(1-f)*a^(-3)); p_doc=-Omega_s*f.
R=d rho_s/dln(a)+3(rho_s+p_doc)=Omega_s*f(1-f)*(1-a^(-3))/(a wt).
Se R != 0, o par documentado não é separadamente conservado. Alternativa algébrica p_cons=p_doc-R/3 satisfaz a continuidade; isto não prova estabilidade, causalidade, perturbações ou melhor ajuste. A opção de interação exigiria Q_s=H R (nas mesmas unidades por tempo), com compensação explícita e dinâmica covariante. Não escolher retrospectivamente pela preferência estatística.

[E] Fixture ilustrativo, não dado real: a=0.5, Omega_s=0.02, zt=1, wt=0.3: rho_s=0.09, p_doc=-0.01, R=-0.23333333333333334, p_cons=0.06777777777777778. O resíduo corrigido é zero dentro da tolerância do teste. Em Omega_s=0 o termo desaparece, e zt/wt deixam de ser identificáveis pelo setor; em a=1 R=0 não implica fechamento em outras épocas.

[E] O ledger de 2026-08-07 registra Pantheon+ zt=9.337577769838262 versus z_max=2.26137; DES-Dovekie zt=4.295158749539411 versus z_max=1.14418. Estes são resultados históricos, não novos fits. Alerta de extrapolação não basta por si só para provar não-identificabilidade; exigir perfil de likelihood, nuisance equivalente, matriz de Fisher/Jacobiano e sensibilidade a priors. Não converter mínimo numérico em precisão física.

### 2. Adaptação com grafo tipado e veto

[C] Estado de análise S_k=(modelo/ref, dataset/ref, parâmetros, domínio, covariância/ref, evidência/ref, lacunas, versão). Arestas: depende_de, mede, transforma, contradiz, falsifica, confirma_no_escopo, supersede. Sem identidade de unidade, escala, época, seleção e proveniência, relação não promovida. Autorrelação = um resultado atualiza a prioridade de nova investigação do próprio estado; não significa causalidade circular nem aprendizagem autônoma.

[C] Protocolo adaptativo: observar -> classificar eixo do ledger -> diagnosticar -> priorizar falsificador -> propor versão candidata isolada -> testar nulo e baseline -> testar fora da amostra -> registrar resultado (inclusive negativo) -> decisão humana; repetir somente sob novo dado ou lacuna material. O executável abaixo implementa apenas a etapa diagnóstica de fechamento/suporte, não a orquestração completa.

[C] Para y=F(x), propagação local C_y=J C_x J^T com J=Jac(F); preservar cruzamentos, declarar linearização, unidades, domínio e condicionamento. Não somar variâncias correlacionadas como independentes. Se a não-linearidade for relevante, usar simulação com distribuição conjunta declarada. Para r=d-m(theta) e C positiva definida, resolver L e=L^-1 r via Cholesky C=LL^T (sem inversão explícita), chi2=e^T e. Covariância ausente ou incompatível implica TOKEN_VAZIO, nunca zero. Comparações múltiplas, seleção e sobreposição de surveys precisam de tratamento pré-definido; holdout deve ser independente ou ter dependência modelada.

[C] Regra de aceitação de candidato: antes de ver holdout, congelar score preditivo, margem de não inferioridade, tolerâncias, modelo nulo, parâmetros, split e orçamento de busca. Bloquear por falha física, proveniência, vazamento, regressão do limite nulo ou erro de unidade. Comparar candidato/predecessor/ΛCDM/CPL com a mesma likelihood e dados. Relatar ganho e intervalo, custo, calibração, estabilidade, negativos e ablação. Se ganho não superar margem pré-registrada ou houver regressão em guardrail, manter predecessor; não ajustar limiar após o teste. Pareto entre precisão, calibração, custo e risco, sem agregação arbitrária. Reuso de holdout invalida caráter confirmatório sem nova avaliação independente.

### 3. Receipt de execução restrita

- Script: [rll_adaptive_shadow.py](../../scripts/rll_adaptive_shadow.py), commit ea4dc9764390149ae3abc0b32e630d930689a162; blob 19e46f989cf65d4b80e2d6e6e7763b9e8ebf798f; SHA-256 local 5a55433f931a7158c47b35d3131ea7c842ab5bc630ed4c9ad1a0f7eb21f70079.
- Execução local Python: 8/8 testes unittest passaram (limite nulo, a=1, falha de continuidade, alternativa conservada, derivada por diferenças finitas, suporte/claim, logística extrema, entradas inválidas). Identidade Git blob local e readback remoto confirmada. Reexecução: python3 scripts/rll_adaptive_shadow.py.
- Verificação independente adicional neste ciclo: determinantes/postos/resíduos A e P do S1, 16 vetores GF(2), combinações e oito intervalos dimensionais confirmados. Isto é teste aritmético, não benchmark cosmológico.
- [VAZIO] CI exact head, integração automática com ledger/runner, validação de covariância real, stress test amplo, comparação observacional fora de amostra, fechamento físico completo e decisão A/B. Nenhuma mudança em H(z), parâmetros, priors, outputs reais ou claims.

**R3:** F_ok=diagnóstico executável isolado e receipt local; F_gap=integração e prova empírica; F_next=perfilar fechamento A/B e nulo com domínio pré-registrado, antes de integrar novos graus físicos. Rollback=manter branch isolada ou adicionar sucessor corretivo, sem alterar main ou apagar resultados.
