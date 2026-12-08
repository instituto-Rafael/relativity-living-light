# RLL — Trajetória geradora racional e geométrica V1

Direção conceitual: Rafael Melo Reis / RAFAELIA. Formalização e implementação assistidas por IA, 2026-12-04. Identidades matemáticas clássicas não são reivindicadas como invenção. Licenciamento conforme LICENSE.md; nenhuma alteração de licença de software. claim_allowed=false; publication_effect=NONE (sem promoção científica).

## Fonte e limite

Predecessor local: tools/math/multibase_octice_roots_v2.py; contrato data/contracts/multibase_octice_protocol_v2.yml. A extensão preserva o caminho gerador e não substitui o cálculo multibase/CRT existente. Dois probes sintéticos anteriores (7.255 e 28.006 asserções) foram relatados pelo operador em Termux e reproduzidos em ambiente Python local; não são evidência de execução deste código no aparelho. Sem corpus privado, credenciais ou dados de observação.

## Geração e prova

Se q>0, p inteiro, b_i inteiro >=2: B_0=1, (A_0,r_0)=divmod(p,q).
B_i=B_(i-1)*b_i; (d_i,r_i)=divmod(b_i*r_(i-1),q); A_i=b_i*A_(i-1)+d_i.

Invariante: p*B_i=q*A_i+r_i, 0<=r_i<q. Multiplicando a identidade anterior por b_i e substituindo a divisão euclidiana prova-se por indução a identidade em todo prefixo. Portanto p/q=A_i/B_i+r_i/(q*B_i), sem arredondamento. Inversa com b_i,d_i: A_(i-1)=(A_i-d_i)/b_i, r_(i-1)=(r_i+q*d_i)/b_i, com divisibilidade exata. A expansão termina quando q divide p*B_i; zeros posteriores podem representar passos planejados, não dígitos necessários.

Para 1/3 em base 10, A_n=(10^n-1)/3 e r_n=1. Dez transições, onze estados. Bases 3 e 30 terminam no primeiro passo; 10 e 31 mantêm resto 1. O número de expressões não determina a base. No grafo aditivo, D=mmc dos denominadores reduzidos; D*p/q é inteiro. Multiplicação pode exigir nova escala (1/3)^2 não é múltiplo inteiro de 1/30. A ordem dos operandos permanece explícita.

## Imersão geométrica declarada

Escolha experimental (não inerente à fração): cada dígito d corresponde a d rotações de 60 graus e raio 1/B_i. Coordenadas inteiras no reticulado triangular: T(u,v)=(-v,u+v), inversa (u+v,-u). Norma quadrática u²+uv+v² preservada por T; raio separado, logo distância física não é presumida constante. A fase mod6 e o quociente de voltas são preservados. Igualdade de valor final não implica igualdade de trajetória. Curvatura, geodésica e ligação à cosmologia exigem métrica, unidades e dados independentes.

## Gates, falsificadores e controle

- Gerador incremental comparado à forma fechada divmod(p*B_i,q), e racional exato independente via Fraction.
- 10.200 trajetórias assinadas (q=1..100, p=-q..q, sete radices), 1.681 pontos de reticulado, casos finitos/periódicos, adulteração de campos, remoção de estado, booleano inválido, zero no denominador.
- Contraexemplo de colapso: dez parcelas 1/3 versus uma parcela 10/3; soma igual, caminhos distintos.
- Sem tolerância em identidades inteiras. Qualquer divergência impede o gate. Benchmark e generalização física não executados.
- Referência acadêmica de contexto: Mixed radix numeration bases: Horner's rule, Yang-Baxter equation and Furstenberg's conjecture, arXiv:2405.19798. Referência temática, não revisão integral nem prova de originalidade.

## Reproduzir

    python -m unittest discover -s tests -p test_radix_trajectory_v1.py -v
    python tools/math/radix_trajectory_v1.py --out-dir artifacts/omega-math-explorer/radix_trajectory_v1

O workflow Omega já existente executa e sela report.json/receipt.json por SHA-256. Validação local de sete métodos unittest concluída; CI do HEAD e revisão independentes permanecem pendentes até consulta do provedor. Rollback: manter PR não mesclada ou sucessor revisado, sem apagar predecessores. Não altera parâmetros cosmológicos, dados, permissões ou secrets.


## Sucessor de controle adversarial — 2026-12-04

MU-RLL-RADIX-FAILCLOSED-20261204-S2; predecessor PR #1268 HEAD 28060c8531b512aac92879d4f2348437c0031972 (13 workflows success observados no HEAD predecessor, não transferíveis ao sucessor).
Defeito: verify indexava chaves sem testar estrutura; JSON null, registros sem campos ou estados não-lista causavam exceções em vez de False. Correção mínima: validação de tipo/estrutura antes da aritmética, sem modificar identidades, geração, métrica, workflows, limites ou cosmologia. Código b3b655c2440149d7455f5383730c963f9a03b748, blob aecb727ef084ee9bec072fc6cf176a9545ff212a; testes d0847304f07bd541e9cc252e1270f4be725417ed, blob 71a286eec5478862093ad72f12899832b5da0357; readback exato.
Execução Python local de generate/verify transcritas do patch: 14 entradas malformadas rejeitadas, 10200 trajetórias assinadas com checagem Fraction independente preservadas, radix vazio válido. Não executado localmente o arquivo integral/CI; novo HEAD requer seus próprios receipts.
Limite: prefixo matematicamente válido não prova completude de uma trajetória originalmente planejada. Para custódia integral, vincular externamente a sequência de radices esperada e digest do artefato; não confundir verify com prova de autenticidade.
F_gap=CI novo HEAD, revisão independente, completude externa; F_next=gate existente Omega e maturidade work→lab. Rollback=sucessor revisado mantendo predecessor; claim_allowed=false.
