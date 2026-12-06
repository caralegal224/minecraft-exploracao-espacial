# Exploração Espacial — add-on para Minecraft Bedrock

Add-on de exploração espacial feito aos poucos, versão por versão.
Funciona no Minecraft Bedrock (celular, tablet, console e Windows) 1.21.90 ou mais novo, sem experimentos ativados.

## Conteúdo atual (v0.2.4)

| | Nome | Detalhes |
|---|---|---|
| Bloco | **Meteorito** | Rocha com veios incandescentes, brilha fraco. Aparece sozinho pelo mundo. Quebrado, solta 1–3 Fragmentos Estelares |
| Item | **Fragmento Estelar** | Material base das receitas. Segurando na mão, funciona como **detector de meteoritos** |
| Armadura | **Capacete Espacial** | Dá visão noturna e respiração aquática enquanto vestido |
| Veículo | **Foguete** | Toque para embarcar (câmera vai pra terceira pessoa). Joystick pra frente voa na direção do olhar; sem joystick fica parado no ar. Agache para sair |
| Mob | **Alienzinho** | Visitante de traje espacial. Aparece em cima de meteoritos perto de você, anda à toa, vira a cabeça pra te olhar e foge quando apanha |

### Receitas (mesa de trabalho)

```
Capacete Espacial        Foguete
F I F                    . F .
I V I                    I V I
                         I F I
F = Fragmento Estelar   I = Barra de ferro   V = Vidro
```

Meteoritos só aparecem em **terreno gerado depois** de instalar a v0.2.0: explore áreas novas ou crie um mundo novo.
No Criativo, pesquise "meteorito", "estelar", "capacete", "foguete" ou "alienzinho".

## Download

Todas as versões ficam na pasta [`downloads/`](downloads/). A mais recente:
**[ExploracaoEspacial-v0.2.4.mcaddon](downloads/ExploracaoEspacial-v0.2.4.mcaddon)**
(abra o link e toque em *Download* / *View raw*).

## Como instalar no celular (Android)

1. Baixe o arquivo `.mcaddon` da pasta `downloads/`.
2. Abra pelo **ZArchiver**: toque rápido no arquivo, depois na **setinha ↗** ao lado de "Exibir", e escolha **Minecraft**.
3. Se o arquivo baixar como `.mcaddon.txt`, renomeie no ZArchiver (toque e segure → Renomear) tirando o `.txt` do final. O arquivo certo tem poucos KB; se for bem maior, foi baixada a página do GitHub e não o arquivo.
4. No mundo, ative **Exploração Espacial** em *Pacotes de Comportamento* (o de recursos vem junto).

Ao atualizar para uma versão nova, basta importar o arquivo novo: a versão maior substitui a antiga.

## Estrutura do projeto

```
packs/BP/     pacote de comportamento (o que as coisas fazem)
packs/RP/     pacote de recursos (texturas, modelos, animações, nomes)
tools/texturas.py   desenha as texturas em pixel art
tools/build.py      valida os JSON e gera dist/*.mcaddon
downloads/          cópia do .mcaddon de cada versão publicada
VERSION             versão atual (copiada para os manifest.json no build)
CHANGELOG.md        o que mudou em cada versão
```

Para gerar o add-on:

```bash
python3 tools/texturas.py
python3 tools/build.py
```

Requer Python 3 e Pillow (`pip install pillow`).
