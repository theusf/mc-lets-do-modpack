"""Renderizador mínimo de modelos de bloco do Minecraft (JSON) para ícone de inventário 16x16."""
import json, math, zipfile
import numpy as np
from PIL import Image

SS = 8          # supersample
SIZE = 16 * SS
SHADE = {"up": 1.0, "down": 0.5, "north": 0.8, "south": 0.8, "east": 0.6, "west": 0.6}


def rot_matrix(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    if axis == "x": return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == "y": return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def face_corners(f, t, face):
    x0, y0, z0 = f; x1, y1, z1 = t
    # cantos na ordem (u0v0, u1v0, u1v1, u0v1) seguindo a convenção do Minecraft
    return {
        "north": [(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)],
        "south": [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)],
        "west":  [(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)],
        "east":  [(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)],
        "up":    [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
        "down":  [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)],
    }[face]


class ModelSource:
    def __init__(self, jar_path):
        self.z = zipfile.ZipFile(jar_path)

    def read_json(self, rl):
        ns, path = rl.split(":") if ":" in rl else ("minecraft", rl)
        try:
            return json.loads(self.z.read(f"assets/{ns}/models/{path}.json"))
        except KeyError:
            if ns != "minecraft":
                raise
            return vanilla_block_model(path)

    def texture(self, rl, vanilla_root):
        ns, path = rl.split(":") if ":" in rl else ("minecraft", rl)
        if ns == "minecraft":
            im = Image.open(f"{vanilla_root}/{path}.png")
        else:
            im = Image.open(self.z.open(f"assets/{ns}/textures/{path}.png"))
        im = im.convert("RGBA")
        return im.crop((0, 0, im.width, im.width))  # primeiro frame de animação


def resolve(model, src):
    """Junta parent/elements/textures/display de um modelo."""
    textures, elements, display = {}, None, {}
    chain = []
    m = model
    while m is not None:
        chain.append(m)
        p = m.get("parent")
        m = src.read_json(p) if p and not p.startswith(("builtin", "minecraft:block/block", "block/block")) else None
    for m in reversed(chain):
        textures.update(m.get("textures", {}))
        if "elements" in m: elements = m["elements"]
        display.update(m.get("display", {}))
    def tex(ref, depth=0):
        while ref.startswith("#") and depth < 10:
            ref = textures.get(ref[1:], ref); depth += 1
        return ref
    return elements or [], tex, display.get("gui", {"rotation": [30, 225, 0], "scale": [0.625] * 3})


def render_model(model_rl, src, vanilla_root, out_px=16, ss=4):
    SIZE = out_px * ss
    model = src.read_json(model_rl)
    elements, tex, gui = resolve(model, src)
    rx, ry, rz = gui.get("rotation", [30, 225, 0])
    scale = gui.get("scale", [0.625] * 3)[0]
    # Minecraft aplica X, depois Y, depois Z (rotação em quaternion XYZ)
    R = rot_matrix("x", rx) @ rot_matrix("y", -ry) @ rot_matrix("z", rz)  # Y no sentido da GUI do jogo

    color = np.zeros((SIZE, SIZE, 4), dtype=np.float64)
    zbuf = np.full((SIZE, SIZE), -1e9)
    cache = {}

    def to_screen(p):
        v = (np.array(p, dtype=float) - 8.0) / 16.0
        v = R @ v * scale
        # tela: x para a direita, y para baixo; z para o observador
        return np.array([(v[0] + 0.5) * SIZE, (0.5 - v[1]) * SIZE, v[2]])

    for el in elements:
        erot = el.get("rotation")
        for face, fd in el.get("faces", {}).items():
            corners = face_corners(el["from"], el["to"], face)
            if erot:
                o = np.array(erot["origin"], dtype=float)
                M = rot_matrix(erot["axis"], erot["angle"])
                corners = [tuple(M @ (np.array(c) - o) + o) for c in corners]
            pts = [to_screen(c) for c in corners]
            a, b, d = pts[0], pts[1], pts[3]
            e1, e2 = (b - a)[:2], (d - a)[:2]
            det = e1[0] * e2[1] - e1[1] * e2[0]
            if abs(det) < 1e-9:   # face degenerada
                continue
            ref = tex(fd["texture"])
            if ref not in cache:
                try: cache[ref] = np.asarray(ref and src.texture(ref, vanilla_root), dtype=np.float64)
                except Exception: cache[ref] = None
            im = cache[ref]
            if im is None: continue
            th, tw = im.shape[:2]
            uv = fd.get("uv")
            if uv is None:
                uv = [0, 0, 16, 16]
            u0, v0, u1, v1 = uv
            rot = fd.get("rotation", 0)
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            X0, X1 = max(0, int(min(xs))), min(SIZE - 1, int(math.ceil(max(xs))))
            Y0, Y1 = max(0, int(min(ys))), min(SIZE - 1, int(math.ceil(max(ys))))
            if X1 < X0 or Y1 < Y0: continue
            gx, gy = np.meshgrid(np.arange(X0, X1 + 1) + 0.5, np.arange(Y0, Y1 + 1) + 0.5)
            px, py = gx - a[0], gy - a[1]
            s = (px * e2[1] - py * e2[0]) / det
            t = (e1[0] * py - e1[1] * px) / det
            inside = (s >= 0) & (s < 1) & (t >= 0) & (t < 1)
            if not inside.any(): continue
            for _ in range(rot // 90):
                s, t = t, 1 - s
            u = u0 + (u1 - u0) * s
            v = v0 + (v1 - v0) * t
            ti = np.clip((u / 16 * tw).astype(int), 0, tw - 1)
            tj = np.clip((v / 16 * th).astype(int), 0, th - 1)
            texel = im[tj, ti]
            depth = a[2] + (b[2] - a[2]) * s + (d[2] - a[2]) * t
            sub_z = zbuf[Y0:Y1 + 1, X0:X1 + 1]
            mask = inside & (texel[..., 3] > 0) & (depth > sub_z)
            shade = SHADE[face]
            sub_c = color[Y0:Y1 + 1, X0:X1 + 1]
            sub_c[mask, :3] = texel[mask, :3] * shade
            sub_c[mask, 3] = 255
            sub_z[mask] = depth[mask]

    img = Image.fromarray(color.clip(0, 255).astype(np.uint8), "RGBA")
    return img.resize((out_px, out_px), Image.BOX)


def _cube(f, t, side, top, bottom=None):
    faces = {d: {"texture": side} for d in ("north", "south", "east", "west")}
    faces["up"] = {"texture": top}; faces["down"] = {"texture": bottom or top}
    for d, fd in faces.items():
        if d in ("north", "south", "east", "west"):
            fd["uv"] = [f[0] if d in ("north", "south") else f[2], 16 - t[1], t[0] if d in ("north", "south") else t[2], 16 - f[1]]
    return {"from": f, "to": t, "faces": faces}


def vanilla_block_model(path):
    """Modelos simples de blocos vanilla usados nas receitas (cubo, laje, tronco)."""
    name = path.split("/")[-1]
    if name == "chest":
        el = _cube([1, 0, 1], [15, 14, 15], "minecraft:block/_chest_side", "minecraft:block/_chest_top")
        el["faces"]["north"]["texture"] = "minecraft:block/_chest_front"
        return {"elements": [el]}
    if name.endswith("_slab"):
        tex = "minecraft:block/" + name[:-5] + "_planks"
        return {"elements": [_cube([0, 0, 0], [16, 8, 16], tex, tex)]}
    if name.endswith("_log"):
        return {"elements": [_cube([0, 0, 0], [16, 16, 16], f"minecraft:block/{name}", f"minecraft:block/{name}_top")]}
    if name in ("melon", "pumpkin"):
        return {"elements": [_cube([0, 0, 0], [16, 16, 16], f"minecraft:block/{name}_side", f"minecraft:block/{name}_top")]}
    if name.endswith("_wood") or name.endswith("_hyphae"):  # tronco com casca em todos os lados
        t = "minecraft:block/" + name.replace("_wood", "_log").replace("_hyphae", "_stem")
        return {"elements": [_cube([0, 0, 0], [16, 16, 16], t, t)]}
    full = lambda side, top, bottom=None: {"elements": [_cube([0, 0, 0], [16, 16, 16], side, top, bottom)]}
    if name == "cube_all": return full("#all", "#all")
    if name.startswith("cube_column"): return full("#side", "#end")
    if name == "cube_bottom_top": return full("#side", "#top", "#bottom")
    if name == "cube_top": return full("#side", "#top", "#side")
    if name in ("hay_block", "podzol"):
        return full(f"minecraft:block/{name}_side", f"minecraft:block/{name}_top",
                    "minecraft:block/dirt" if name == "podzol" else None)
    tex = "minecraft:block/" + name
    return {"elements": [_cube([0, 0, 0], [16, 16, 16], tex, tex)]}
