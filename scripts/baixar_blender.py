#!/usr/bin/env python3
"""Downloads every third-party asset used by the Blender scenes into assets/baixados/ (gitignored).
  baixar_blender.py                  everything (about 500 MB)
  baixar_blender.py ellie fern_02    only the named items
Characters: Blender Studio (CC-BY 4.0), checked by SHA-256. Nature: Poly Haven (CC0), checked by MD5."""
import concurrent.futures, hashlib, json, os, pathlib, re, sys, urllib.request
DEST = pathlib.Path(os.environ.get("DESTINO", pathlib.Path(__file__).resolve().parent.parent / "assets/baixados")).resolve()
PERSONAGENS = {
    "ellie": "3dd235218725a9e68890073bbeacb4820f9b34db65d44f80c31bb88696a3c54c",
    "sprite": "f0dfeae2b529a712f0c7fdf0d5870627067e996f5e5a0af66bc8b5c8e22c7d5e",
}
NATUREZA = """bark_debris_01 celandine_01 dead_tree_trunk fern_02 fir_sapling forrest_ground_01 grass_bermuda_01
jacaranda_tree moss_01 nettle_plant periwinkle_plant pine_roots rock_moss_set_01 rock_moss_set_02 root_cluster_01
shrub_02 shrub_sorrel_01 tree_stump_01 tree_stump_02 weed_plant_02""".split()
EM_2K = {"tree_stump_01", "forrest_ground_01", "moss_01"}

def ler(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "asset-fetch/1.0"}), timeout=300).read()

def gravar(destino, dados):
    destino = pathlib.Path(os.path.normpath(destino))
    if not destino.is_relative_to(DEST):
        raise ValueError(f"unsafe path: {destino}")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(dados)

def baixar(nome):
    try:
        if nome in PERSONAGENS:
            site = "https://studio.blender.org"
            link = re.search(r'/download-source/files/[^"]*\.blend', ler(f"{site}/characters/{nome}/").decode())
            dados = ler(site + link[0])
            if hashlib.sha256(dados).hexdigest() != PERSONAGENS[nome]:
                raise ValueError("the file on the site is not the version these scenes were built with")
            gravar(DEST / nome / "arq.blend", dados)
        else:
            f = json.loads(ler(f"https://api.polyhaven.com/files/{nome}"))["blend"]["2k" if nome in EM_2K else "1k"]["blend"]
            for rel, item in {f"{nome}.blend": f, **f.get("include", {})}.items():
                dados = ler(item["url"])
                if hashlib.md5(dados).hexdigest() != item["md5"]:
                    raise ValueError(f"MD5 mismatch: {rel}")
                gravar(DEST / "polyhaven" / nome / rel, dados)
        return nome, "ok"
    except Exception as e:
        return nome, f"FAILED: {e}"

if __name__ == "__main__":
    pedidos = sys.argv[1:] or [*PERSONAGENS, *NATUREZA]
    if desconhecidos := set(pedidos) - {*PERSONAGENS, *NATUREZA}:
        sys.exit(f"unknown: {', '.join(sorted(desconhecidos))}\n{__doc__}")
    with concurrent.futures.ThreadPoolExecutor(6) as ex:
        r = list(ex.map(baixar, pedidos))
    for n, s in r:
        print(n, s)
    sys.exit(any(s != "ok" for _, s in r))
