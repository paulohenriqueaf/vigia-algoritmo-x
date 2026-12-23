# vigia-algoritmo-x

**PT:** um vigia do algoritmo do X. De hora em hora, o GitHub Actions compara o último commit de [xai-org/x-algorithm](https://github.com/xai-org/x-algorithm) com o `estado.txt`. Se mudou, chama uma tarefa do Claude, que lê o código e explica o que muda para quem posta. Sem novidade, o Claude não é acionado.

**EN:** a watcher for the X algorithm. Every hour, GitHub Actions compares the latest commit of [xai-org/x-algorithm](https://github.com/xai-org/x-algorithm) with `estado.txt`. When it changes, it calls a Claude scheduled task, which reads the diff and explains what it means for people who post. If nothing changed, Claude is never called.

## Como ligar / Setup

1. Copie este repositório. / Copy this repository.
2. No Claude, crie uma tarefa com gatilho de API ([documentação](https://code.claude.com/docs/en/routines#add-an-api-trigger)). O texto da tarefa precisa citar o bloco `routine-fire-payload`, que traz os dois commits e o diff. / In Claude, create a task with an API trigger. Its prompt must mention the `routine-fire-payload` block, which carries both commits and the diff.
3. Em Settings > Secrets and variables > Actions, crie `CLAUDE_FIRE_URL` e `CLAUDE_FIRE_TOKEN`. Nunca ponha o token num arquivo. / Create both secrets there. Never put the token in a file.
4. Em Actions > vigia, clique em Run workflow. O log deve dizer "Nada novo." ou "Claude avisado". / Run the workflow once and check the log.

## Bom saber / Good to know

- O commit só é guardado depois que o Claude aceita a chamada. Se falhar, ele tenta de novo na hora seguinte. / The commit is saved only after Claude accepts the call, so a failure is retried an hour later.
- Para testar de verdade, volte o `estado.txt` para um commit antigo. / For a real test, set `estado.txt` to an older commit.

Projeto independente, sem ligação com o X nem com a Anthropic. / Independent project, not affiliated with X or Anthropic.
