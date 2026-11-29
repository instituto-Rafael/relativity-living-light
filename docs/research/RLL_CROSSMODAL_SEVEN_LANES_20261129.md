# RLL Crossmodal Ω — sete pistas independentes (2026-11-29)

Escopo: triagem científica de 28 proposições da sessão; nenhuma alegação biomédica, clínica, social ou cosmológica validada por estes arquivos.

## Produtores existentes reutilizados

- `docs/architecture/30_SEVEN_DIRECTION_SEMANTIC_MATRIX.md`: D1..D7, direções semânticas.
- `data/governance/RLL_HUMAN_SOCIETAL_SCIENCE_GATE_V1.json`: riscos humanos, privacidade e proibição de autoridade clínica.
- `data/contracts/rll_cross_domain_falsification_atlas.v1.json`: atlas anterior mantido íntegro.
- `data/contracts/rll_multilingual_semantic_compression_trial.v1.json`: piloto de compressão anterior não promovido.
- `PapersPub/09_language_entropy_formalism/data/TRANSFILAMENT_FEEDBACK_SCHEMA_V1.json`: alimentação e retroalimentação arquiteturais.

## Sete eixos paralelos

L1 fonologia/tradução; L2 Libras/comunicação visual; L3 gestos/observação; L4 sangue/proteômica; L5 homeostase/adaptação; L6 relações/emocionalidade; L7 limites RLL/cosmologia.

Cada linha do registro é uma hipótese *em teste*, nunca uma conclusão. É inválido inferir causalidade biológica a partir de similaridade matemática ou transferir resultados clínicos ao RLL-BG/GR/CMB. A afirmação `claim_allowed=false` é permanente neste piloto.

## Medidas e testes futuros (não executados)

- Linguagem: F0, duração, fricativas/oclusivas, percepção cega, informação em bits/s, retenção de âncoras factuais e pragmáticas.
- Libras: componentes manuais e não manuais e expressões linguísticas separadas das afetivas; consentimento explícito e coortes apropriadas.
- Comportamento: comparar cada gesto com tarefa/ambiente; falsificador de PNL por direção ocular.
- Biomarcadores: método, lote, coleta, jejum, idade, tratamentos, unidade, limites, confundimento e validação externa.
- Regulação: séries temporais, saturação, atraso, overshoot e efeito do ambiente; não presumir equivalência de escalas.
- Social: distinguir proximidade física em centímetros, afinidade reportada e tamanho da rede.
- Cosmologia: manter likelihood, covariância e critérios AICc/BIC/replicação separados; evidência biomédica não valida cosmologia.

## Privacidade, limites, retroalimentação

Nenhum exame, diagnóstico, identidade, vídeo ou dado pessoal deve entrar nesta rota pública. O corpus conversacional completo e exames individuais não foram inspecionados; cobertura desde o primeiro prompt permanece `TOKEN_VAZIO_CORPUS`. `ALIMENTACAO` só adiciona referência e pergunta a testar; `RETROALIMENTACAO` exige observação/falsificador e sucessor registrado. Registrar na projeção privada do Supabase apenas metadados após autorização de finalidade, sem copiar fontes clínicas. Preservar as políticas de copyright, licença e as regras de consentimento de cada estudo.

## Validação

`python tools/rll_crossmodal_gate.py` (biblioteca padrão) verifica sete pistas, 28 candidatos, referências não vazias, ausência de promoção e quatro ataques negativos. PASS_SCOPED = somente integridade do registro; sem CI, dados reais ou cálculos físicos.

## Rollback

O PR deve ter base `rll/lab` e head `work/*`, sem merge automático. Reverter o PR conserva todo conteúdo anterior.
