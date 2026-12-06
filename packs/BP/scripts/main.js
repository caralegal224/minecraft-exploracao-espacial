// Exploração Espacial — scripts
// - Traje espacial: capacete (visão noturna, respiração), conjunto completo (bônus)
// - Foguete: pilotado pelo joystick, câmera em 3ª pessoa, viagem à Lua
// - Lua: terreno gerado por script numa região do End, gravidade baixa, sem oxigênio
// - Aliens: Alienzinhos em meteoritos, Guardiões Aliens na Lua, detector de meteoritos
import * as mc from "@minecraft/server";

const { world, system } = mc;

const CAPACETE = "espaco:capacete_espacial";
const PEITORAL = "espaco:peitoral_espacial";
const CALCAS = "espaco:calcas_espaciais";
const BOTAS = "espaco:botas_espaciais";
const FOGUETE = "espaco:foguete_entidade";
const METEORITO = "espaco:meteorito";
const REGOLITO = "espaco:regolito";
const ALIEN = "espaco:alienzinho";
const GUARDIAO = "espaco:guardiao_alien";
const FRAGMENTO = "espaco:fragmento_estelar";
const DIMENSOES = ["overworld", "nether", "the_end"];

function comando(alvo, cmd) {
  try { alvo.runCommand(cmd); } catch {}
}
function equipamento(player, slot) {
  try { return player.getComponent("minecraft:equippable")?.getEquipment(slot)?.typeId; } catch { return undefined; }
}

// ================================================================ LUA: geografia
// A "Lua" é uma área do End, longe da ilha principal e acima das ilhas externas.
const LUA_X = 20000, LUA_Z = 20000, LUA_RAIO = 4000;
const LUA_BASE = 150;       // fundo da crosta lunar
const LUA_SOLO = 176;       // altura média da superfície
const LUA_CHEGADA_Y = 205;  // onde o foguete aparece ao chegar
const ALTURA_IDA = 260;     // na Terra, subir acima disso leva à Lua
const ALTURA_VOLTA = 232;   // na Lua, subir acima disso volta à Terra
const ALTURA_RESGATE = 120; // caiu da Lua: volta pra Terra

function naLua(ent) {
  try {
    if (ent.dimension.id !== "minecraft:the_end") return false;
    const p = ent.location;
    return Math.abs(p.x - LUA_X) < LUA_RAIO && Math.abs(p.z - LUA_Z) < LUA_RAIO;
  } catch { return false; }
}

// ruído determinístico: o mesmo lugar sempre gera o mesmo relevo
function hash(x, z, s) {
  let h = (Math.imul(x, 374761393) + Math.imul(z, 668265263) + Math.imul(s, 1442695041)) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
}
function ruido(x, z, escala, s) {
  const gx = Math.floor(x / escala), gz = Math.floor(z / escala);
  const fx = x / escala - gx, fz = z / escala - gz;
  const sx = fx * fx * (3 - 2 * fx), sz = fz * fz * (3 - 2 * fz);
  const a = hash(gx, gz, s), b = hash(gx + 1, gz, s), c = hash(gx, gz + 1, s), d = hash(gx + 1, gz + 1, s);
  return (a + (b - a) * sx) + ((c + (d - c) * sx) - (a + (b - a) * sx)) * sz;
}
const CELULA_CRATERA = 40;
function alturaLua(x, z) {
  let h = LUA_SOLO + (ruido(x, z, 24, 1) - 0.5) * 5 + (ruido(x, z, 7, 2) - 0.5) * 1.5;
  const cx = Math.floor(x / CELULA_CRATERA), cz = Math.floor(z / CELULA_CRATERA);
  for (let i = -1; i <= 1; i++) {
    for (let j = -1; j <= 1; j++) {
      const qx = cx + i, qz = cz + j;
      if (hash(qx, qz, 3) > 0.55) continue;
      const centroX = qx * CELULA_CRATERA + hash(qx, qz, 4) * CELULA_CRATERA;
      const centroZ = qz * CELULA_CRATERA + hash(qx, qz, 5) * CELULA_CRATERA;
      const raio = 4 + hash(qx, qz, 6) * 8;
      const d = Math.hypot(x - centroX, z - centroZ);
      if (d < raio) h -= (1 - (d / raio) ** 2) * raio * 0.45;
      else if (d < raio + 2) h += 1; // borda elevada
    }
  }
  return Math.round(h);
}

function chunkGerado(dim, cx, cz) {
  const b = dim.getBlock({ x: cx * 16, y: LUA_BASE, z: cz * 16 });
  if (!b) return null; // chunk não carregado
  return b.typeId === REGOLITO;
}

function gerarChunk(dim, cx, cz) {
  const x0 = cx * 16, z0 = cz * 16;
  const meio = LUA_SOLO - 6;
  comando(dim, `fill ${x0} ${LUA_BASE} ${z0} ${x0 + 15} ${meio} ${z0 + 15} ${REGOLITO}`);
  for (let dx = 0; dx < 16; dx++) {
    for (let dz = 0; dz < 16; dz++) {
      const x = x0 + dx, z = z0 + dz, h = alturaLua(x, z);
      if (h > meio) comando(dim, `fill ${x} ${meio + 1} ${z} ${x} ${h} ${z} ${REGOLITO}`);
      else if (h < meio) comando(dim, `fill ${x} ${h + 1} ${z} ${x} ${meio} ${z} air`);
    }
  }
  // depósito de meteorito em ~15% dos chunks
  if (hash(cx, cz, 7) < 0.15) {
    const x = x0 + 4 + Math.floor(hash(cx, cz, 8) * 8), z = z0 + 4 + Math.floor(hash(cx, cz, 9) * 8);
    const h = alturaLua(x, z);
    comando(dim, `fill ${x - 1} ${h - 1} ${z - 1} ${x + 1} ${h} ${z + 1} ${METEORITO}`);
  }
}

// gera, a cada chamada, o chunk não gerado mais próximo de cada jogador na Lua
const RAIO_CHUNKS = 4;
const ORDEM_CHUNKS = [];
for (let i = -RAIO_CHUNKS; i <= RAIO_CHUNKS; i++)
  for (let j = -RAIO_CHUNKS; j <= RAIO_CHUNKS; j++) ORDEM_CHUNKS.push([i, j]);
ORDEM_CHUNKS.sort((a, b) => a[0] ** 2 + a[1] ** 2 - (b[0] ** 2 + b[1] ** 2));

function gerarLuaPerto() {
  for (const player of world.getAllPlayers()) {
    if (!naLua(player)) continue;
    try {
      const dim = player.dimension;
      const pcx = Math.floor(player.location.x / 16), pcz = Math.floor(player.location.z / 16);
      for (const [i, j] of ORDEM_CHUNKS) {
        if (chunkGerado(dim, pcx + i, pcz + j) === false) {
          gerarChunk(dim, pcx + i, pcz + j);
          break;
        }
      }
    } catch {}
  }
}

// ================================================================ LUA: viagem
const emViagem = new Set();

function viajar(foguete, piloto, destino) {
  if (emViagem.has(foguete.id)) return;
  emViagem.add(foguete.id);
  try {
    let alvo, dim;
    if (destino === "lua") {
      piloto.setDynamicProperty("espaco:volta", JSON.stringify({ x: piloto.location.x, z: piloto.location.z }));
      alvo = { x: LUA_X + (Math.random() - 0.5) * 40, y: LUA_CHEGADA_Y, z: LUA_Z + (Math.random() - 0.5) * 40 };
      dim = world.getDimension("the_end");
    } else {
      let volta = { x: 0, z: 0 };
      try { volta = JSON.parse(piloto.getDynamicProperty("espaco:volta") ?? "{}"); } catch {}
      const sp = world.getDefaultSpawnLocation();
      alvo = { x: volta.x ?? sp.x, y: 240, z: volta.z ?? sp.z };
      dim = world.getDimension("overworld");
    }

    foguete.getComponent("minecraft:rideable")?.ejectRiders();
    piloto.teleport(alvo, { dimension: dim });
    foguete.teleport(alvo, { dimension: dim });

    system.runTimeout(() => {
      try {
        const f = dim.getEntities({ type: FOGUETE, location: alvo, maxDistance: 10, closest: 1 })[0];
        f?.getComponent("minecraft:rideable")?.addRider(piloto);
      } catch {}
      try {
        if (destino === "lua") {
          piloto.onScreenDisplay.setTitle("§fLua", {
            subtitle: "§7Gravidade baixa. Sem oxigênio: use o Capacete Espacial!",
            fadeInDuration: 10, stayDuration: 70, fadeOutDuration: 20 });
          piloto.playSound("espaco.lua.chegada");
        } else {
          piloto.onScreenDisplay.setTitle("§bTerra", {
            subtitle: "§7Bem-vindo de volta", fadeInDuration: 10, stayDuration: 50, fadeOutDuration: 20 });
        }
      } catch {}
      emViagem.delete(foguete.id);
    }, 20);
  } catch {
    emViagem.delete(foguete.id);
  }
}

// ================================================================ LUA: efeitos e perigos
function efeitosLua() {
  for (const player of world.getAllPlayers()) {
    try {
      if (!naLua(player)) continue;

      // caiu da Lua (cavou demais ou saiu da borda): resgate de volta à Terra
      if (player.location.y < ALTURA_RESGATE) {
        let volta = { x: 0, z: 0 };
        try { volta = JSON.parse(player.getDynamicProperty("espaco:volta") ?? "{}"); } catch {}
        const sp = world.getDefaultSpawnLocation();
        player.teleport({ x: volta.x ?? sp.x, y: 230, z: volta.z ?? sp.z }, { dimension: world.getDimension("overworld") });
        player.addEffect("slow_falling", 600, { amplifier: 0, showParticles: false });
        player.onScreenDisplay.setTitle("§cResgatado!", { subtitle: "§7Você caiu da Lua e voltou à Terra",
          fadeInDuration: 5, stayDuration: 50, fadeOutDuration: 20 });
        continue;
      }

      // gravidade baixa: pulos altos e queda lenta
      player.addEffect("jump_boost", 60, { amplifier: 2, showParticles: false });
      player.addEffect("slow_falling", 60, { amplifier: 0, showParticles: false });

      // sem capacete não há oxigênio
      if (equipamento(player, mc.EquipmentSlot.Head) !== CAPACETE) {
        player.applyDamage(2);
        player.onScreenDisplay.setActionBar("§cSem oxigênio! Vista o Capacete Espacial");
      }
    } catch {}
  }
}

// ================================================================ TRAJE
const EFEITOS_CAPACETE = ["night_vision", "water_breathing"];
const EFEITOS_CONJUNTO = ["speed", "jump_boost"];
const DURACAO = 400; // 20 s
const usandoCapacete = new Set();
const usandoConjunto = new Set();

function manterEfeitos(player, efeitos) {
  for (const efeito of efeitos) {
    const atual = player.getEffect(efeito);
    // renova antes de cair abaixo de 15 s: a visão noturna nunca chega a piscar
    if (!atual || atual.duration < 300) player.addEffect(efeito, DURACAO, { amplifier: 0, showParticles: false });
  }
}
function tirarEfeitos(player, efeitos) {
  // só tira os que vieram do traje (poções mais longas são mantidas)
  for (const efeito of efeitos) {
    const atual = player.getEffect(efeito);
    if (atual && atual.duration <= DURACAO) player.removeEffect(efeito);
  }
}

function atualizarTraje() {
  for (const player of world.getAllPlayers()) {
    try {
      const cabeca = equipamento(player, mc.EquipmentSlot.Head);
      const conjunto = cabeca === CAPACETE &&
        equipamento(player, mc.EquipmentSlot.Chest) === PEITORAL &&
        equipamento(player, mc.EquipmentSlot.Legs) === CALCAS &&
        equipamento(player, mc.EquipmentSlot.Feet) === BOTAS;

      if (cabeca === CAPACETE) {
        usandoCapacete.add(player.id);
        manterEfeitos(player, EFEITOS_CAPACETE);
      } else if (usandoCapacete.delete(player.id)) {
        tirarEfeitos(player, EFEITOS_CAPACETE);
      }

      if (conjunto) {
        usandoConjunto.add(player.id);
        if (!naLua(player)) manterEfeitos(player, EFEITOS_CONJUNTO);
        // propulsores das botas: amortecem quedas
        const v = player.getVelocity();
        if (v.y < -0.7 && !player.isOnGround) {
          player.addEffect("slow_falling", 30, { amplifier: 0, showParticles: false });
        }
      } else if (usandoConjunto.delete(player.id)) {
        tirarEfeitos(player, EFEITOS_CONJUNTO);
      }
    } catch {}
  }
}

// Correção de duplicação: ao vestir tocando na tela, o jogo às vezes equipa a peça
// e também deixa uma cópia na mão. Se antes do toque o slot NÃO tinha uma peça igual
// e depois a mão ainda tem uma, a cópia da mão é removida.
const SLOT_DA_PECA = {
  [CAPACETE]: "Head", [PEITORAL]: "Chest", [CALCAS]: "Legs", [BOTAS]: "Feet",
};
function vigiarDuplicacao() {
  world.beforeEvents.itemUse.subscribe((ev) => {
    const tipo = ev.itemStack?.typeId;
    const slotNome = SLOT_DA_PECA[tipo];
    if (!slotNome) return;
    const player = ev.source;
    const slot = mc.EquipmentSlot[slotNome];
    if (equipamento(player, slot) === tipo) return;

    system.runTimeout(() => {
      try {
        const equip = player.getComponent("minecraft:equippable");
        if (equip?.getEquipment(slot)?.typeId === tipo &&
            equip?.getEquipment(mc.EquipmentSlot.Mainhand)?.typeId === tipo) {
          equip.setEquipment(mc.EquipmentSlot.Mainhand, undefined);
        }
      } catch {}
    }, 2);
  });
}

// ================================================================ FOGUETE
const VEL_MAX = 0.6;     // blocos por tick (~12 blocos/s)
const SUAVIDADE = 0.15;  // quanto a velocidade se aproxima do alvo a cada tick
const QUEDA = 0.06;      // gravidade aplicada quando ninguém está pilotando

const pilotosAtivos = new Map();

function lerControles(piloto) {
  const input = piloto.inputInfo;
  if (!input?.getMovementVector) return null;
  const mov = input.getMovementVector(); // y = frente/trás, x = esquerda/direita
  let subir = 0;
  try {
    if (mc.InputButton && mc.ButtonState &&
        input.getButtonState(mc.InputButton.Jump) === mc.ButtonState.Pressed) subir = 1;
  } catch {}
  return { frente: mov.y, lado: mov.x, subir };
}

function pilotar(foguete, piloto) {
  const olhar = piloto.getViewDirection();
  const yaw = (piloto.getRotation().y * Math.PI) / 180;
  const ctrl = lerControles(piloto);

  let alvo;
  if (ctrl) {
    const ladoX = Math.cos(yaw), ladoZ = Math.sin(yaw);
    alvo = {
      x: (olhar.x * ctrl.frente + ladoX * ctrl.lado) * VEL_MAX,
      y: olhar.y * ctrl.frente * VEL_MAX + ctrl.subir * VEL_MAX * 0.6,
      z: (olhar.z * ctrl.frente + ladoZ * ctrl.lado) * VEL_MAX,
    };
  } else {
    alvo = { x: olhar.x * VEL_MAX * 0.75, y: olhar.y * VEL_MAX * 0.75, z: olhar.z * VEL_MAX * 0.75 };
  }

  const v = foguete.getVelocity();
  foguete.applyImpulse({
    x: (alvo.x - v.x) * SUAVIDADE, y: (alvo.y - v.y) * SUAVIDADE, z: (alvo.z - v.z) * SUAVIDADE,
  });
  foguete.setRotation({ x: 0, y: piloto.getRotation().y });

  const forca = Math.abs(alvo.x) + Math.abs(alvo.y) + Math.abs(alvo.z);
  if (forca > 0.05 && system.currentTick % 2 === 0) {
    const p = foguete.location;
    foguete.dimension.spawnParticle("minecraft:basic_flame_particle", { x: p.x, y: p.y + 0.1, z: p.z });
    foguete.dimension.spawnParticle("minecraft:basic_smoke_particle", { x: p.x, y: p.y - 0.1, z: p.z });
  }

  // viagens
  const y = foguete.location.y;
  if (foguete.dimension.id === "minecraft:overworld" && y > ALTURA_IDA) viajar(foguete, piloto, "lua");
  else if (naLua(foguete) && y > ALTURA_VOLTA) viajar(foguete, piloto, "terra");
  else if (system.currentTick % 20 === 0) {
    // aviso de altitude
    const falta = foguete.dimension.id === "minecraft:overworld" ? ALTURA_IDA - y : naLua(foguete) ? ALTURA_VOLTA - y : null;
    if (falta !== null && falta < 120) {
      const destino = foguete.dimension.id === "minecraft:overworld" ? "a Lua" : "a Terra";
      piloto.onScreenDisplay.setActionBar(`§eAltitude ${Math.floor(y)} §7- faltam ${Math.ceil(falta)} blocos para ${destino}`);
    }
  }
}

function atualizarFoguetes() {
  const pilotosAgora = new Map();
  for (const nome of DIMENSOES) {
    let foguetes;
    try { foguetes = world.getDimension(nome).getEntities({ type: FOGUETE }); } catch { continue; }
    for (const foguete of foguetes) {
      try {
        if (emViagem.has(foguete.id)) continue;
        const piloto = foguete.getComponent("minecraft:rideable")?.getRiders()[0];
        if (piloto?.typeId === "minecraft:player") {
          pilotosAgora.set(piloto.id, piloto);
          pilotar(foguete, piloto);
        } else if (!foguete.isOnGround) {
          foguete.applyImpulse({ x: 0, y: -QUEDA, z: 0 });
        } else {
          foguete.clearVelocity();
        }
      } catch {}
    }
  }
  for (const [id, piloto] of pilotosAgora) {
    if (!pilotosAtivos.has(id)) comando(piloto, "camera @s set minecraft:third_person");
  }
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

// ================================================================ ALIENS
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
      const lua = naLua(player);
      if ((dim.id !== "minecraft:overworld" && !lua) || !dim.getTopmostBlock) continue;
      const base = player.location;
      const offX = Math.floor(Math.random() * PASSO), offZ = Math.floor(Math.random() * PASSO);
      const achados = [];

      for (let dx = -RAIO_BUSCA + offX; dx <= RAIO_BUSCA; dx += PASSO) {
        for (let dz = -RAIO_BUSCA + offZ; dz <= RAIO_BUSCA; dz += PASSO) {
          try {
            let bloco = dim.getTopmostBlock({ x: Math.floor(base.x) + dx, z: Math.floor(base.z) + dz });
            for (let i = 0; bloco && i < 4; i++) {
              if (bloco.typeId === METEORITO) { achados.push(bloco.location); break; }
              if (!atravessavel(bloco)) break;
              bloco = bloco.below();
            }
          } catch {}
        }
      }

      let aliensPerto = 0, guardioesPerto = 0;
      try { aliensPerto = dim.getEntities({ type: ALIEN, location: base, maxDistance: RAIO_BUSCA }).length; } catch {}
      try { guardioesPerto = dim.getEntities({ type: GUARDIAO, location: base, maxDistance: 40 }).length; } catch {}

      // detector: segurando um Fragmento Estelar
      if (equipamento(player, mc.EquipmentSlot.Mainhand) === FRAGMENTO) {
        const extra = lua ? ` §c- Guardiões: ${guardioesPerto}` : "";
        player.onScreenDisplay.setActionBar(achados.length
          ? `§bMeteorito detectado! §f(${achados.length} blocos) §a- Aliens por perto: ${aliensPerto}${extra}`
          : `§7Nenhum meteorito num raio de ${RAIO_BUSCA} blocos §a- Aliens por perto: ${aliensPerto}${extra}`);
      }

      // Guardiões Aliens patrulham a Lua
      if (lua && guardioesPerto < 2 && Math.random() < 0.3) {
        const ang = Math.random() * Math.PI * 2, dist = 16 + Math.random() * 12;
        const x = Math.floor(base.x + Math.cos(ang) * dist), z = Math.floor(base.z + Math.sin(ang) * dist);
        const h = alturaLua(x, z);
        if (dim.getBlock({ x, y: h, z })?.typeId === REGOLITO) dim.spawnEntity(GUARDIAO, { x: x + 0.5, y: h + 1, z: z + 0.5 });
      }

      if (!achados.length || Math.random() > CHANCE) continue;
      const local = achados[Math.floor(Math.random() * achados.length)];
      const ddx = local.x - base.x, ddz = local.z - base.z;
      if (ddx * ddx + ddz * ddz < 4 * 4) continue;
      const perto = dim.getEntities({ type: ALIEN, location: local, maxDistance: 32 });
      if (perto.length >= MAX_ALIENS_PERTO) continue;
      dim.spawnEntity(ALIEN, { x: local.x + 0.5, y: local.y + 1, z: local.z + 0.5 });
    } catch {}
  }
}

// som de "troca" quando um Alienzinho recebe um fragmento
function vigiarTrocas() {
  const ev = world.afterEvents.playerInteractWithEntity;
  if (!ev) return;
  ev.subscribe((e) => {
    try {
      if (e.target?.typeId !== ALIEN) return;
      if (e.beforeItemStack?.typeId !== FRAGMENTO) return;
      e.target.dimension.playSound("espaco.alien.troca", e.target.location);
      const p = e.target.location;
      e.target.dimension.spawnParticle("minecraft:villager_happy", { x: p.x, y: p.y + 1.3, z: p.z });
    } catch {}
  });
}

// ================================================================ início
function iniciar() {
  system.runInterval(atualizarTraje, 5);
  system.runInterval(atualizarFoguetes, 1);
  system.runInterval(procurarMeteoritos, 100);
  system.runInterval(gerarLuaPerto, 2);
  system.runInterval(efeitosLua, 20);
}

if (world.afterEvents?.worldLoad) world.afterEvents.worldLoad.subscribe(iniciar);
else system.run(iniciar);

try { vigiarDuplicacao(); } catch {}
try { vigiarTrocas(); } catch {}
