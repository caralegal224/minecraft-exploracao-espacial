// Exploração Espacial — scripts
// - Capacete Espacial: visão noturna + respiração aquática enquanto vestido
// - Foguete: pilotado pelo joystick, câmera em terceira pessoa
// - Alienzinhos: aparecem em cima de meteoritos perto dos jogadores
import * as mc from "@minecraft/server";

const { world, system } = mc;

const CAPACETE = "espaco:capacete_espacial";
const FOGUETE = "espaco:foguete_entidade";
const METEORITO = "espaco:meteorito";
const ALIEN = "espaco:alienzinho";
const FRAGMENTO = "espaco:fragmento_estelar";
const DIMENSOES = ["overworld", "nether", "the_end"];

// ---------------------------------------------------------- capacete
const EFEITOS_CAPACETE = ["night_vision", "water_breathing"];
const DURACAO = 400;            // 20 s
const usandoCapacete = new Set(); // ids de quem estava de capacete na última checagem

function atualizarCapacetes() {
  for (const player of world.getAllPlayers()) {
    try {
      const cabeca = player.getComponent("minecraft:equippable")?.getEquipment(mc.EquipmentSlot.Head);
      if (cabeca?.typeId === CAPACETE) {
        usandoCapacete.add(player.id);
        for (const efeito of EFEITOS_CAPACETE) {
          // renova antes de cair abaixo de 15 s: a visão noturna nunca chega a piscar
          const atual = player.getEffect(efeito);
          if (!atual || atual.duration < 300) {
            player.addEffect(efeito, DURACAO, { amplifier: 0, showParticles: false });
          }
        }
      } else if (usandoCapacete.has(player.id)) {
        // tirou o capacete: remove os efeitos na hora
        // (só os que vieram do capacete; uma poção mais longa é mantida)
        usandoCapacete.delete(player.id);
        for (const efeito of EFEITOS_CAPACETE) {
          const atual = player.getEffect(efeito);
          if (atual && atual.duration <= DURACAO) player.removeEffect(efeito);
        }
      }
    } catch {}
  }
}

// Correção de duplicação: ao vestir tocando na tela, o jogo às vezes equipa o
// capacete e também deixa uma cópia na mão. Se antes do toque a cabeça NÃO tinha
// um capacete espacial e depois a mão ainda tem um, a cópia da mão é removida.
// (Se a cabeça já tinha um capacete, a troca é legítima e nada é removido.)
function vigiarDuplicacaoCapacete() {
  world.beforeEvents.itemUse.subscribe((ev) => {
    if (ev.itemStack?.typeId !== CAPACETE) return;
    const player = ev.source;
    let cabecaAntes;
    try {
      cabecaAntes = player.getComponent("minecraft:equippable")?.getEquipment(mc.EquipmentSlot.Head)?.typeId;
    } catch { return; }
    if (cabecaAntes === CAPACETE) return;

    system.runTimeout(() => {
      try {
        const equip = player.getComponent("minecraft:equippable");
        const cabeca = equip?.getEquipment(mc.EquipmentSlot.Head);
        const mao = equip?.getEquipment(mc.EquipmentSlot.Mainhand);
        if (cabeca?.typeId === CAPACETE && mao?.typeId === CAPACETE) {
          equip.setEquipment(mc.EquipmentSlot.Mainhand, undefined);
        }
      } catch {}
    }, 2);
  });
}

// ---------------------------------------------------------- foguete
const VEL_MAX = 0.6;     // blocos por tick (~12 blocos/s)
const SUAVIDADE = 0.15;  // 0..1: quanto a velocidade se aproxima do alvo a cada tick
const QUEDA = 0.06;      // gravidade aplicada quando ninguém está pilotando

const pilotosAtivos = new Map(); // id do jogador -> objeto Player

function comando(entidade, cmd) {
  try { entidade.runCommand(cmd); } catch {}
}

/** Lê o joystick do piloto. Devolve {frente, lado, subir} ou null se a API não existir. */
function lerControles(piloto) {
  const input = piloto.inputInfo;
  if (!input?.getMovementVector) return null;
  const mov = input.getMovementVector(); // y = frente/trás, x = esquerda/direita
  let subir = 0;
  try {
    if (mc.InputButton && mc.ButtonState) {
      if (input.getButtonState(mc.InputButton.Jump) === mc.ButtonState.Pressed) subir = 1;
    }
  } catch {}
  return { frente: mov.y, lado: mov.x, subir };
}

function pilotar(foguete, piloto) {
  const olhar = piloto.getViewDirection();
  const yaw = (piloto.getRotation().y * Math.PI) / 180;
  const ctrl = lerControles(piloto);

  let alvo;
  if (ctrl) {
    // frente/trás: na direção do olhar (inclui subir/descer olhando pra cima/baixo)
    // esquerda/direita: de lado, sempre na horizontal
    const ladoX = Math.cos(yaw), ladoZ = Math.sin(yaw);
    alvo = {
      x: (olhar.x * ctrl.frente + ladoX * ctrl.lado) * VEL_MAX,
      y: olhar.y * ctrl.frente * VEL_MAX + ctrl.subir * VEL_MAX * 0.6,
      z: (olhar.z * ctrl.frente + ladoZ * ctrl.lado) * VEL_MAX,
    };
  } else {
    // versão do jogo sem leitura de joystick: segue o olhar (comportamento antigo)
    alvo = { x: olhar.x * VEL_MAX * 0.75, y: olhar.y * VEL_MAX * 0.75, z: olhar.z * VEL_MAX * 0.75 };
  }

  // aproxima a velocidade atual do alvo aos poucos: aceleração e freio suaves
  const v = foguete.getVelocity();
  foguete.applyImpulse({
    x: (alvo.x - v.x) * SUAVIDADE,
    y: (alvo.y - v.y) * SUAVIDADE,
    z: (alvo.z - v.z) * SUAVIDADE,
  });
  foguete.setRotation({ x: 0, y: piloto.getRotation().y });

  const forca = Math.abs(alvo.x) + Math.abs(alvo.y) + Math.abs(alvo.z);
  if (forca > 0.05 && system.currentTick % 2 === 0) {
    const p = foguete.location;
    foguete.dimension.spawnParticle("minecraft:basic_flame_particle", { x: p.x, y: p.y + 0.1, z: p.z });
    foguete.dimension.spawnParticle("minecraft:basic_smoke_particle", { x: p.x, y: p.y - 0.1, z: p.z });
  }
}

function atualizarFoguetes() {
  const pilotosAgora = new Map();

  for (const nome of DIMENSOES) {
    let foguetes;
    try { foguetes = world.getDimension(nome).getEntities({ type: FOGUETE }); } catch { continue; }

    for (const foguete of foguetes) {
      try {
        const piloto = foguete.getComponent("minecraft:rideable")?.getRiders()[0];
        if (piloto?.typeId === "minecraft:player") {
          pilotosAgora.set(piloto.id, piloto);
          pilotar(foguete, piloto);
        } else if (!foguete.isOnGround) {
          // sem piloto: cai devagar (a gravidade normal está desligada no foguete)
          foguete.applyImpulse({ x: 0, y: -QUEDA, z: 0 });
        } else {
          foguete.clearVelocity();
        }
      } catch {}
    }
  }

  // entrou no foguete: câmera em terceira pessoa
  for (const [id, piloto] of pilotosAgora) {
    if (!pilotosAtivos.has(id)) comando(piloto, "camera @s set minecraft:third_person");
  }
  // saiu do foguete: câmera volta ao normal + queda lenta por 6 s
  for (const [id, piloto] of pilotosAtivos) {
    if (pilotosAgora.has(id)) continue;
    try {
      if (piloto.isValid === false) continue;
      comando(piloto, "camera @s clear");
      piloto.addEffect("slow_falling", 120, { amplifier: 0, showParticles: false });
    } catch {}
  }
  pilotosAtivos.clear();
  for (const [id, p] of pilotosAgora) pilotosAtivos.set(id, p);
}

// ---------------------------------------------------------- alienzinhos
// As regras de spawn do jogo não funcionam bem em blocos personalizados,
// então o script procura meteoritos perto dos jogadores e põe aliens neles.
const RAIO_BUSCA = 32;
const PASSO = 2;
const MAX_ALIENS_PERTO = 3;
const CHANCE = 0.35;

const PLANTAS = /grass|fern|flower|snow_layer|bush|sapling|dandelion|poppy|tulip|daisy|orchid|allium|bluet|cornflower|lily|leaves|vine|mushroom|dead_bush|petals/;
function atravessavel(bloco) {
  const id = bloco.typeId;
  return bloco.isAir || (id !== "minecraft:grass_block" && PLANTAS.test(id));
}

function procurarMeteoritos() {
  for (const player of world.getAllPlayers()) {
    try {
      const dim = player.dimension;
      if (dim.id !== "minecraft:overworld" || !dim.getTopmostBlock) continue;
      const base = player.location;
      const offX = Math.floor(Math.random() * PASSO), offZ = Math.floor(Math.random() * PASSO);
      const achados = [];

      for (let dx = -RAIO_BUSCA + offX; dx <= RAIO_BUSCA; dx += PASSO) {
        for (let dz = -RAIO_BUSCA + offZ; dz <= RAIO_BUSCA; dz += PASSO) {
          try {
            // o bloco mais alto pode ser grama alta, flor ou neve por cima do meteorito:
            // desce por até 3 blocos "atravessáveis" procurando o meteorito
            let bloco = dim.getTopmostBlock({ x: Math.floor(base.x) + dx, z: Math.floor(base.z) + dz });
            for (let i = 0; bloco && i < 4; i++) {
              if (bloco.typeId === METEORITO) { achados.push(bloco.location); break; }
              if (!atravessavel(bloco)) break;
              bloco = bloco.below();
            }
          } catch {}
        }
      }
      // detector: segurando um Fragmento Estelar, mostra o que há por perto
      let aliensPerto = 0;
      try { aliensPerto = dim.getEntities({ type: ALIEN, location: base, maxDistance: RAIO_BUSCA }).length; } catch {}
      try {
        const mao = player.getComponent("minecraft:equippable")?.getEquipment(mc.EquipmentSlot.Mainhand);
        if (mao?.typeId === FRAGMENTO) {
          const blocos = achados.length;
          player.onScreenDisplay.setActionBar(
            blocos ? `§bMeteorito detectado! §f(${blocos} blocos) §a- Aliens por perto: ${aliensPerto}`
                   : `§7Nenhum meteorito num raio de ${RAIO_BUSCA} blocos §a- Aliens por perto: ${aliensPerto}`);
        }
      } catch {}

      if (!achados.length || Math.random() > CHANCE) continue;

      const local = achados[Math.floor(Math.random() * achados.length)];
      // não nasce colado no jogador: se o ponto sorteado estiver a menos de 4 blocos, tenta na próxima
      const ddx = local.x - base.x, ddz = local.z - base.z;
      if (ddx * ddx + ddz * ddz < 4 * 4) continue;
      const perto = dim.getEntities({ type: ALIEN, location: local, maxDistance: 32 });
      if (perto.length >= MAX_ALIENS_PERTO) continue;
      dim.spawnEntity(ALIEN, { x: local.x + 0.5, y: local.y + 1, z: local.z + 0.5 });
    } catch {}
  }
}

// ---------------------------------------------------------- início
function iniciar() {
  system.runInterval(atualizarCapacetes, 5); // 4x por segundo
  system.runInterval(atualizarFoguetes, 1);
  system.runInterval(procurarMeteoritos, 100); // a cada 5 s
}

// eventos podem ser assinados logo no carregamento do script
try { vigiarDuplicacaoCapacete(); } catch {}

if (world.afterEvents?.worldLoad) {
  world.afterEvents.worldLoad.subscribe(iniciar);
} else {
  system.run(iniciar);
}
