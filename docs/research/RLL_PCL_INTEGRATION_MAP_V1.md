# RLL-PCL V4 — integration map, reading guide and DMAIC control

Status: INTEGRATION_CANDIDATE; claim_allowed=false. This additive PR carries the five source modules and five unit-test files from the verified V4 package. The package hash is recorded in the contract; historical logs and package artifacts are not duplicated here. Local PCL baseline 195 tests; provider CI and independent scientific replication are separate gates.

## Read from the smallest sufficient window
1. [Machine-readable map](../../data/contracts/rll_pcl_integration_map.v1.json): inventory, hash identities, 23 gaps, glossary, references.
2. [V1 column](../../src/rll_photonic/causal_column.py): cold local slab, DM, RM, transmission, lens and static redshift.
3. [V2 transport](../../src/rll_photonic/causal_chain_v2.py) and [background](../../src/rll_photonic/background_bridge_v2.py): separate plasma/geometry from cosmological background; no fitted likelihood.
4. [V3 spectral and modal](../../src/rll_photonic/spectral_windows_v3.py): tides, orbits, delayed windows, modal response.
5. [V4 dynamic](../../src/rll_photonic/dynamic_windows_v4.py): prescribed geometry and medium histories, stable integral, weak-field N-body.
6. Use existing producer predecessors by reference, not duplication: [PHOTONIC_ARCH](../../docs/architecture/RLL_PHOTONIC_MATRIX_LOGISTICS.md) (DERIVES_FROM); [PLASMA_GRAVITY](../../docs/RLL_PHOTONIC_LOGISTIC_PLASMA_GRAVITY_NOTE.md) (REFERENCES); [REVERBERATION](../../docs/strong_gravity/GRAVITATIONAL_REVERBERATION_RESPONSE.md) (REFERENCES); [ORBIT](../../docs/science/ORBITAL_STATE_VECTOR_V2_REPORT.md) (REFERENCES); [MANIFOLD](../../data/navigation/rll_manifold_index_scaffolding_v1.yml) (ROUTES_TO).

## Appendix A — inventory and claim boundaries
- V1: causal_column (32 unit tests); Transport, cold slabs, point lens, static redshift, solar wind.
- V2: causal_chain_v2 (63 unit tests); Composed transfer, plasma lens, Schwarzschild scattering, MHD shock, covariance.
- V2: background_bridge_v2 (14 unit tests); LCDM/wCDM/CPL/RLL background; opacity separate from BAO.
- V3: spectral_windows_v3 (35 unit tests); Spectral windows, tides, orbit, modal response.
- V4: dynamic_windows_v4 (51 unit tests); Prescribed time-dependent transfer, stable antiderivative, Newtonian N-body.
The combined count is 195 tests. The numerical campaigns are historical, scoped evidence, not scientific replication. The V1 interface retains its original behavior; use V2 validated inputs and V4 stable integral in the respective domains.

## Appendix B — gaps, priorities and evidence
| ID | Priority | Scope | State | Acceptance |
|---|---|---|---|---|
| P01 | P0 | Acoplamento covariante RLL: ação, Tμν e Qμ | TOKEN_VAZIO_MECANISMO | Derivar conservação total e limite GR; demonstrar estabilidade sem ganho arbitrário. |
| P02 | P0 | Perturbações RLL, crescimento, CMB e r_d | NAO_EXECUTADO | Fechar equações de perturbação e validar contra CLASS/CAMB e dados. |
| P03 | P0 | Ajuste cosmológico comparável e likelihood oficial | NAO_EXECUTADO | Mesmos dados/covariâncias/priores para ΛCDM, wCDM, CPL, RLL; ablação e holdout. |
| P04 | P0 | Calibração, seleção e covariância observacional | TOKEN_VAZIO_DADOS | Covariâncias e resposta oficiais; propagação de incerteza e cobertura. |
| P05 | P0 | Acoplamento de strain a energia de cascata | TOKEN_VAZIO_ACOPLAMENTO | Modelo físico dimensionado, balanço de energia e falsificador independente; sem ganho universal. |
| P06 | P0 | Validação independente e CI de produtor | NAO_EXECUTADO | Autorização de integração, CI no commit exato, revisão e reprodução independente. |
| P07 | P1 | História da fonte e época absoluta | TOKEN_VAZIO_SOURCE_HISTORY | Curvas de luz e relógios calibrados, reconstrução de fonte versus meio. |
| P08 | P1 | Geometria e meio que evoluem autoconsistentemente | PARCIAL_MODELO_PRESCRITO | Resolver trajetórias e estados simultâneos; comparar refinamento temporal e benchmark GRRT. |
| P09 | P1 | Transferência polarizada completa | NAO_IMPLEMENTADO | Dicromismo, conversão Faraday, espalhamento, emissão móvel e benchmark ipole/RAPTOR. |
| P10 | P1 | Integração espectral contínua e resposta instrumental | PARCIAL_CELULAS | Convolução com resposta calibrada, resolução adaptativa, controle de aliasing e covariância. |
| P11 | P1 | Lentes em cáusticas, múltiplas imagens e óptica ondulatória | FORA_DO_DOMINIO | Comparação de mapas de lente gerais e interferência, limites geométricos. |
| P12 | P1 | Kerr, captura e plasma magnetizado relativístico | NAO_IMPLEMENTADO | Hamiltoniano em Kerr, modos de propagação, benchmark de raios e horizonte. |
| P13 | P1 | GRMHD, retroação e evolução térmica | NAO_IMPLEMENTADO | Conservação e divergência de B; testes de choque oblíquo, acreção e fechamento térmico. |
| P14 | P1 | Heliosfera dinâmica e choque terminal | PARCIAL | Cruzar séries Voyager PLS/MAG/PWS no mesmo tempo e posição; simular heliopausa. |
| P15 | P1 | Potencial elétrico estático Voyager | TOKEN_VAZIO_FONTE_MEDICAO | Localizar medição primária, unidade, época e incerteza; separar ondas elétricas de potencial. |
| P16 | P1 | Hidrogênio e Lyman-alfa | TOKEN_VAZIO_SECOES_E_DADOS | Seções de troca de carga por espécie e velocidade, transferência ressonante e New Horizons. |
| P17 | P1 | N-corpos, efemérides e colisões reais | PARCIAL_NEWTONIANO | JPL/Horizons, integrador adaptativo e contato, hidrodinâmica, conservação e erro de fase. |
| P18 | P1 | Coda sísmica lunar e impactos calibrados | TOKEN_VAZIO_DADOS | Apollo: formas de onda, resposta do instrumento, velocidades, espalhamento e atenuação. |
| P19 | P1 | Fusões estelares, galácticas e remanescentes | TOKEN_VAZIO_SIMULACAO | Modelo hidro/NR com partição energética e dados independentes; distinguir colisão de fusão. |
| P20 | P1 | Modos quase normais, ringdown e memória | TOKEN_VAZIO_QNM_NR | Espectros Kerr ligados a massa/spin e confrontados com simulação/strain calibrado. |
| P21 | P1 | Tempo próprio e curvatura em métrica dinâmica | PARCIAL_CAMPO_FRACO | Integrar métrica e linha de universo; comparação relativística forte e invariantes. |
| P22 | P1 | Proveniência original dos JSONs | PARCIAL_METADATA | Recuperar IDs, role, timestamp, hash, parent e fonte; não atribuir autoria por ocorrência. |
| P23 | P1 | Cobertura numérica, domínios extremos e erro do modelo | PARCIAL_NUMERICO | Fuzz, escalas extremas, erro de discretização e validação externa; preservar falhas. |

## Appendix C — glossary and procedure
- TOKEN_VAZIO: Required value or evidence unknown; not zero, false or failure.
- NAO_EXECUTADO: No execution evidence.
- NAO_IMPLEMENTADO: No implementation in the stated scope.
- PARCIAL: Only a bounded sub-scope closed.
- FORA_DO_DOMINIO: Outside assumptions; reject rather than extrapolate.
- PASS_SCOPED: Test passed only in stated domain.
- MERGED: Provider confirms merge, not scientific validation.
- READBACK: Read merged commit and verify expected bytes/checks.
- RLL_PCL: Photonic Causal Logistics, prescribed source-to-observer operators.
- DM: Dispersion measure, pc cm^-3.
- RM: Rotation measure, rad m^-2.
- GRMHD: General relativistic magnetohydrodynamics.
- QNM: Quasinormal modes.
- BAO: Baryon acoustic oscillations.
- CTQ: Critical to quality.
- DMAIC: Define, Measure, Analyze, Improve, Control.

DMAIC: Define scope and CTQ (exact byte identity, no scientific promotion); Measure baseline and manifest; Analyze mismatches, model-domain limits and blocked gates; Improve by additive commits; Control with exact-head CI and post-merge readback. No statistical sigma level is claimed. Keep route work → lab → integration → release → main. Do not promote unrelated divergence, disable checks or bypass maturity policy. For every stage record base/head, PR, checks, merge SHA, changed files and readback. Missing fields are typed TOKEN_VAZIO. Revert only this reviewed change if regression is demonstrated.

## Appendix D — reproduction
From the repository root: run the five test files individually via python -m unittest discover -s tests -p 'test_causal_column.py' (and each remaining filename from the map), or use the existing pytest workflow. No new workflow or dependency is introduced. The map test checks exact bytes and gap coverage. Physical and observational closure remains open.
