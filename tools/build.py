"""Empacota o add-on em dist/ExploracaoEspacial-vX.Y.Z.mcaddon.

- Lê a versão do arquivo VERSION e grava nos dois manifest.json
  (o Minecraft só troca o pacote antigo pelo novo se a versão subir).
- Confere se todos os .json são válidos antes de empacotar.

Rode:  python3 tools/build.py
"""
import json
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACKS = {"ExploracaoEspacial_BP": os.path.join(ROOT, "packs", "BP"),
         "ExploracaoEspacial_RP": os.path.join(ROOT, "packs", "RP")}


def main():
    version_txt = open(os.path.join(ROOT, "VERSION")).read().strip()
    version = [int(p) for p in version_txt.split(".")]

    # valida JSON
    erros = 0
    for pack in PACKS.values():
        for dirpath, _, files in os.walk(pack):
            for fn in files:
                if fn.endswith(".json"):
                    p = os.path.join(dirpath, fn)
                    try:
                        json.load(open(p, encoding="utf-8"))
                    except json.JSONDecodeError as e:
                        print(f"JSON inválido: {os.path.relpath(p, ROOT)}: {e}")
                        erros += 1
    if erros:
        sys.exit(1)

    # sincroniza versão nos manifests
    for pack in PACKS.values():
        mp = os.path.join(pack, "manifest.json")
        m = json.load(open(mp, encoding="utf-8"))
        m["header"]["version"] = version
        for mod in m["modules"]:
            mod["version"] = version
        for dep in m.get("dependencies", []):
            if "uuid" in dep:
                dep["version"] = version
        with open(mp, "w", encoding="utf-8") as f:
            f.write(json.dumps(m, indent=2, ensure_ascii=False) + "\n")

    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    out = os.path.join(ROOT, "dist", f"ExploracaoEspacial-v{version_txt}.mcaddon")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for nome, pack in PACKS.items():
            for dirpath, _, files in os.walk(pack):
                for fn in sorted(files):
                    full = os.path.join(dirpath, fn)
                    z.write(full, os.path.join(nome, os.path.relpath(full, pack)))
    print("OK ->", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    main()
