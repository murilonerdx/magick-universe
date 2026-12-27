---
name: renderizar
description: Render final 1080p retomável, em segundo plano, com montagem e conferência.
---

Entrada: `$ARGUMENTS` = pasta do curta e formato(s). Padrão: `serie/ep01/curta`, 16x9 e depois 9x16.

1. Só comece com `verificar.mjs` aprovado, som OK e prévia vista.
2. `node estudio/renderizar.mjs <curta> <formato>` **em segundo plano**. Cerca de 2 s por quadro: 60 s de filme levam uns 50 min. Um formato por vez, porque a CPU já fica cheia.
3. Parou no meio? O mesmo comando continua do último plano pronto. Mudou um plano só: `--so nome-do-plano`. Só use `--so` se a mudança não afeta os outros planos.
4. `python3 estudio/conferir.py renders/<nome>.mp4 <curta> --folha renders/folha-<formato>.jpg` e olhe a folha.
5. Reprovou: conserte a causa e meça de novo. Nunca mexa no limite do teste.
