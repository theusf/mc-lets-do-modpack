"""Renderiza receitas de crafting do Farm & Charm como PNG no estilo da GUI da bancada.

Uso: python3 render.py <gui_crafting_table.png> <saida_dir>
As imagens saem no tamanho real da GUI (1 px de textura = 1 px de GUI), que é como
o Questlog desenha imagens de hover.
"""
import json, os, sys
from PIL import Image, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model3d import ModelSource, render_model
BASE = os.path.dirname(os.path.abspath(__file__))
# Coloque o .jar do Farm & Charm e a pasta de texturas vanilla (assets/minecraft/textures) em ./dados
FC_JAR = os.environ.get("FC_JAR", os.path.join(BASE, "dados", "farm_and_charm.jar"))
SRC = ModelSource(FC_JAR)
K = 4  # resolução: 4 px de imagem por px de GUI

VANILLA = os.environ.get("VANILLA_TEX", os.path.join(BASE, "dados", "minecraft", "textures"))
RECIPES = "data/farm_and_charm/recipe"  # dentro do .jar

# Itens que viram bloco 3D no inventário: textura de bloco usada para o ícone isométrico
BLOCK_ICON = {
    "minecraft:oak_planks": "block/oak_planks",
    "minecraft:bricks": "block/bricks",
    "minecraft:cobblestone": "block/cobblestone",
    "minecraft:oak_log": ("block/oak_log_top", "block/oak_log"),
    "minecraft:copper_ingot": None,
}
BLOCKS = {"minecraft:oak_planks", "minecraft:bricks", "minecraft:cobblestone", "minecraft:oak_log", "minecraft:oak_slab",
          "minecraft:hay_block", "minecraft:white_wool", "minecraft:chest", "minecraft:stone", "minecraft:dirt", "minecraft:podzol"}
# Tags: item representativo
TAG_ICON = {
    "minecraft:planks": "minecraft:oak_planks",
    "minecraft:wooden_slabs": "minecraft:oak_slab",
    "minecraft:logs": "minecraft:oak_log",
    "minecraft:wool": "minecraft:white_wool",
    # o tag farm_and_charm:water_bottles so contem c:buckets/water -> balde de agua
    "farm_and_charm:water_bottles": "minecraft:water_bucket",
    "c:buckets/water": "minecraft:water_bucket",
    "farm_and_charm:barley": "farm_and_charm:barley",
    "farm_and_charm:bones": "minecraft:bone",
    "farm_and_charm:bread": "minecraft:bread",
    "farm_and_charm:butter": "farm_and_charm:butter",
    "farm_and_charm:cabbage": "farm_and_charm:lettuce",
    "farm_and_charm:cooked_beef": "minecraft:cooked_beef",
    "farm_and_charm:corn": "farm_and_charm:corn",
    "farm_and_charm:dough": "farm_and_charm:dough",
    "farm_and_charm:flour": "farm_and_charm:flour",
    "farm_and_charm:milk": "minecraft:milk_bucket",
    "farm_and_charm:oat": "farm_and_charm:oat",
    "farm_and_charm:onion": "farm_and_charm:onion",
    "farm_and_charm:pasta": "farm_and_charm:raw_pasta",
    "farm_and_charm:raw_beef": "minecraft:beef",
    "farm_and_charm:raw_chicken": "minecraft:chicken",
    "farm_and_charm:raw_fishes": "minecraft:cod",
    "farm_and_charm:strawberry": "farm_and_charm:strawberry",
    "farm_and_charm:tomato": "farm_and_charm:tomato",
    "farm_and_charm:wheat": "minecraft:wheat",
}


# plantas altas / itens sem textura propria em item/: usa a textura de bloco equivalente
ALIAS_TEX = {"lilac": "lilac_top", "peony": "peony_top", "rose_bush": "rose_bush_top", "sunflower": "sunflower_front"}


def load(path):
    return Image.open(path).convert("RGBA")


def iso_cube(top, side):
    """Ícone isométrico 16x16 de um bloco, no estilo do inventário."""
    top, side = top.resize((16, 16), Image.NEAREST), side.resize((16, 16), Image.NEAREST)
    S = 4  # supersample
    out = Image.new("RGBA", (16 * S, 16 * S), (0, 0, 0, 0))
    W = 16 * S
    cx = W / 2
    tw, th = W / 2, W / 4  # semi-largura / semi-altura do losango do topo

    def put(face, mapping, shade):
        face = ImageEnhance.Brightness(face).enhance(shade)
        px = face.load()
        o = out.load()
        for y in range(W):
            for x in range(W):
                uv = mapping(x + 0.5, y + 0.5)
                if uv is None:
                    continue
                u, v = uv
                if 0 <= u < 1 and 0 <= v < 1:
                    c = px[int(u * 16), int(v * 16)]
                    if c[3]:
                        o[x, y] = c
    top_y = 0.0
    # topo: losango centrado em (cx, th)
    def m_top(x, y):
        dx, dy = (x - cx) / tw, (y - (top_y + th)) / th
        u, v = (dx + dy + 1) / 2, (dy - dx + 1) / 2
        return (u, v)
    # lado esquerdo
    def m_left(x, y):
        if x > cx: return None
        u = x / cx
        y0 = top_y + th + (x / cx) * th  # aresta superior
        v = (y - y0) / (W - 2 * th)
        return (u, v)
    def m_right(x, y):
        if x < cx: return None
        u = (x - cx) / cx
        y0 = top_y + 2 * th - u * th
        v = (y - y0) / (W - 2 * th)
        return (u, v)
    put(side, m_left, 0.8)
    put(side, m_right, 0.6)
    put(top, m_top, 1.0)
    return out.resize((16, 16), Image.BOX)


def icon(item_id):
    item_id = TAG_ICON.get(item_id.lstrip("#"), item_id.lstrip("#"))
    ns, name = item_id.split(":")
    if ns == "minecraft" and name in ALIAS_TEX:
        name = ALIAS_TEX[name]
    if item_id in BLOCKS or (ns == "minecraft" and (name in ("melon", "pumpkin") or name.endswith(("_wood", "_hyphae")))):
        return render_model(f"minecraft:block/{name}", SRC, VANILLA, 16 * K)
    if ns != "minecraft":
        try:
            model = SRC.read_json(f"{ns}:item/{name}")
        except KeyError:
            model = {}
        parent = model.get("parent", "")
        if parent and "generated" not in parent and "handheld" not in parent:
            return render_model(parent, SRC, VANILLA, 16 * K)
        l0 = model.get("textures", {}).get("layer0")  # ex.: wild_* usam textura de bloco
        if l0:
            lns, lp = l0.split(":") if ":" in l0 else ("minecraft", l0)
            try:
                im = Image.open(SRC.z.open(f"assets/{lns}/textures/{lp}.png")).convert("RGBA")
                return im.crop((0, 0, im.width, im.width)).resize((16 * K, 16 * K), Image.NEAREST)
            except KeyError:
                pass
    for sub in ("item", "block"):
        if ns == "minecraft":
            p = f"{VANILLA}/{sub}/{name}.png"
            im = load(p) if os.path.exists(p) else None
        else:
            try:
                im = Image.open(SRC.z.open(f"assets/{ns}/textures/{sub}/{name}.png")).convert("RGBA")
            except KeyError:
                im = None
        if im is not None:
            return im.crop((0, 0, im.width, im.width)).resize((16 * K, 16 * K), Image.NEAREST)  # 1o frame
    raise FileNotFoundError(item_id)


def ingredient_id(ing):
    if isinstance(ing, list): ing = ing[0]
    if isinstance(ing, str): return ing
    return ing.get("item") or ing.get("id") or "#" + ing["tag"]


def shapeless_grid(recipe):
    """Ingredientes preenchendo a grade 3x3 da esquerda para a direita, linha a linha."""
    grid = [[None] * 3 for _ in range(3)]
    for i, ing in enumerate(recipe["ingredients"][:9]):
        grid[i // 3][i % 3] = ingredient_id(ing)
    return grid


def shaped_grid(recipe):
    pat = recipe["pattern"]
    key = {k: ingredient_id(v) for k, v in recipe["key"].items()}
    grid = [[None] * 3 for _ in range(3)]
    for r, row in enumerate(pat):
        for c, ch in enumerate(row):
            if ch != " ":
                grid[r][c] = key[ch]
    return grid


def draw_count(img, n, x, y):
    """Número de quantidade no canto do slot, com fonte bitmap 3x5 simples."""
    if n <= 1: return
    digits = {
        "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
        "2": ["111", "001", "111", "100", "111"], "3": ["111", "001", "111", "001", "111"],
        "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "111", "001", "111"],
        "6": ["111", "100", "111", "101", "111"], "7": ["111", "001", "001", "001", "001"],
        "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "111"]}
    s = str(n); w = len(s) * 4 - 1
    ox, oy = x + 17 - w, y + 11
    px = img.load()
    for i, d in enumerate(s):
        for r, line in enumerate(digits[d]):
            for c, bit in enumerate(line):
                if bit == "1":
                    X, Y = ox + i * 4 + c, oy + r
                    px[X + 1, Y + 1] = (63, 63, 63, 255)
                    px[X, Y] = (255, 255, 255, 255)


def render(gui, grid, result, count, out):
    s = gui.width // 256
    bg = gui.crop((0, 0, 176 * s, 77 * s)).resize((176 * K, 77 * K), Image.NEAREST)
    for r in range(3):
        for c in range(3):
            if grid[r][c]:
                bg.alpha_composite(icon(grid[r][c]), ((30 + 18 * c) * K, (17 + 18 * r) * K))
    bg.alpha_composite(icon(result), (124 * K, 35 * K))
    layer = Image.new("RGBA", (176, 77), (0, 0, 0, 0))
    draw_count(layer, count, 124, 35)
    bg.alpha_composite(layer.resize((176 * K, 77 * K), Image.NEAREST))
    bg.save(out)


# ---------------------------------------------------------------- estacoes
STATION_ICON = {"bowl": "farm_and_charm:crafting_bowl", "board": "farm_and_charm:cutting_board",
                "mincer": "farm_and_charm:mincer", "silo": "farm_and_charm:silo_wood"}
# posicoes (px de GUI) lidas visualmente nas texturas do mod
POT_SLOTS = [(30 + 18 * c, 17 + 18 * r) for r in range(2) for c in range(3)]
POT_CONTAINER, POT_RESULT = (95, 55), (124, 28)
STOVE_SLOTS = [(29 + 18 * c, 18) for c in range(3)]
STOVE_FUEL, STOVE_RESULT = (42, 48), (126, 42)
_gui_cache = {}


def mod_gui(name):
    if name not in _gui_cache:
        _gui_cache[name] = Image.open(SRC.z.open(f"assets/farm_and_charm/textures/gui/{name}.png")).convert("RGBA")
    return _gui_cache[name]


def station_gui_bg(name):
    g = mod_gui(name); s = g.width // 256
    return g.crop((0, 0, 176 * s, 77 * s)).resize((176 * K, 77 * K), Image.NEAREST)


def put(bg, item, pos, count=1, layer=None):
    bg.alpha_composite(icon(item), (pos[0] * K, pos[1] * K))
    if count > 1 and layer is not None:
        draw_count(layer, count, pos[0], pos[1])


def finish(bg, layer, out):
    bg.alpha_composite(layer.resize((176 * K, 77 * K), Image.NEAREST))
    assert bg.size == (176 * K, 77 * K)
    bg.convert("RGBA").save(out)


def render_gui_station(rec, kind, out):
    """pot / roaster (mesmo GUI, 6 slots + recipiente) e oven (3 slots + combustivel)."""
    layer = Image.new("RGBA", (176, 77), (0, 0, 0, 0))
    res = rec["result"]
    if kind == "oven":
        bg = station_gui_bg("stove_gui")
        for pos, ing in zip(STOVE_SLOTS, rec["ingredients"]): put(bg, ingredient_id(ing), pos)
        put(bg, "minecraft:coal", STOVE_FUEL)
        put(bg, res["id"], STOVE_RESULT, res.get("count", 1), layer)
    else:
        bg = station_gui_bg("pot_gui")
        for pos, ing in zip(POT_SLOTS, rec["ingredients"]): put(bg, ingredient_id(ing), pos)
        cont = rec.get("container")
        if cont and rec.get("requireContainer", True): put(bg, cont["id"], POT_CONTAINER)
        put(bg, res["id"], POT_RESULT, res.get("count", 1), layer)
    finish(bg, layer, out)


def _ing_positions(n):
    if n == 1: return [(48, 35)]
    if n <= 3: return [(30 + 18 * i, 35) for i in range(n)] if n == 3 else [(39, 35), (57, 35)]
    return [(30 + 18 * (i % 2), 26 + 18 * (i // 2)) for i in range(n)]


def render_panel(gui, kind, rec, out):
    """bowl / board / mincer / silo: fundo da bancada + slots, bloco da estacao, seta e resultado."""
    s = gui.width // 256
    bg = gui.crop((0, 0, 176 * s, 77 * s)).resize((176 * K, 77 * K), Image.NEAREST)
    layer = Image.new("RGBA", (176, 77), (0, 0, 0, 0))
    ings = [ingredient_id(i) for i in (rec["ingredients"] if "ingredients" in rec else [rec["ingredient"]])]
    for pos, ing in zip(_ing_positions(len(ings)), ings): put(bg, ing, pos)
    put(bg, STATION_ICON[kind], (93, 17))
    fin = rec.get("finisher")
    if fin: put(bg, ingredient_id(fin), (93, 54))
    res = rec["result"]
    put(bg, res["id"], (124, 35), res.get("count", 1), layer)
    for by in rec.get("byproducts") or []:
        # slot pequeno (copiado da grade da bancada) a direita do resultado
        tile = gui.crop((29 * s, 16 * s, 47 * s, 34 * s)).resize((18 * K, 18 * K), Image.NEAREST)
        bg.alpha_composite(tile, (149 * K, 50 * K))
        put(bg, by["id"], (150, 51), by.get("count", 1), layer)
    finish(bg, layer, out)


if __name__ == "__main__":
    gui = load(sys.argv[1]); outdir = sys.argv[2]; os.makedirs(outdir, exist_ok=True)
    names = sys.argv[3:]
    for name in names:
        rec = json.loads(SRC.z.read(f"{RECIPES}/{name}.json"))
        res = rec["result"]
        render(gui, shaped_grid(rec), res["id"], res.get("count", 1), f"{outdir}/{name}.png")
        print("ok", name)


def _custom_textures():
    """Cria texturas auxiliares (baú e garrafa de água) que o jogo desenha por código."""
    import numpy as np
    blk, itm = f"{VANILLA}/block", f"{VANILLA}/item"
    if not os.path.exists(f"{blk}/_chest_front.png") and os.path.exists(f"{VANILLA}/entity/chest/normal.png"):
        c = load(f"{VANILLA}/entity/chest/normal.png")
        front = Image.new("RGBA", (14, 15)); front.paste(c.crop((14, 14, 28, 19)), (0, 0)); front.paste(c.crop((14, 33, 28, 43)), (0, 5))
        side = Image.new("RGBA", (14, 15)); side.paste(c.crop((0, 14, 14, 19)), (0, 0)); side.paste(c.crop((0, 33, 14, 43)), (0, 5))
        front.paste(c.crop((1, 1, 3, 5)), (6, 3))
        for n, im in (("_chest_front", front), ("_chest_side", side), ("_chest_top", c.crop((14, 0, 28, 14)))):
            im.resize((16, 16), Image.NEAREST).save(f"{blk}/{n}.png")
    if not os.path.exists(f"{itm}/_water_bottle.png"):
        pot, ov = load(f"{itm}/potion.png"), load(f"{itm}/potion_overlay.png")
        a = np.array(ov).astype(float); a[..., 0] *= 0x38 / 255; a[..., 1] *= 0x5D / 255; a[..., 2] *= 0xC6 / 255
        w = Image.new("RGBA", pot.size); w.alpha_composite(Image.fromarray(a.astype("uint8"))); w.alpha_composite(pot)
        w.save(f"{itm}/_water_bottle.png")


_custom_textures()
