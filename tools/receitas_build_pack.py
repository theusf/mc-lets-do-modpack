import json, os, glob, sys, shutil, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import receitas_render as R
from PIL import Image
gui_path, pack_name, out_zip = sys.argv[1], sys.argv[2], sys.argv[3]
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saida", pack_name)
shutil.rmtree(root, ignore_errors=True)
tex = f"{root}/assets/fcquests/textures/gui/recipes"; os.makedirs(tex)
gui = R.load(gui_path)
ok, fail = [], []
names = sorted(n for n in R.SRC.z.namelist() if n.startswith(R.RECIPES + "/") and n.count("/") == 3 and n.endswith(".json"))
SHAPELESS = ("minecraft:crafting_shapeless", "crafting_shapeless")
for p in names:
    rec = json.loads(R.SRC.z.read(p)); name = os.path.basename(p)[:-5]
    try:
        res = rec["result"]
        if rec.get("type") == "minecraft:crafting_shaped":
            R.render(gui, R.shaped_grid(rec), res["id"], res.get("count", 1), f"{tex}/{name}.png"); ok.append(name)
        elif rec.get("type") in SHAPELESS:
            R.render(gui, R.shapeless_grid(rec), res["id"], res.get("count", 1), f"{tex}/{name}.png"); ok.append(name)
    except Exception as e:
        fail.append((name, repr(e)))
# estacoes do mod: <estacao>_<receita>.png (board: assembly sobrescreve cutting_board em nome repetido)
STATIONS = [("pot", "pot_cooking"), ("roaster", "roaster"), ("oven", "stove"), ("bowl", "crafting_bowl"),
            ("board", "cutting_board"), ("board", "cutting_board_assembly"), ("mincer", "mincer"), ("silo", "drying")]
n_station = 0
for st, folder in STATIONS:
    pre = f"{R.RECIPES}/{folder}/"
    for p in sorted(n for n in R.SRC.z.namelist() if n.startswith(pre) and n.endswith(".json")):
        name = f"{st}_{os.path.basename(p)[:-5]}"
        try:
            rec = json.loads(R.SRC.z.read(p)); out = f"{tex}/{name}.png"
            if st in ("pot", "roaster", "oven"): R.render_gui_station(rec, st, out)
            else: R.render_panel(gui, st, rec, out)
            ok.append(name); n_station += 1
        except Exception as e:
            fail.append((name, repr(e)))
print("estacoes", n_station)
json.dump({"pack": {"pack_format": 34, "description": "Receitas do Farm & Charm para o Questlog"}},
          open(f"{root}/pack.mcmeta", "w"), indent=2)
shutil.copy(f"{tex}/stove.png", f"{root}/pack.png") if os.path.exists(f"{tex}/stove.png") else None
z = zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED)
for r, _, fs in os.walk(root):
    for f in fs:
        fp = os.path.join(r, f); z.write(fp, os.path.relpath(fp, root))
z.close()
print("ok", len(ok)); print("falhas", fail)
