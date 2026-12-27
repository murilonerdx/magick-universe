---
name: novo-episodio
description: Cria um episódio ou curta novo, da ideia ao roteiro aprovado na leitura fria. Use com um tema, por exemplo "/novo-episodio terror, 60 s, o poço que responde".
---

Entrada: `$ARGUMENTS` (tema, duração, público). Faltou algo? Use 60 s, livre para todos, e siga.

1. Leia `serie/biblia.md` e `serie/temporada-1.md`. Se for outra série ou tema, crie uma pasta própria e uma bíblia de uma página.
2. Escolha o próximo número: `ls serie`. Crie `serie/epNN/`.
3. Chame o agente `roteirista`: frase da história, três aberturas, escolha, tabela de planos e, para cada fala, *a quem | por que agora | o que muda*. Salvar em `serie/epNN/roteiro.md`.
4. **Leitura fria (obrigatória):** abra um agente novo, sem ferramentas, e envie só o que se vê e ouve, em ordem, sem nome de arquivo nem explicação. Peça: reconte a história; a quem e por que cada fala; o que ficou confuso; notas de clareza e de vontade de continuar.
5. Nota menor que 8, ou história recontada errado: volte ao passo 3 com as frases do leitor. Não discuta com o leitor.
6. Só então grave vozes (até 1.000 créditos por episódio) e chame `storyboard`, `cenografo`, `animador`, `luz-e-efeitos` e `som`. Dois agentes nunca no mesmo arquivo ao mesmo tempo.
7. Termine com `/previa`.
