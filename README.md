# Exploração Espacial — add-on para Minecraft Bedrock

Add-on de exploração espacial feito aos poucos, versão por versão.
Funciona no Minecraft Bedrock (celular, tablet, console e Windows), sem experimentos ativados.

## Conteúdo atual (v0.1.0)

| | Nome | Detalhes |
|---|---|---|
| Bloco | **Meteorito** | Rocha com veios incandescentes, brilha fraco. Quebrado, solta 1–3 Fragmentos Estelares |
| Item | **Fragmento Estelar** | Material base para as próximas versões |
| Mob | **Alienzinho** | Pequeno visitante de traje espacial. Anda à toa, vira a cabeça pra te olhar, foge quando apanha e pode soltar fragmentos |

No modo Criativo, pesquise "meteorito", "estelar" ou "alienzinho". O mob aparece pelo **Ovo Gerador de Alienzinho**.

## Download

Todas as versões ficam na pasta [`downloads/`](downloads/). A mais recente:
**[ExploracaoEspacial-v0.1.0.mcaddon](downloads/ExploracaoEspacial-v0.1.0.mcaddon)**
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
