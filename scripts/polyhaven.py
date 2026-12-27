#!/usr/bin/env python3
"""Assets CC0 do Poly Haven.
  polyhaven.py buscar {hdris|textures|models} termo
  polyhaven.py baixar id [resolucao=2k]      -> assets/baixados/<id>/ (confere md5)"""
import hashlib, json, pathlib, sys, urllib.request
API = "https://api.polyhaven.com"
DEST = pathlib.Path(__file__).resolve().parent.parent / "assets/baixados"

def get(url):
    r = urllib.request.Request(url, headers={"User-Agent": "blender-asset-fetch/1.0"})
    return urllib.request.urlopen(r, timeout=120).read()

def salvar(item, destino):
    if not destino.resolve().is_relative_to(DEST.resolve()):
        sys.exit(f"caminho suspeito: {destino}")
    dados = get(item["url"])
    if hashlib.md5(dados).hexdigest() != item["md5"]:
        sys.exit(f"md5 não confere: {item['url']}")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(dados)
    print(destino)

def main(a):
    if len(a) == 3 and a[0] == "buscar":
        for k, v in json.loads(get(f"{API}/assets?t={a[1]}")).items():
            if a[2].lower() in " ".join([k, v["name"], *v["tags"], *v["categories"]]).lower():
                print(k, "|", ", ".join(v["categories"]))
    elif len(a) in (2, 3) and a[0] == "baixar":
        f, res = json.loads(get(f"{API}/files/{a[1]}")), (a[2] if len(a) == 3 else "2k")
        pasta = DEST / a[1]
        if "hdri" in f:
            salvar(f["hdri"][res]["exr"], pasta / f"{a[1]}_{res}.exr")
        else:  # textura ou modelo: .blend pronto + texturas
            b = f["blend"][res]["blend"]
            salvar(b, pasta / b["url"].rsplit("/", 1)[1])
            for rel, item in b.get("include", {}).items():
                salvar(item, pasta / rel)
    else:
        sys.exit(__doc__)
main(sys.argv[1:])
