# Referências pesquisadas

## Rigs gratuitos (pesquisa de 27/12/2026)

| Rig | Licença | O que tem | O que falta para nós | Veredito |
|---|---|---|---|---|
| **Luma, rig próprio** (`estudio/motor`) | nossa | versão 2, arredondada: tornozelo e pé que rola, quadril separado, mãos, rosto com pálpebra, sobrancelha, dentes e língua, boca guiada pela voz, capa e chapéu com atraso | poucas ações prontas | **protagonistas** |
| [KayKit Adventurers](https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0) | CC0 (conferida no `LICENSE.txt`) | mago, ladina, cavaleiro e bárbaro; 76 animações: magia, sentar, deitar, luta | rosto parado: não fala, não pisca | **figurantes** |
| [Quaternius Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html) | CC0, segundo a página de download | mais de 120 movimentos num esqueleto humano; 45 na versão grátis | precisa adaptar ao nosso corpo; sem rosto | fonte de **movimentos** |
| [Kenney Blocky Characters](https://opengameart.org/content/blocky-characters) | CC0, segundo a página | 18 visuais e 27 animações, em blocos | corpo simples, sem rosto | reserva para multidão |
| [Blender Studio: Storm](https://studio.blender.org/characters/storm), [Snow](https://studio.blender.org/characters/snow/), [Rain](https://studio.blender.org/characters/rain/v1/) | CC-BY (exige crédito) | os melhores rostos gratuitos | feitos só para Blender, outro estilo; Storm pede Blender 5.0 | outra série, em 3D liso |
| Rigs de Minecraft para Blender | variam | visual clássico | muitos usam textura da Mojang | **não usar** |

Medido aqui (`cenas/compara_rigs.js`): deslize máximo do pé de apoio, por quadro, em blocos.

| Rig | Andar | Correr |
|---|---|---|
| Luma v2 | 0,00000004 | 0,00000004 |
| KayKit | 0,019 a 0,032 | 0,012 a 0,031 |

No KayKit a medida usa a melhor velocidade constante para cada ciclo; com o nosso travamento de pé por cima, ele melhora.

## História
- Leitura fria: um leitor que não conhece a série recebe só o que se vê e ouve. Mudou o curta: "Já vou, tia", "Falta uma" e "Ele está... cantando?" só faziam sentido para quem leu o roteiro.
- Cenas ligadas por "por isso" e "mas", nunca só por "e depois".

## Técnica
- HyperFrames move a cena pelo evento `hf-seek`; espera `window.__hf.buildReady`.
- Clarões: no máximo 3 por segundo, regra comum de fotossensibilidade (WCAG 2.3.1).
- Volume: −15 LUFS, entre o padrão de YouTube e o de redes verticais.

## Virada para o Blender
Personagem esculpido por código (blocos ou arredondado) não convenceu o dono do projeto duas vezes. Regra nova: **personagem vem pronto de artista, com licença livre; o estúdio cuida de atuação, cenário, luz, câmera, efeitos, som e montagem.**
- Sprite (Blender Studio, CC-BY): 15 animações prontas, rosto completo. A caminhada `ANI-Sprite_Walk` avança de verdade: 0,0068 m por quadro em -Y, até o quadro ~200, com pé plantado.
- Rosto: `ACT-MouthCorner.L/R` x+ (R espelhado) sobe o canto, y- alarga; `Jaw` rotação x abre; olhar: mire `TGT-Eye.L` e `TGT-Eye.R` em separado, com ~18 graus de abertura para fora (alvo único deixa vesgo), e deixe a cabeça (`FK-Head`) fazer o giro maior; `MSTR-Eyebrow` y sobe. Não use `animation_data_clear()`: apaga os controles do rosto.
- Custo: 960x540, 16 amostras, 4 núcleos: cerca de 25 s por quadro. Sem placa de vídeo, 1 min de filme leva cerca de 10 h; com GPU cai muito.
- Ajuste por cima de uma animação pronta: aplique o quadro, solte a ação (`action=None`) e só então mexa nos ossos; senão o render recalcula e apaga.
- A caminhada original troca de pose a cada 2 quadros. Com câmera em movimento, troque a interpolação CONSTANT por BEZIER.
