---
name: previa
description: Gera a prévia com som em meia resolução e uma folha de quadros. Use para ver o curta rápido antes do render final.
---

Entrada: `$ARGUMENTS` = pasta do curta, formato e faixa de quadros opcional. Padrão: `serie/ep01/curta 16x9`.

1. `node estudio/verificar.mjs <curta>`: reprovou, conserte a causa antes de seguir.
2. `node estudio/eventos.mjs <curta> renders/eventos.json && python3 <curta>/som.py renders/eventos.json renders/som-curta.wav`. Toda voz precisa dizer OK.
3. `node estudio/previa.mjs <curta> <formato> .5 [q0-q1]` em segundo plano (4 navegadores em paralelo; 60 s de filme = 3 min). Para testar um trecho, passe a faixa.
4. Filme inteiro: `python3 estudio/conferir.py renders/previa-<nome>.mp4 <curta> --folha renders/folha.jpg`. **Abra a folha e olhe.**
5. Mostre a prévia à pessoa e diga, em palavras simples, o que está bom e o que vai mudar.
