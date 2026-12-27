# Referências pesquisadas

## Rigs gratuitos (pesquisa de 27/12/2026)

| Rig | Licença | O que tem | O que falta para nós | Veredito |
|---|---|---|---|---|
| **Luma, rig próprio** (`estudio/motor`) | nossa | pé travado no chão, rosto, piscada, boca guiada pela voz, capa e chapéu com atraso, roda no navegador | poucas ações prontas | **protagonistas** |
| [KayKit Adventurers](https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0) | CC0 (conferida no `LICENSE.txt`) | mago, ladina, cavaleiro e bárbaro; 76 animações: magia, sentar, deitar, luta | rosto parado: não fala, não pisca | **figurantes** |
| [Quaternius Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html) | CC0, segundo a página de download | mais de 120 movimentos num esqueleto humano; 45 na versão grátis | precisa adaptar ao nosso corpo; sem rosto | fonte de **movimentos** |
| [Kenney Blocky Characters](https://opengameart.org/content/blocky-characters) | CC0, segundo a página | 18 visuais e 27 animações, em blocos | corpo simples, sem rosto | reserva para multidão |
| [Blender Studio: Storm](https://studio.blender.org/characters/storm), [Snow](https://studio.blender.org/characters/snow/), [Rain](https://studio.blender.org/characters/rain/v1/) | CC-BY (exige crédito) | os melhores rostos gratuitos | feitos só para Blender, outro estilo; Storm pede Blender 5.0 | outra série, em 3D liso |
| Rigs de Minecraft para Blender | variam | visual clássico | muitos usam textura da Mojang | **não usar** |

Medido aqui (`cenas/compara_rigs.js`): deslize máximo do pé de apoio, por quadro, em blocos.

| Rig | Andar | Correr |
|---|---|---|
| Luma | 0,0025 | 0,0025 |
| KayKit | 0,019 a 0,032 | 0,012 a 0,031 |

No KayKit a medida usa a melhor velocidade constante para cada ciclo; com o nosso travamento de pé por cima, ele melhora.

## História
- Leitura fria: um leitor que não conhece a série recebe só o que se vê e ouve. Mudou o curta: "Já vou, tia", "Falta uma" e "Ele está... cantando?" só faziam sentido para quem leu o roteiro.
- Cenas ligadas por "por isso" e "mas", nunca só por "e depois".

## Técnica
- HyperFrames move a cena pelo evento `hf-seek`; espera `window.__hf.buildReady`.
- Clarões: no máximo 3 por segundo, regra comum de fotossensibilidade (WCAG 2.3.1).
- Volume: −15 LUFS, entre o padrão de YouTube e o de redes verticais.
