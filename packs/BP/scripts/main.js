// Exploração Espacial — scripts
// - Capacete Espacial: visão noturna + respiração aquática enquanto vestido
// - Foguete: voa na direção em que o piloto está olhando
import { world, system, EquipmentSlot } from "@minecraft/server";

const CAPACETE = "espaco:capacete_espacial";
const FOGUETE = "espaco:foguete_entidade";
const DIMENSOES = ["overworld", "nether", "the_end"];
const VELOCIDADE = 0.45; // blocos por tick (~9 blocos/s)

// ---------------------------------------------------------- capacete
function atualizarCapacetes() {
  for (const player of world.getAllPlayers()) {
    try {
      const equip = player.getComponent("minecraft:equippable");
      const cabeca = equip?.getEquipment(EquipmentSlot.Head);
      if (cabeca?.typeId !== CAPACETE) continue;
      // 20 s de duração renovados a cada 2 s: a visão noturna nunca chega a piscar
      player.addEffect("night_vision", 400, { amplifier: 0, showParticles: false });
      player.addEffect("water_breathing", 400, { amplifier: 0, showParticles: false });
    } catch {
      // jogador saindo do mundo etc.: ignora
    }
  }
}

// ---------------------------------------------------------- foguete
function atualizarFoguetes() {
  for (const nome of DIMENSOES) {
    let foguetes;
    try {
      foguetes = world.getDimension(nome).getEntities({ type: FOGUETE });
    } catch {
      continue;
    }
    for (const foguete of foguetes) {
      try {
        const piloto = foguete.getComponent("minecraft:rideable")?.getRiders()[0];
        if (!piloto) continue;

        const dir = piloto.getViewDirection();
        foguete.clearVelocity();
        foguete.applyImpulse({ x: dir.x * VELOCIDADE, y: dir.y * VELOCIDADE + 0.04, z: dir.z * VELOCIDADE });
        foguete.setRotation({ x: 0, y: piloto.getRotation().y });

        // fogo saindo do motor
        if (system.currentTick % 2 === 0) {
          const p = foguete.location;
          foguete.dimension.spawnParticle("minecraft:basic_flame_particle", { x: p.x, y: p.y + 0.1, z: p.z });
          foguete.dimension.spawnParticle("minecraft:basic_smoke_particle", { x: p.x, y: p.y - 0.1, z: p.z });
        }
      } catch {
        // foguete destruído no meio do tick etc.: ignora
      }
    }
  }
}

function iniciar() {
  system.runInterval(atualizarCapacetes, 40);
  system.runInterval(atualizarFoguetes, 1);
}

// Na API 2.x o mundo só pode ser acessado depois de carregado
if (world.afterEvents?.worldLoad) {
  world.afterEvents.worldLoad.subscribe(iniciar);
} else {
  system.run(iniciar);
}
