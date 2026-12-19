"""Valida config/questlog gerado por gerar-questlog.py.

Uso: python validar_questlog.py <pasta config/questlog> [farm_and_charm.jar] [resourcepack.zip]
Erros fazem o script sair com código 1; avisos (ids vanilla sem textura em tools/dados) não.
"""
import json, os, re, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "config", "questlog")
JAR = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "dados", "farm_and_charm.jar")
PACK = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "..", "resourcepacks", "FC Receitas - Vanilla.zip")
MC_TEX = os.path.join(HERE, "dados", "minecraft", "textures")

errors, warns = [], []
err = lambda m: errors.append(m)
warn = lambda m: warns.append(m)

z = zipfile.ZipFile(JAR)
names = set(z.namelist())
FC = "farm_and_charm"
STATIONS = {"pot": ["pot_cooking"], "roaster": ["roaster"], "oven": ["stove"], "bowl": ["crafting_bowl"],
            "board": ["cutting_board", "cutting_board_assembly"], "mincer": ["mincer"], "silo": ["drying"]}

def load(path):
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception as e:
        err(f"JSON inválido: {path}: {e}"); return None

qdir, cdir = os.path.join(ROOT, "quests"), os.path.join(ROOT, "chapters")
chapters = {f[:-5]: load(os.path.join(cdir, f)) for f in sorted(os.listdir(cdir)) if f.endswith(".json")}
quests = {f[:-5]: load(os.path.join(qdir, f)) for f in sorted(os.listdir(qdir)) if f.endswith(".json")}

def split(i): return i.split(":", 1) if ":" in i else ("minecraft", i)

def check_item(i, ctx):
    if i.startswith("#"): return
    ns, n = split(i)
    if ns == FC:
        if f"assets/{FC}/models/item/{n}.json" not in names: err(f"{ctx}: item {i} sem models/item")
    elif ns == "minecraft":
        if not any(os.path.exists(os.path.join(MC_TEX, d, n + ".png")) for d in ("item", "block")) and \
           not any(os.path.exists(os.path.join(MC_TEX, "block", n + s + ".png")) for s in ("_side", "_front", "_top")):
            warn(f"{ctx}: item minecraft:{n} sem textura em tools/dados (pode estar incompleto)")
    else:
        warn(f"{ctx}: item de outro mod, nao verificado: {i}")

def check_block(b, ctx):
    ns, n = split(b)
    if ns == FC:
        if f"assets/{FC}/blockstates/{n}.json" not in names: err(f"{ctx}: bloco {b} sem blockstates")
    elif ns == "minecraft":
        check_item(b, ctx)

def recipe_exists(img):
    if f"data/{FC}/recipe/{img}.json" in names: return True
    st, _, rest = img.partition("_")
    return any(f"data/{FC}/recipe/{d}/{rest}.json" in names for d in STATIONS.get(st, []))

try:
    pack = set(zipfile.ZipFile(PACK).namelist())
except Exception:
    pack = None; warn(f"resource pack não lido: {PACK}")

total_obj = total_img = 0
for qid, q in quests.items():
    if q is None: continue
    ctx = qid
    ch = q.get("chapter", "").split(":")[-1]
    if ch not in chapters: err(f"{ctx}: capítulo {q.get('chapter')} não existe")
    for r in q.get("requirements", []):
        dep = r.get("quest", "").split(":")[-1]
        if dep not in quests: err(f"{ctx}: dependência {dep} não existe")
    check_item(q["icon"]["item"], ctx + " (ícone)")
    def walk(o):
        global total_obj
        total_obj += 1
        t = o["type"].split(":")[-1]
        if t in ("item_obtain", "item_craft"): check_item(o["item"], f"{ctx}: {o['name']}")
        elif t == "block_place" or t == "block_interact": check_block(o["block"], f"{ctx}: {o['name']}")
        elif t == "advancement":
            ns, p = split(o["advancement"])
            if ns != FC or f"data/{FC}/advancement/{p}.json" not in names: err(f"{ctx}: advancement {o['advancement']} não existe")
        elif t == "entity_tame": check_item(o["entity"], f"{ctx} (entidade)") if False else None
        for sub in o.get("objectives", []): walk(sub)
    for o in q["objectives"]: walk(o)
    for rw in q["rewards"]:
        if rw["type"].endswith("item"): check_item(rw["item"], f"{ctx}: recompensa")
        elif rw["type"].endswith("choice"):
            for c in rw["choices"]: check_item(c["item"], f"{ctx}: recompensa (escolha)")
    for img in re.findall(r"image:fcquests:textures/gui/recipes/([^:)]+)\.png", q["description"]):
        total_img += 1
        if not recipe_exists(img): err(f"{ctx}: imagem {img}.png sem receita correspondente no jar")
        if pack is not None and f"assets/fcquests/textures/gui/recipes/{img}.png" not in pack:
            err(f"{ctx}: imagem {img}.png ausente no resource pack")

# ciclos (DFS)
state = {}
def dfs(n, path):
    if state.get(n) == 2: return
    if state.get(n) == 1: err("ciclo: " + " -> ".join(path + [n])); return
    state[n] = 1
    for r in (quests.get(n) or {}).get("requirements", []):
        d = r["quest"].split(":")[-1]
        if d in quests: dfs(d, path + [n])
    state[n] = 2
for n in quests: dfs(n, [])

by_ch = {}
for q in quests.values():
    if q: by_ch[q["chapter"].split(":")[-1]] = by_ch.get(q["chapter"].split(":")[-1], 0) + 1
print(f"capítulos: {len(chapters)}  quests: {len(quests)}  objetivos: {total_obj}  imagens de receita: {total_img}")
print("quests por capítulo:", ", ".join(f"{c}={n}" for c, n in sorted(by_ch.items(), key=lambda kv: chapters[kv[0]]['order'] if kv[0] in chapters else 99)))
for w in sorted(set(warns)): print("AVISO:", w)
for e in errors: print("ERRO:", e)
print(f"{len(errors)} erro(s), {len(set(warns))} aviso(s)")
sys.exit(1 if errors else 0)
