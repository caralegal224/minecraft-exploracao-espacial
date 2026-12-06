# Changelog

## v0.3.0 — A Lua
- **Ida à Lua**: com o foguete, suba acima da altura 260 para chegar à Lua (uma região do End com terreno lunar gerado por script: regolito, crateras e depósitos de meteorito). Gravidade baixa (pulo alto + queda lenta), sem oxigênio sem capacete. Volte subindo acima de 232; resgate automático se cair da Lua. Indicador de altitude no foguete.
- **Bancada Espacial**: nova mesa de trabalho. Capacete e Foguete agora são feitos nela.
- **Traje completo**: Peitoral, Calças e Botas Espaciais. Conjunto completo dá velocidade, pulo alto e amortecimento de quedas. Correção de duplicação vale para todas as peças.
- **Alienzinhos mais vivos**: antenas animadas, respiração, aceno quando estão parados, **sons próprios** (bipes, dor, morte), seguem quem segura Fragmento Estelar e **trocam** um fragmento por um item aleatório.
- **Guardião Alien**: alien grande e hostil que patrulha a Lua, com sons graves próprios.
- Novo bloco **Regolito Lunar**.

## v0.2.4
- **Alienzinhos**: corrigido de vez. A busca ignorava meteoritos a menos de 12 blocos do jogador, justamente quando você estava perto deles. Agora só evita nascer a menos de 4 blocos de você. A busca roda a cada 5 s, num raio de 32 blocos.
- **Detector de meteoritos**: segurando um **Fragmento Estelar**, aparece na tela se há meteorito por perto e quantos Alienzinhos existem na área.

## v0.2.3
- **Alienzinhos** voltaram a aparecer: com os meteoritos encravados no chão, grama alta e flores por cima escondiam o meteorito da busca. Agora a busca olha também por baixo das plantas.
- **Capacete Espacial**: ao tirar, a visão noturna e a respiração aquática somem na hora (poções mais longas são mantidas).

## v0.2.2
- **Foguete**: esquerda/direita do joystick estavam invertidas; corrigido.
- **Meteoritos** não aparecem mais flutuando: agora ficam encravados no chão (só substituem terra, pedra, areia etc., nunca o ar).
- **Capacete Espacial**: corrigida a duplicação ao vestir tocando na tela (o capacete ia para a cabeça e uma cópia ficava na mão).

## v0.2.1
- **Foguete** agora é pilotado pelo **joystick**: frente/trás vai na direção do olhar (olhe pra cima e vá pra frente pra subir), esquerda/direita vai de lado. Sem mexer o joystick, ele **fica parado no ar**. O botão de pular também sobe (se a versão do jogo permitir).
- Ao embarcar, a câmera muda pra **terceira pessoa**; ao sair, volta ao normal.
- Ao sair do foguete você ganha **queda lenta** por 6 s.
- Aceleração e freio suaves; sem piloto o foguete desce devagar até o chão.
- **Alienzinhos** agora aparecem por script: a cada 10 s o jogo procura meteoritos num raio de 40 blocos e coloca um alien em cima (máximo 3 por região). A regra de spawn antiga, que não funcionava, foi removida.

## v0.2.0
- **Capacete Espacial**: armadura de cabeça (proteção 2, durabilidade 250, encantável, reparável com Fragmento Estelar). Enquanto vestido dá **visão noturna** e **respiração aquática**.
  Receita: `F I F / I V I` (F = Fragmento Estelar, I = barra de ferro, V = vidro).
- **Foguete**: coloque no chão com o item e toque para embarcar. Voa **para onde você olha** (olhe para cima para subir, para baixo para descer), soltando fogo pelo motor. Agache para sair. Não sofre dano de queda nem de fogo; quebrado, devolve o item.
  Receita: `_ F _ / I V I / I F I`.
- **Meteoritos naturais**: aparecem na superfície ao gerar terreno novo (fora de oceanos e rios), meio enterrados no chão.
- **Alienzinhos** agora aparecem sozinhos **em cima de meteoritos**.
- Agora o add-on usa **scripts** (`@minecraft/server` 2.0.0); requer Minecraft 1.21.90 ou mais novo.

## v0.1.0
- Primeira versão.
- Bloco **Meteorito** (luz 6, solta 1–3 Fragmentos Estelares).
- Item **Fragmento Estelar**.
- Mob **Alienzinho** com modelo próprio, animação de andar e cabeça que acompanha o olhar.
