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
