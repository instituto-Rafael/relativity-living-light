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


## Sucessor — auditoria das branches principais 2026-12-04

MU-RLL-BRANCH-AUDIT-20261204-S1; predecessor=auditoria 2026-11-29 acima. Status=SOURCE_REVIEW_SCOPED + TWO_HOTFIXES_WRITTEN_READBACK; claim_allowed=false; merge_allowed=false.

### Snapshot GitHub (orientação explícita)
| Comparação base → head | Exclusivos do head | Exclusivos da base | Estado |
|---|---:|---:|---|
| main → lab | 1027 | 1401 | DIVERGED |
| main → integration | 965 | 1401 | DIVERGED |
| main → release | 0 | 2722 | BEHIND |
| integration → lab | 63 | 1 | DIVERGED |
| release → integration | 2286 | 0 | AHEAD |
| main → research/rll-hybrid-mathematics-20261204 | 3 | 0 | AHEAD |

Refs observadas: main 99ecccfe2e10c12e4caab635fddbe0df1639ae35; lab 87b2f9da72ce2f500ebbb4c1e2ae9c9ccea59df4 (base PR1268); integration 9d6f7d74db4d66323420eb6947c9bff3f7d8658e; release 2cb3e3e88677ea9ac1f263377114b539db7bc47f. Contagens são de ancestrais, não quantidade de alterações semânticas. API retornou 300 caminhos nas grandes comparações; cobertura de diff integral não estabelecida. Lab/integration: 35 caminhos na comparação observada, incluindo seis workflows, gate de bifurcação, overlap S15, literatura e redshift drift; sem equivalência global. O lado integration→lab não justifica sobrescrever o commit exclusivo de integration.

Contratos declarados (não recontagem de árvore neste ciclo): 135/124/124/69. A evidência histórica 136/124/124/69 permanece datada. Main executa auto=transit_refactor para release/main, sua tabela ainda diz full_session; correção documental já existe em lab; forward-port pela topologia, sem duplicar. Lab já contém o produtor tools/rll_pipeline_reconciliation_gate.py; não importar cegamente auditor concorrente de #1265. Comparações, inventário, DAG e gates por branch devem manter refs imutáveis e distinguir drift de execução.

### PRs e risco
- [#1268](https://github.com/instituto-Rafael/relativity-living-light/pull/1268): work→lab correto, draft/HOLD. 13 workflows success no predecessor 28060c8531b512aac92879d4f2348437c0031972. Hotfix no sucessor 0078034371d8d95812463cfaa4d145b3ea7a592e (ver receipt em docs/research/RLL_RADIX_GENERATING_TRAJECTORY_V1.md na branch produtora); não transferir CI. 14 malformações rejeitadas e 10200 trajetórias assinadas verificadas por execução local das funções transcritas; completude da trajetória requer vínculo externo. Não publicar/mesclar automaticamente.
- [#1265](https://github.com/instituto-Rafael/relativity-living-light/pull/1265): HEAD a2651dfa51750bbbf129e1dde1bdaa2107ae9cbc, 19/22 success, 3 failures. Transit Tower job 143838705465 e Maturity V2 job 143838703673 falharam nas decisões de promoção; quality gate job 143838705709 falhou no WS01. Não resolver transição proibida relaxando o gate. Não confundir mergeable com autorizado.
- [#1247](https://github.com/instituto-Rafael/relativity-living-light/pull/1247): HEAD f3d0801f191c8a80acb4f98999946e917e3b2236, nenhuma execução pull_request encontrada; push=2 success/2 failure (dashboard UX e Android, jobs vazios na consulta, causa TOKEN_VAZIO). 16 arquivos, 11 commits; separar coorte etária, literatura e WS01; rotas work→lab, não main. O receipt MU_RLL_WS01_DYADIC_V2_INDEPENDENT_CHECK_20261130.json registra 33 linhas, 4096 painéis, max erro relativo uniforme 1.530850273969348e-5 e diádico 3.0556989606869015e-12 em reimplementação JS, sem execução Python produtor. Preservar tolerância rtol=1e-6/atol=0.001 Mpc e negativos v1; executar produtor v2 e CI em rota permitida antes de promoção.

### Hotfix S15 de linhagem (work→lab)
Defeito: fonte marcada STRUCTURAL_LIKELIHOOD_ONLY com lineage_groups=[] podia passar, e referências de risco malformadas provocavam exceções não tipadas. Grupos com whitespace podiam mascarar igualdade. Correção: bloquear grupos ausentes para ajuste estrutural, rejeitar espaços marginais, exigir referências de risco tipadas não vazias e distintas, rejeitar seleções inválidas. Manter empty lineage permitido para índice não observacional; preservar respostas válidas, estados e regras de covariância.
- Código 040654c735b5117afdf1c4769a1a618c118a599e; blob 92dc3216014fb409331f8ec7b78163cd3de1c34e.
- Testes 3c6594b079c3b1c89bcd4ee6bc865ab8d8316a4b; blob 9e43fe21515d937d87b5561fd64455c7e4e28cd5.
- Readback exato. Execução local do arquivo produtor reconstituído com Git blob idêntico ao remoto: 14 casos negativos e 5 decisões baseline em manifesto sintético (sem dados reais); todos passaram. Novos quatro métodos unittest adicionados, suíte integral/CI ainda não executados neste ciclo.
- Falsificador seguinte: alias semântico de nomes de linhagem ainda pode ocultar sobreposição; requer catálogo canônico de identidades/release, não inferência por nome. Covariância conjunta ainda ausente.

### Bifurcação física e próximos controles
Reusar data/governance/RLL_BRANCH_CONTRACT_V1.json: F=background fenomenológico, C=fluido efetivo conservado, I=interação, S=escalar/EFT, U=fluido unificado, G=gravidade modificada. F/C/I parciais; S/U/G sem fechamento. Não duplicar modelo adaptativo do branch de pesquisa: conciliar o diagnóstico de continuidade com C/I e o gate existente, mantendo F e null ΛCDM como controles. Antes de alteração física: receptor e Q_mu, estabilidade/perturbações, identifiabilidade, datasets congelados e teste independente; sem promoção de hipótese.
P0: maturidade e divergência de branches; execução WS01 produtor; covariância e proveniência; P1: reuso dos gates S15/FCISUG, redshift drift e diagnóstico adaptativo; P2: matemática formal como método, sem termo físico automático. Critério: cada delta deve possuir fonte/ref, versão, falsificador, teste negativo, evidência e readback; não reclassificar ausência como PASS. F_ok=topologia e PRs observadas, dois hotfixes e testes focados; F_gap=CI dos sucessores, diffs integrais, execução física, proteção do provedor e reconciliação semântica de commits; F_next=review work→lab e resolver WS01/rotas isoladamente. Rollback=deixar branches sem integração ou sucessor revisado. Zero merge, exclusão, alteração de permissões ou relaxamento de tolerância neste ciclo.


## Sucessor S2 — revisão adversarial multidisciplinar e reconciliação WS01/FCISUG (2026-12-04)

**μID:** MU-RLL-BRANCH-AUDIT-20261204-S2; predecessor S1 d09e06ede16e113fadedd133477ec3491687f5d5. claim_allowed=false; merge_allowed=false até os gates de cada PR. Revisão assistida por IA, não 80 pessoas consultadas, não revisão por pares. Escopo: fontes e controles já existentes; nenhuma nova hipótese física, rotina de dispatch, licença, credencial ou workflow. Fonte canônica GitHub; nenhuma cópia de corpus privado.

### 1. Matriz de 80 lentes de revisão (roteamento, não 80 pareceres executados)

Cada lente direciona um falsificador às trilhas existentes; não cria outra carteira de projetos. Estudos efetivamente realizados neste ciclo estão nas seções 2–5; demais lentes são verificações a aplicar quando houver inputs.

- 20 cosmologia contemporânea: (1) FLRW/normalização; (2) Friedmann; (3) continuidade; (4) energia escura; (5) matéria escura; (6) cosmografia; (7) redshift drift; (8) BAO/r_d; (9) SNe e nuisance; (10) cronômetros; (11) cronologia estelar; (12) lentes; (13) fσ8; (14) CMB; (15) recombinação; (16) neutrinos; (17) estrutura não linear; (18) escala de distância/H0; (19) seleção de modelo; (20) tensões entre sondas. Rota: F/C/I, WS01, likelihood comum e falsificação de perturbações, sem inferir BG→GR/CMB.
- 30 especialidades complementares: (1) análise real; (2) análise numérica; (3) álgebra linear; (4) cálculo diferencial; (5) cálculo integral; (6) EDO; (7) EDP; (8) geometria diferencial; (9) topologia; (10) teoria dos números; (11) combinatória; (12) grafos; (13) tensores; (14) análise harmônica; (15) informação; (16) codificação; (17) probabilidade; (18) inferência bayesiana; (19) estatística frequentista; (20) desenho experimental; (21) metrologia; (22) otimização; (23) identificabilidade; (24) análise de sensibilidade; (25) processamento de dados; (26) engenharia de software; (27) CI/reprodutibilidade; (28) proveniência; (29) segurança de schemas; (30) curadoria bibliográfica. Rota: tolerâncias WS01, equivalência E1/E2/E3, gates S15/FCISUG, Ω Math Explorer e contratos de maturidade.
- 20 perspectivas de formação científica distante/adjacente à cosmologia de fundo: (1) teoria quântica de campos; (2) EFT; (3) gravidade quântica; (4) informação quântica; (5) óptica quântica; (6) física de partículas; (7) física nuclear; (8) matéria condensada; (9) sistemas de muitos corpos; (10) termodinâmica estatística; (11) física de plasmas; (12) astrofísica estelar; (13) dinâmica galáctica; (14) objetos compactos; (15) ondas gravitacionais; (16) instrumentação astronômica; (17) espectroscopia; (18) geofísica; (19) sistemas complexos; (20) ciência da computação teórica. Rota: equivalência dimensional e dinâmica, testes de escala, conservação, observável e falsificador; analogia não é mecanismo físico.
- 10 física clássica: (1) mecânica newtoniana; (2) Hamiltoniana; (3) Lagrangiana; (4) gravitação; (5) fluidos; (6) ondas; (7) eletromagnetismo; (8) termodinâmica; (9) mecânica orbital; (10) transporte/difusão. Rota: invariantes de conservação, estabilidade, condições de contorno, limites e propagação; não presumir identidade entre ondas mecânicas e campos relativísticos.

Eixos aplicados ao conjunto: lexical (V2 e PASS não são identidades); semântico (branch Git != ramo físico; E1 != E2 != E3); ortogonal (quadratura adaptativa e diferenças analíticas independentes); transversal (proveniência S15→covariância→likelihood→identificabilidade; maturidade→CI→receipt); longitudinal (V1 negativo→dois sucessores→comparação atual; não sobrescrever história); adversarial (mutar requisitos, dados ausentes, labels e estados); integrativo (reutilizar produtor/gates FCISUG, não criar modelo paralelo). Nenhum score substitui veto duro.

### 2. PR #1268: CI do sucessor comprovada, revisão independente ausente

HEAD 0078034371d8d95812463cfaa4d145b3ea7a592e, base lab 87b2f9da72ce2f500ebbb4c1e2ae9c9ccea59df4, 13/13 runs success: Python 47419862770, Math Explorer 47419862825, Maturity V2 47419862782, Transit 47419862841, entre outros. Lista de reviews e threads vazia na consulta; status draft/HOLD observado. CI não prova completude externa da trajetória nem revisão humana; não importar aprovação anterior para outro HEAD. PR #1265 segue com falhas de rota/WS01, #1247 direcionada a main e mistura cronologia/literatura/WS01. Preserve separação e regras de promoção.

### 3. Colisão lexical/semântica WS01 V2 — não sobrescrever

- lab: data/contracts/rll_ws01_distance_integration_tolerance.v2.json, blob af23437e6b70ad17822efe2ff203379e43385bcf. V2 uniforme refinado: 16384/32768 painéis diretos, 33+18 linhas, exige monotonicidade/nulo. Arquivos tools/rll_ws01_distance_integration_tolerance.py e ..._v2.py consultados em lab retornaram 404; não inferir que não haja produtor alternativo. 
- PR1247: mesmo caminho e schema V2, blob c4bf14d51b37419fff88b707da22061be5e22193. V2 diádico: 4096 painéis, 33 linhas; produtor bac1122eb1a0bbc48a041948482d1b8b69263035 exige contrato com state/parent/algorithm/acceptance. O contrato lab usa status/predecessor/steps/tolerance; não é intercambiável.
- main e lab: rx/cosmology.py blob f60b5f895061b91f7f47913dde0952c5760d07a7 e rx/kernel.py blob a2092f63682e28a591b4e5f13ad27f5b078a5a6a idênticos nos dois refs consultados. V1 main blob 517be9c3a6baba3431e37313bfa59218761e0050; V1 gate falho preservado.

[E] Reimplementação Python independente das funções extraídas e protocolos declarados, referência adaptativa scipy.integrate.quad (epsabs=epsrel=1e-12 no integrando normalizado), tolerância contratual rtol=1e-6 / atol=0.001 Mpc, mesmas três configurações LCDM/RLL_NULL/RLL_PROBE, sem reajuste dos parâmetros. Não é execução integral dos produtores Python do repositório.

| Grid | Linhas | Falhas V1 | Falhas diádico | Falhas uniforme refinado | Máx erro rel direto uniforme 4096 vs logfine | Máx diádico 4096 vs logfine | Máx uniforme 32768 vs logfine |
|---|---:|---:|---:|---:|---:|---:|---:|
| replay | 33 | 3 | 0 | 0 | 1.530850273969348e-5 | 3.0555677810285913e-12 | 3.3841496368184803e-9 |
| ampliado | 51 | 9 | 0 | 0 | 5.629377241739458e-5 | 3.056646225919076e-12 | 1.166808273642427e-8 |

Máx erro relativo vs quad no grid 51: logfine 4.480560271286883e-14; uniforme 4096 5.629060356485877e-5; diádico 4096 3.09416879527421e-12; uniforme 32768 1.1668040490793042e-8. Distância monotônica e LCDM/RLL_NULL igualdade exata na reimplementação. Estimativa de erro absoluto da quad <=9.300e-10 Mpc (não é prova rigorosa de erro). O diádico usa 1/8 dos painéis diretos do uniforme refinado; não é benchmark de velocidade. Receipt JSON local SHA-256 9258c7d2539263e86ab9d9256003fc75cf079844d80afd1c778449d3da61ec68; dados sintéticos/paramétricos apenas, sem artefato bruto publicado. Os 18 pontos adicionais pertencem ao contrato lab e seu cruzamento com o método diádico é validação exploratória de robustez, não pré-registro independente do método diádico. Preservar V1 falho e ambos os métodos com identificadores distintos, sem copiar V2 por cima de V2; integrar só após produtor exato, contrato, teste negativo, receipt e rota permitida. A preferência de eficiência é condicional ao grid, não superioridade cosmológica.

### 4. FCISUG — falsificador físico da interpretação adiabática de C

Fonte: data/governance/RLL_BRANCH_CONTRACT_V1.json e tools/rll_growth_semantics_abc.py (blob e4fa3367f0820b0e73d663d8dd1a6429254f536e). Usar notação prime=d/dln(a) e b=a^-3. g=f+(1-f)b; g'=f'(1-b)-3(1-f)b; f'=f(1-f)/(a*w_t); f''=f'[-1+(1-2f)/(a*w_t)]; g''=f''(1-b)+6f'b+9(1-f)b. Para A>0, p_C/A=-g-g'/3, rho_C/A=g. Onde g' != 0, c_a^2=p'_C/rho'_C=-1-g''/(3g'). g'<=0 no domínio passado implica w_C>=-1, mas não estabelece estabilidade de perturbações.

[E] Verificação analítica comparada com diferenciação mpmath a 50 dígitos, zt=1, wt=0.3; diferença <1e-45 nos cinco pontos (não observação). Em unidades c=1:
| z | w_C | c_a^2 | q_s/A |
|---:|---:|---:|---:|
| 0 | -0.9655548043 | 2.145677343 | 0 |
| 0.5 | -0.2266584977 | 1.645024676 | -1.586852835 |
| 1 | 0.7530864198 | 0.798122066 | -11.666666667 |
| 1.5 | 0.3961825640 | -0.124259405 | -16.286121198 |
| 2 | 0.1090994180 | -0.168594527 | -8.647268282 |

Falsificador condicional: uma realização barotrópica adiabática simples em que a velocidade física de som seja c_a^2 não passa o critério 0<=c_s^2<=1 nesse fixture. Não refuta C genérico: c_a^2 não é necessariamente velocidade física de propagação; perturbações não adiabáticas e closure de rest-frame permanecem TOKEN_VAZIO. Em A=0 não interpretar divisão p/rho; o setor desaparece. Para I, Q_receiver=-Q_s é balanço formal, não equação dinâmica para receptor; deve preservar total conservação e não negatividade com condições iniciais/transferência covariante. F e C podem ser equivalentes no background, não em crescimento. S/U/G continuam abertas; não preencher com analogias quânticas/fractais. Não mudar pressão, priors, H(z), resultados ou promoção científica com base nesse fixture.

### 5. Hotfix FCISUG: o documento não pode decidir o que é obrigatório

Reproduzidos quatro falsos positivos no código anterior (blob 17ecf38237f385543553ca5e2c1c1208fcaf99be): lista de campos obrigatórios vazia + C vazio; global_gates substituído por {"unrelated":true}; E1 com semântica E3; omissão de EVIDENCE entre estados de comparação. Correção no produtor existente: constantes de campos, semântica e gates exigidos, rejeição de lacunas ausentes/malformadas, raízes inválidas e valores não textuais; nenhum contrato físico alterado.
- código commit 970ea69b4bfe0cbaccebf9a7dd44d6d21bcb44aa, Git blob f332548209152d622293fb5128d0c967ed36135f, SHA-256 local 39aed82990f2d5530ba46deab9d3077284c0acb3359ea10345bbdf9aee6512eb. Código Python local e remoto têm blob idêntico.
- testes adicionais no arquivo existente commit 67a72fe5b12d6215adbbdb5184cc7ec9a6fd1856, blob 2271660eac5d1d516f813c070cfd4cee02afad29; seis novos métodos de unittest sobre contratos canônicos. Readback exato.
- 12 métodos unittest locais executados sobre fixtures sintéticos (baseline, quatro bypasses, tipos inválidos e guardas anteriores): PASS_SCOPED; py_compile PASS. Suíte canônica integral e CI novo HEAD ainda não observadas. Não declarar aprovação de revisão externa.

### 6. Decisão por veto e ordem de fechamento

P0: 1268 confirmar review/estado antes de merge lab; S15+FCISUG abrir revisão na rota work→lab e testar HEAD; WS01 resolver colisão de identidade e executar produtor exato, não importar V2 cego; 1265/1247 manter bloqueadas para main. P1: testar C adiabático/closure e I receptor sem alterar background; covariância e sobreposição primeiro, likelihood comum depois; age cohort com delay >=0, incerteza conjunta, seleção e independência. P2: Ω7/Gabriel/radix como métodos formais, não termos físicos. F_ok=CI sucessor 1268 e três estudos locais delimitados (WS01, c_a^2, gate FCISUG); F_gap=review independente, CI novo HEAD, produtor WS01, inferência real, perturbações, reconciliação de DAG; F_next=PR work→lab e execução com receipts. Rollback=sucessor corretivo/reter branch; nenhuma exclusão, nenhum bypass, nenhum merge de main. A matriz de 80 lentes é um roteiro de cobertura, não certificação de 80 estudos terminados.
