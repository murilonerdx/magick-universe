---
name: revisar
description: Revisão independente do vídeo pelo agente crítico, com notas de história, animação, imagem e som.
---

Entrada: `$ARGUMENTS` = vídeo e roteiro.

1. `python3 estudio/conferir.py <video> <curta>`: precisa estar APROVADO.
2. Chame o agente `critico` com **só** o caminho do vídeo, o do roteiro e uma pasta temporária. Não conte o que você acha, o que já foi consertado nem a nota que espera.
3. Confira cada problema citado olhando o quadro. Problema real: conserte a causa, renderize o plano (`--so`) e chame um crítico **novo**.
4. Aprovado = as quatro notas em 8 ou mais, com justificativa. Grave as notas em `serie/epNN/entrega/critica.md`, inclusive as ruins.
