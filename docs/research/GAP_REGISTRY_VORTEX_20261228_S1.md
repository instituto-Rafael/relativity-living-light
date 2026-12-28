# REGISTRO DE LACUNAS — VORTEX / MATRIZ / ESPIRAIS / TORO

Data: 2026-12-28
Estado: GAP_AUDIT / APPEND_ONLY
claim_allowed: false
Escopo: Vortex S1, Parabola S2, artefatos RLL de geometria triangular/toroidal/840/Poincare, e registros de custódia gravados nesta sessão.
Limite: este inventário é completo para o escopo declarado; não afirma cobertura do corpus inteiro sem índice de cobertura.

## 0. Regra de transição epistemológica

UNKNOWN não é ausência silenciosa. A transição obrigatória é:

UNKNOWN → TOKEN_VAZIO_TIPADO → GAP_TYPED → TESTABLE → NOT_RUN/PASS_SCOPED/FAIL/BLOCKED → PROMOTABLE

- UNKNOWN: ainda não identificado.
- TOKEN_VAZIO_TIPADO: identificado, mas sem conteúdo suficiente.
- GAP_TYPED: sabemos qual informação ou procedimento falta.
- TESTABLE: critério e falsificador definidos.
- NOT_RUN: procedimento definido, ainda não executado.
- PASS_SCOPED: passou somente no domínio e escopo declarados.
- FAIL: contraexemplo ou teste negativo.
- BLOCKED: impedimento de autoridade, fonte, unidade ou segurança.
- PROMOTABLE: somente após evidência suficiente e readback.

Nunca fazer:

PASS_SCOPED → PASS_GLOBAL
DOCUMENTED → EXECUTED
SIMULATED → MEASURED
METAPHOR → EVIDENCE
ABSENT → FALSE
TOKEN_VAZIO → VALUE

## 1. Critério de urgência

- P0: impede definir estado, observável, reconstrução ou claim seguro.
- P1: impede execução/reprodução/falsificação.
- P2: impede custódia, integração, rollback ou publicação segura.
- P3: expansão, visualização ou generalização posterior.

## 2. Lacunas numeradas

| ID | domínio | estado | urgência | risco | lacuna e critério de saída |
|---|---|---|---|---|---|
| G001 | epistemologia | COBERTURA_NAO_EXAUSTIVA | P0 | alto | Definir exatamente quais fontes e artefatos compõem este inventário; sem isso, 'todos' não é verificável. Saída: Manifesto de escopo, raízes, data e lista de fontes. |
| G002 | proveniência | AUTORIDADE_NAO_MAPEADA | P0 | alto | Ligar cada afirmação a produtor, arquivo, commit, receipt ou mensagem de origem. Saída: Matriz claim→source→authority. |
| G003 | sequência | TOKEN_VAZIO_RECURRENCE | P0 | alto | A sequência R=[0,0,0,1,1,2,3,...] não possui regra geradora declarada. Saída: Recorrência formal ou classificação como sequência observada sem inferência. |
| G004 | sequência | CONVENCAO_INDICE_NAO_FIXADA | P0 | alto | Zero-based, one-based e fase angular ainda podem ser confundidos. Saída: Contrato único de indexação com exemplos. |
| G005 | identidade | GAP_TYPED_COLLISION | P0 | alto | F1=F2=1 não pode apagar índice, fase, origem ou evento. Saída: Teste de colisão e preservação de sequence_id,n. |
| G006 | matriz | DIMENSAO_E_ORDEM_NAO_FIXADAS | P0 | alto | M_F, M_R e M_L ainda não têm shape, ordem de linhas/colunas e dtype normativos. Saída: Schema matricial versionado e round-trip. |
| G007 | embedding | EMBEDDING_NAO_ESCOLHIDO | P0 | alto | Esfera, círculo, quadrado e triângulo são opções, não consequência da sequência. Saída: Comparação adversarial de embeddings com critério O. |
| G008 | geometria | F0_NAO_E_VOLUME | P0 | alto | F0=0 é valor da recorrência; V0 precisa ser independente e positivo quando a semente tiver volume. Saída: Separar valor discreto, volume e unidade. |
| G009 | dinâmica | EQUACAO_DE_ESTADO_AUSENTE | P0 | alto | O fluxo do Vortex ainda não tem campo, estado, lei de evolução ou observável. Saída: Definir X, Phi_t, O e horizonte H. |
| G010 | reconstrução | MEDIDA_DE_INFORMACAO_AUSENTE | P0 | alto | 'Mesmo volume informacional' não tem medida mu nem tolerância. Saída: Definir mu, distância e erro admissível. |
| G011 | topologia | POINCARE_NAO_TIPADO | P0 | alto | Poincare ball, seção/mapa de retorno e conjectura aparecem próximos, mas são objetos distintos. Saída: Tags e contratos separados. |
| G012 | física | VORTEX_FISICO_BLOQUEADO | P0 | alto | A geometria formal não mede um vórtice físico. Saída: Campo, unidades, equações, fronteiras, dados e incerteza antes de qualquer claim. |
| G013 | toro | PARAMETROS_SEM_UNIDADE | P1 | médio | R,r,u,v e convenções angulares precisam de unidade, domínio e orientação. Saída: Schema de parâmetros e validação de domínio. |
| G014 | projeção | COROA_NAO_E_SUPERFICIE | P1 | alto | A coroa é projeção/seção; não deve ser promovida a superfície do toro. Saída: Teste de dimensão e boundary claim. |
| G015 | geodésica | ERRO_DE_PROJECAO_NAO_MEDIDO | P1 | alto | Triângulos planos projetados na esfera formam aproximação, não tesselação exata geral. Saída: Medir erro angular, areal e radial. |
| G016 | bordas | COLAGEM_NAO_DEFINIDA | P1 | alto | Amarrar ponta com ponta requer relação de equivalência e orientação. Saída: Especificar quotient, seam, mapa e reversibilidade. |
| G017 | figura_oito | CURVA_NAO_TIPADA | P1 | médio | O oito pode ser projeção, lemniscata, seção ou torção; a escolha não está definida. Saída: Equação paramétrica e invariante. |
| G018 | pulso | MIN_MED_MAX_SEM_FUNCAO | P1 | alto | -30°,0°,+30° são posições propostas, não máximos físicos medidos. Saída: Definir função, unidade, domínio e critério de extremo. |
| G019 | ciclos_840 | SEMANTICA_DUPLA_DO_840 | P1 | alto | 840 angular e 840 modular têm ordem igual, mas significado não mapeado. Saída: Mapa explícito estado→ângulo e teste. |
| G020 | dinâmica | PARAMETROS_FISICOS_AUSENTES | P1 | alto | Massa, volume, fluido, viscosidade, gravidade e velocidade relativa ainda não formam um modelo. Saída: Vetor dimensional completo. |
| G021 | integração | TEMPO_E_INTEGRADOR_AUSENTES | P1 | alto | Não há passo temporal, método, tolerância ou controle de deriva para a dinâmica do Vortex. Saída: Benchmark de integração e erro. |
| G022 | observador | PERTURBACAO_NAO_TESTADA | P1 | alto | O papel da medição/observador foi descrito, mas não há modelo de back-action. Saída: Experimento de observação com controle. |
| G023 | reprodução | REPRODUCAO_INDEPENDENTE_AUSENTE | P1 | alto | Receipts existentes não equivalem a reprodução externa independente. Saída: Segundo ambiente/produtor e comparação de saída. |
| G024 | CI | RECEIPT_FORA_DO_CI_CANONICO | P1 | alto | O RLL registra receipt formal executado fora do CI canônico. Saída: Rodar verifier no workflow canônico. |
| G025 | numérico | TOLERANCIAS_NAO_UNIFICADAS | P1 | médio | Cada teste precisa declarar precisão, arredondamento e erro máximo. Saída: Contrato numérico comum. |
| G026 | adversarial | CONTROLES_NEGATIVOS_INCOMPLETOS | P1 | alto | Ainda faltam permutações, colisões, orientações invertidas, bases e projeções não injetivas. Saída: Suíte negativa F01–F10 executada. |
| G027 | round_trip | EXPANSAO_RECONSTRUCAO_NAO_EXECUTADA | P1 | alto | A representação comprimida ainda não foi reconstruída ponta a ponta para o Vortex. Saída: Encode→decode→comparação de estado. |
| G028 | custódia | ID_CANONICO_CROSS_SOURCE_AUSENTE | P2 | alto | Notion, Drive, GitHub, Undermind e Supabase não compartilham um μID único neste registro. Saída: Gerar μID e registrar relações. |
| G029 | integridade | HASH_CROSS_SOURCE_AUSENTE | P2 | médio | O registro Supabase foi salvo sem hash de conteúdo canônico. Saída: Calcular hash do payload e comparar réplicas. |
| G030 | GitHub | BRANCH_SEM_PR | P2 | médio | O documento está em branch de pesquisa e ainda não tem revisão/PR. Saída: Abrir PR somente após gates locais. |
| G031 | Notion | LINK_DE_PREDECESSOR_IMPERFEITO | P2 | médio | O readback exibiu predecessor com formatação quebrada em nome com underscore. Saída: Corrigir referência para URL ou texto seguro. |
| G032 | sincronização | RÉPLICAS_SEM_READBACK_CONJUNTO | P2 | alto | Cada destino foi confirmado individualmente, mas não há comparação byte/semântica entre réplicas. Saída: Cross-readback por μID, versão e hash. |
| G033 | rotas | PESQUISA_NAO_EXECUTADA | P2 | médio | Firecrawl, TinyFish, Data e SciSpace foram mantidos como rotas, sem pesquisa/validação nesta gravação. Saída: Definir pergunta e executar somente se gerar evidência necessária. |
| G034 | autoria | LICENCA_E_PROVENIENCIA_DO_DELTA | P2 | alto | O novo formalismo precisa declarar licença, autor, predecessores e separação de contribuições. Saída: Cabeçalho legal e matriz de autoria. |
| G035 | classificacao | ARTEFATO_NAO_PROMOVIDO | P2 | alto | Formalismo, hipótese, execução e evidência precisam continuar separados. Saída: Estados permitidos e gate de promoção. |
| G036 | privacidade | ESCOPO_DE_DADOS_NAO_REVISADO | P2 | médio | O registro atual parece matemático, mas o pipeline maior contém fontes privadas. Saída: Revisão de sensibilidade antes de replicação pública. |
| G037 | rollback | ROTA_DE_REVERSAO_NAO_TESTADA | P2 | alto | Há branch e append-only, mas rollback/readback entre destinos ainda não foi ensaiado. Saída: Teste de reversão sem apagar predecessores. |
| G038 | aceitacao | CRITERIOS_DE_FECHAMENTO_NAO_UNIFICADOS | P2 | alto | Não existe uma tabela única de PASS_SCOPED, NOT_RUN, FAIL e BLOCKED para todos os gates. Saída: Matriz de aceitação por teste. |
| G039 | governanca | PRODUTOR_CANONICO_NAO_DESIGNADO | P2 | alto | Não está fixado se RLL, Matemática, Undermind ou Supabase governa cada componente. Saída: Authority graph por componente. |
| G040 | mudanca | CHANGELOG_DO_VORTEX_AUSENTE | P2 | médio | A evolução do formalismo ainda não tem delta log próprio. Saída: Changelog append-only com predecessor/sucessor. |
| G041 | generalizacao | N_DIMENSIONAL_NAO_DEFINIDA | P3 | médio | A extensão a N graus/dimensões não especifica espaço, norma, operador ou observável. Saída: Definir família parametrizada e casos-limite. |
| G042 | informacao | VOLUME_GEOMETRICO_NAO_E_INFORMACAO | P3 | alto | Volume, área e volume informacional podem ser confundidos. Saída: Definir medidas separadas e relações permitidas. |
| G043 | topologia | ESFERA_TORO_NAO_EQUIVALENTES | P3 | alto | A característica de Euler impede equivalência global sem operação intermediária. Saída: Registrar projeção, corte, quociente ou carta local. |
| G044 | algebra | BHASKARA_PITAGORAS_NAO_ACOPLADAS | P3 | médio | Componentes b,c podem formar norma Euclidiana, mas não são automaticamente coeficientes da quadrática. Saída: Tipar variáveis e provar a transformação. |
| G045 | bases | MODULO_NAO_RESTAURA_FRACAO | P3 | alto | Trocar base pode terminar representação, mas módulo não transforma 1/3 em inteiro sem mudar o objeto. Saída: Teste de representação versus mudança semântica. |
| G046 | recursao | INFINITO_MATEMATICO_NAO_FISICO | P3 | alto | Nesting infinito é limite formal, não observação física. Saída: Separar limite, algoritmo finito e claim físico. |
| G047 | visualizacao | VISUAL_UNICA_NAO_IMPLEMENTADA | P3 | médio | Ainda não há visualização única com camadas, controles de fase e leitura de proveniência. Saída: Gerar SVG/plot reprodutível após modelo. |
| G048 | observavel | OBJETIVO_DE_MEDICAO_NAO_FIXADO | P0 | alto | Sem observável O não há teste de equivalência nem compressão suficiente. Saída: Escolher O antes da implementação. |
| G049 | seguranca | CLAIM_BOUNDARY_NAO_AUTOMATIZADA | P1 | alto | O bloqueio físico está documentado, mas não há gate automático impedindo promoção textual. Saída: Validador que falha em claim físico sem evidência. |
| G050 | priorizacao | DEPENDENCIAS_NAO_ORDENADAS | P0 | alto | Executar visualização antes de tipagem e dinâmica aumenta risco de reificação. Saída: DAG de execução P0→P1→P2→P3. |

## 3. Itens já observados como não-lacuna local

- A parametrização padrão do toro e a relação projeção-corona já têm derivação formal no RLL.
- O núcleo h=sqrt(3)/2 e relações de 30°/60° já têm suporte matemático delimitado.
- As construções de ordem 840 já foram separadas semanticamente; a equivalência de ordem não foi promovida a equivalência de significado.
- O RLL já registra explicitamente: esfera != toro; geometria formal != vórtice físico; Poincare ball != return map != conjectura.
- A1/A2 do pêndulo já falsificaram energia total + entropia energética como estado suficiente.
- O registro Vortex foi gravado em Notion, Drive, Undermind e branch GitHub; Supabase recebeu registros correspondentes.

## 4. Urgências executáveis

P0-1 — Fixar O, H, Phi_t e R.
P0-2 — Definir R ou mantê-la como sequência observada sem recorrência.
P0-3 — Fixar schema de matriz, índice e vetor.
P0-4 — Definir medida de informação e teste de round-trip.
P0-5 — Fixar authority graph e μID cross-source.
P0-6 — Bloquear claims físicos automaticamente.

P1-1 — Implementar F/R/L e colisões de índice.
P1-2 — Implementar embeddings comparáveis.
P1-3 — Implementar toro, seção, projeção e identificações de borda.
P1-4 — Executar F01–F10 com tolerâncias.
P1-5 — Rodar no CI canônico.
P1-6 — Reproduzir em segundo ambiente.
P1-7 — Medir observador e perturbação.

P2-1 — Calcular e comparar hashes.
P2-2 — Corrigir links de predecessor.
P2-3 — Criar PR de revisão, sem merge automático.
P2-4 — Ensaiar rollback.
P2-5 — Atualizar changelog e matriz de aceitação.

P3-1 — Gerar visualização SVG reprodutível.
P3-2 — Integrar N dimensões, Bhaskara/Pitágoras e bases apenas como módulos tipados.
P3-3 — Separar limites infinitos de execução finita.

## 5. Ordem sem regressão

1. Não alterar predecessores.
2. Executar P0 antes de qualquer visualização ou claim.
3. Criar testes negativos antes de otimizar.
4. Manter cada resultado com estado e receipt.
5. Promover somente PASS_SCOPED.
6. Fazer readback cross-source.
7. Abrir PR; não mesclar sem revisão.
8. Se qualquer gate falhar, criar sucessor de correção e preservar o anterior.

## 6. Fechamento R3

F_ok: 50 lacunas foram tipadas, numeradas, priorizadas e ligadas a critérios de saída.
F_gap: a maioria ainda não foi executada; o inventário não é prova de resolução.
F_next: iniciar P0-1 a P0-6 como pacote de fundação.
Estado final: GAP_TYPED / claim_allowed=false.
