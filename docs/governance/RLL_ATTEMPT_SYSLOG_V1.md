# RLL attempt syslog V1 — rascunho antes da escrita

Estado: `IMPLEMENTED_UNTESTED` no repositório até readback e CI do HEAD exato. Efeito científico: nenhum. `claim_allowed=false`.

Este contrato complementa `docs/yml/SYSLOG_HUMANO_RLL.md` (mensagens humanas). Cada tentativa operacional tem um registro pequeno com fonte/ref, autoridade, rota, ação, estado, lacuna tipada, evidência referenciada, rollback, próximo passo e predecessor. Não copiar dados privados, transcrições ou artefatos para o log. A fonte continua em seu produtor.

## Uso local (Python 3, inclusive Termux)

```sh
python3 tools/rll_attempt_syslog.py draft \
  --log-dir "$HOME/rll-attempts" --event-id RLL-20270102-S1 \
  --source-ref 'GitHub:rll/lab@HEAD_CONFERIDO_NA_FONTE' \
  --authority RLL --route 'AGENTS>START_HERE>CURRENT_STATE>RLL' \
  --action 'inspecionar execução' --state NOT_RUN \
  --gap-kind NOT_RUN --gap-detail 'execução no dispositivo pendente' \
  --rollback 'registrar sucessor que desative a rota' \
  --next-action 'executar gate local' > "$HOME/rll-S1.draft.json"

# Rever o rascunho e confirmar se as referências correspondem à fonte atual.
python3 tools/rll_attempt_syslog.py append \
  --log-dir "$HOME/rll-attempts" --draft "$HOME/rll-S1.draft.json"
python3 tools/rll_attempt_syslog.py verify --log-dir "$HOME/rll-attempts"
```

Substitua `HEAD_CONFERIDO_NA_FONTE` pelo SHA completo observado antes de executar. O `draft` não grava no diretório de eventos (o redirecionamento do exemplo grava um arquivo temporário escolhido pelo operador). O `append` é explícito: confere todos os predecessores sob bloqueio local, rejeita um rascunho obsoleto, publica `000001.json`, `000002.json` etc. sem substituir eventos, sincroniza e relê os bytes. Um `FAIL` gera um sucessor; nenhuma correção edita o registro anterior. Guarde o rascunho fora do diretório do log. A operação é local: não escreve em GitHub, Drive, Supabase nem Notion.

## Semântica e gates

- Estados aceitos: `PROPOSED`, `NOT_RUN`, `BLOCKED`, `IMPLEMENTED_UNTESTED`, `PASS_SCOPED`, `FAIL`. Não há `PASS_GLOBAL` nem promoção automática.
- Lacunas aceitas: `NONE`, `UNKNOWN`, `ABSENT`, `EMPTY`, `FALSE`, `NOT_RUN`, `FAILED`. O detalhe é obrigatório quando a lacuna não for `NONE`.
- `PASS_SCOPED` exige ao menos um localizador de evidência, mas o programa **não valida** seu conteúdo. Um hash íntegro prova somente a integridade dos metadados gravados. Não prova o experimento, a fonte, autoria, ACL ou claim.
- `source_ref` e `authority` são fornecidos pelo operador e devem ser conferidos; `supersedes` é opcional e não apaga o predecessor. Todo evento mantém `claim_allowed=false`.
- Escrita requer disco local com `flock`, criação exclusiva, hard link e `fsync`. Não usar o diretório em um mount remoto sem testar essas garantias. Um arquivo `.pending-*` após falha exige investigação; o verificador falha fechado e não descarta a tentativa silenciosamente.
- Metadados podem conter referências sensíveis: escolha um diretório privado, modo de arquivo `0600`, e não inclua texto bruto do corpus. O SHA-256 não é assinatura nem selo temporal independente.

## Verificação e recuperação

`python3 -m unittest discover -s tests -p 'test_rll_attempt_syslog.py' -v` executa o ciclo real da CLI e os controles negativos: rascunho sem escrita, readback e hash de bytes, sucessor preservando primeiro evento, rascunho vencido, ID duplicado, adulteração, falso `PASS_SCOPED` sem evidência e symlink. CI usa apenas stdlib Python, com permissão de leitura no repositório.

Se `verify` falhar, preserve arquivos e a saída do erro. Reconcilie a fonte e publique um sucessor somente quando o encadeamento puder ser reconstruído; não edite ou apague o evento de evidência. Rollback da adoção: deixar de usar esta rota e registrar o motivo em sucessor; os eventos históricos ficam disponíveis.

R3: `F_ok` = rascunho, escrita local e readback quando observados; `F_gap` = execução externa, origem de locadores e autorização não verificadas pela CLI; `F_next` = testar no produtor/ambiente exato e anexar o receipt de escopo.
