# Exploração Espacial — add-on para Minecraft Bedrock

Add-on de exploração espacial feito aos poucos, versão por versão.
Funciona no Minecraft Bedrock (celular, tablet, console e Windows) 1.21.90 ou mais novo, sem experimentos ativados.

## Conteúdo atual (v0.3.0)

### Blocos e itens

| | Nome | Detalhes |
|---|---|---|
| Bloco | **Meteorito** | Aparece sozinho pelo mundo (e na Lua). Quebrado, solta 1–3 Fragmentos Estelares |
| Bloco | **Bancada Espacial** | Mesa de trabalho para todos os itens espaciais |
| Bloco | **Regolito Lunar** | O chão da Lua |
| Item | **Fragmento Estelar** | Material base. Segurando na mão, vira **detector de meteoritos** (e de Guardiões, na Lua). Dê um a um Alienzinho para **trocar** por um item |
| Veículo | **Foguete** | Toque para embarcar (câmera em 3ª pessoa). Joystick pra frente voa na direção do olhar; sem joystick fica parado no ar. Agache para sair. **Suba acima da altura 260 para ir à Lua** |

### Traje espacial

| Peça | Efeito |
|---|---|
| **Capacete Espacial** | Visão noturna e respiração aquática. **Obrigatório na Lua** (oxigênio) |
| **Peitoral, Calças e Botas Espaciais** | Proteção como ferro |
| **Conjunto completo** | Velocidade, pulo alto e propulsores que amortecem quedas |

### Criaturas

| | Nome | Detalhes |
|---|---|---|
| 👽 | **Alienzinho** | Aparece em meteoritos. Anda, olha pra você, acena, mexe as antenas e faz bipes. Segue quem segura um Fragmento Estelar e **troca** fragmentos por itens (ferro, ouro, redstone, esmeralda, diamante...) |
| 👾 | **Guardião Alien** | Alien grande e hostil que patrulha a Lua. Solta fragmentos e, às vezes, diamante |

### A Lua

- Voe com o foguete **acima da altura 260** na Terra.
- Lá a **gravidade é baixa** (pulos altos, queda lenta), o céu é escuro e o chão tem **crateras** e depósitos de meteorito.
- **Sem o capacete você perde vida** por falta de oxigênio.
- Para voltar, voe com o foguete **acima da altura 232** na Lua. Você volta ao lugar de onde decolou.
- Se cair pela borda ou cavar fundo demais, você é **resgatado** de volta à Terra.

### Receitas

Na mesa de trabalho comum:
```
Bancada Espacial
F F F
I T I        F = Fragmento Estelar   I = Barra de ferro
I I I        T = Mesa de trabalho    V = Vidro
```
Na **Bancada Espacial**:
```
Capacete   Peitoral   Calças    Botas     Foguete
F I F      F . F      I I I     F . F     . F .
I V I      I F I      F . F     I . I     I V I
           I I I      I . I               I F I
```

Meteoritos só aparecem em **terreno gerado depois** de instalar o add-on: explore áreas novas ou crie um mundo novo.

## Download

Todas as versões ficam na pasta [`downloads/`](downloads/). A mais recente:
**[ExploracaoEspacial-v0.3.0.mcaddon](downloads/ExploracaoEspacial-v0.3.0.mcaddon)**
(abra o link e toque em *Download* / *View raw*).

## Como instalar no celular (Android)

1. Baixe o arquivo `.mcaddon` da pasta `downloads/`.
2. Abra pelo **ZArchiver**: toque rápido no arquivo, depois na **setinha ↗** ao lado de "Exibir", e escolha **Minecraft**.
3. Se o arquivo baixar como `.mcaddon.txt`, renomeie no ZArchiver (toque e segure → Renomear) tirando o `.txt` do final. O arquivo certo tem por volta de 100 KB; se o Minecraft disser que o arquivo é inválido, provavelmente foi baixada a página do GitHub em vez do arquivo.
4. No mundo, ative **Exploração Espacial** em *Pacotes de Comportamento* (o de recursos vem junto).

Ao atualizar para uma versão nova, basta importar o arquivo novo: a versão maior substitui a antiga.

## Estrutura do projeto

```
packs/BP/     pacote de comportamento (o que as coisas fazem)
packs/RP/     pacote de recursos (texturas, modelos, animações, nomes)
tools/texturas.py   desenha as texturas em pixel art
tools/sons.py       sintetiza os efeitos sonoros (.ogg)
tools/build.py      valida os JSON e gera dist/*.mcaddon
downloads/          cópia do .mcaddon de cada versão publicada
VERSION             versão atual (copiada para os manifest.json no build)
CHANGELOG.md        o que mudou em cada versão
```

Para gerar o add-on:

```bash
python3 tools/texturas.py
python3 tools/sons.py
python3 tools/build.py
```

Requer Python 3, Pillow e numpy (`pip install pillow numpy`) e ffmpeg (para os sons).
