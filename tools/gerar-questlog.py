import json, os, shutil, zipfile, sys
OUT = sys.argv[1]
shutil.rmtree(OUT, ignore_errors=True)
Q = f"{OUT}/config/questlog/quests"; C = f"{OUT}/config/questlog/chapters"
os.makedirs(Q); os.makedirs(C)

def w(path, d): json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
M = lambda i: "minecraft:" + i
F = lambda i: "farm_and_charm:" + i
def ob(t, n, amt=1, **k): return {"type": "questlog:" + t, "name": n, "required_amount": amt, **k}
def get(item, n, amt=1): return ob("item_obtain", n, amt, item=item)
def craft(item, n, amt=1): return ob("item_craft", n, amt, item=item)
def breed(e, n, amt): return ob("entity_breed", n, amt, entity=e)
def biome(b, n): return ob("visit_biome", n, 1, biome=b)
def adv(a, n): return ob("advancement", n, 1, advancement=a)
def it(item, c=1): return {"type": "questlog:item", "item": item, "count": c}
def xp(n): return {"type": "questlog:experience", "experience": n, "levels": False, "auto_claim": True}
def choice(*opts): return {"type": "questlog:choice", "pick_count": 1, "choices": list(opts)}

DONE = "Concluído! Pegue a recompensa e siga para a próxima."
def quest(chapter, qid, title, icon, desc, objs, rewards, after=None, order=0):
    reqs = after if isinstance(after, list) else ([after] if after else [])
    # Esmeraldas: 1 a cada 50 de XP (pagam os pedreiros do Builders OG). Missões que já dão esmeraldas ficam como estão.
    xp_total = sum(r.get("experience", 0) for r in rewards if r.get("type") == "questlog:experience")
    if xp_total and not any(r.get("item") == M("emerald") for r in rewards):
        rewards = rewards + [it(M("emerald"), max(2, round(xp_total / 50)))]
    w(f"{Q}/{qid}.json", {
        "title": title, "description": desc, "description_completed": DONE,
        "icon": {"item": icon}, "chapter": "questlog:" + chapter, "sort_order": order,
        "requirements": [{"type": "questlog:quest_complete", "quest": "questlog:" + r} for r in reqs],
        "objectives": objs, "rewards": rewards})

def chain(chapter, first_after, items, start=0):
    a = first_after
    for n, (qid, *rest) in enumerate(items):
        quest(chapter, qid, *rest, after=a, order=start + n); a = qid
    return a

w(f"{C}/main.json", {"name": "1. Estabelecendo", "icon": {"item": M("chest")}, "order": 1, "default_chapter": True, "hidden": False})
w(f"{C}/mineracao.json", {"name": "2. Mineração Pesada", "icon": {"item": M("iron_pickaxe")}, "order": 2, "default_chapter": False, "hidden": False})
w(f"{C}/terra.json", {"name": "3. Terra e Criação", "icon": {"item": M("wheat")}, "order": 3, "default_chapter": False, "hidden": False})

# ---------- Capítulo 1: Estabelecendo ----------
end1 = chain("main", None, [
("c1_welcome", "Bem-vindo à Fazenda", M("book"),
 "A meta deste pack é uma fazenda e uma cozinha completas com o Farm & Charm.\n\nAs estações do mod pedem muito recurso, então os primeiros capítulos são sobre juntar estoque.\n\nAs metas de itens contam o que está no seu inventário: segure os itens na hora de completar.",
 [ob("read", "Ler esta quest")], [it(M("bread"), 16)]),
("c1_wood", "Serraria", M("oak_log"),
 "Silos, troughs, Cutting Boards e cercas consomem muita madeira. Monte um bom estoque antes de construir.",
 [get("#minecraft:logs", "Obter 4 packs de troncos", 256)], [it(M("iron_axe")), xp(150)]),
("c1_stone", "Pedreira", M("cobblestone"),
 "Pedra vira fornalhas, caminhos e a base da sua casa. O Stove do Farm & Charm também pede tijolos, então guarde argila quando achar.",
 [get(M("cobblestone"), "Obter 4 packs de pedregulho", 256), get(M("clay_ball"), "Obter 32 bolas de argila", 32)],
 [it(M("bricks"), 16), xp(150)]),
("c1_coal", "Combustível", M("coal"),
 "O Stove queima carvão como uma fornalha. Junte bastante: você vai cozinhar muito.",
 [get(M("coal"), "Obter 2 packs de carvão", 128)], [it(M("torch"), 64), xp(150)]),
("c1_food", "Despensa de Carne", M("cooked_beef"),
 "Comida pronta para as longas sessões de mineração do próximo capítulo.",
 [ob("or", "Juntar 1 pack de carne cozida (qualquer tipo)", 1, objectives=[
   get(M("cooked_beef"), "64 bifes", 64), get(M("cooked_porkchop"), "64 costeletas", 64),
   get(M("cooked_chicken"), "64 frangos assados", 64), get(M("cooked_mutton"), "64 carneiros assados", 64)])],
 [it(M("golden_carrot"), 16), xp(200)]),
("c1_storage", "Armazém", M("barrel"),
 "Uma fazenda grande precisa de organização. Monte um armazém com baús ou barris.",
 [ob("or", "Colocar 16 baús ou barris", 1, objectives=[
   ob("block_place", "16 baús", 16, block=M("chest")), ob("block_place", "16 barris", 16, block=M("barrel"))])],
 [choice(it(M("iron_ingot"), 16), it(M("hopper"), 4), it(M("name_tag"), 2)), xp(200)]),
])

# Construtora: missão paralela, depende só das boas-vindas (mod Builders OG)
B = lambda i: "buildersog:" + i
quest("main", "c1_builders", "Construtora da Vila", B("construction_desk"),
 "Não quer construir a casa na mão? Contrate uma equipe de pedreiros.\n\n"
 "Como fazer:\n"
 "1. Coloque a Mesa de Obras no chão. A casa vai ser construída atrás dela.\n"
 "2. Clique na mesa e escolha a planta com as setas. Um holograma mostra onde a casa vai ficar. Dá para girar e mover.\n"
 "3. A aba Materiais mostra o que falta. Coloque os materiais nos espaços da mesa (funil também serve).\n"
 "4. Clique em Contratar para pagar em esmeraldas: 1 a cada 100 blocos, mais 2 por pedreiro. Elas saem do inventário primeiro e depois da mesa.\n"
 "5. Os pedreiros aparecem, limpam o terreno e constroem bloco por bloco. Se faltar material, eles esperam você colocar mais.\n\n"
 "Dicas:\n"
 "- Outra mesa: 3 papéis em cima, tábua + bancada de trabalho + tábua no meio, 2 tábuas embaixo.\n"
 "- A Trena copia uma construção sua: clique em dois cantos opostos e agache + clique para salvar como planta.\n"
 "- Esmeraldas: venda a colheita para os villagers fazendeiros.",
 [ob("read", "Ler esta quest")],
 [it(B("construction_desk")), it(B("measuring_tape")), it(M("emerald"), 16), xp(150)],
 after="c1_welcome", order=10)

# ---------- Capítulo 2: Mineração Pesada ----------
end2 = chain("mineracao", end1, [
("c2_iron1", "Um Pack de Ferro", M("iron_ingot"),
 "Ferro é o recurso mais importante do Farm & Charm: quase toda estação de cozinha usa. A cozinha completa pede uns 17 lingotes, fora ferramentas e máquinas.",
 [get(M("iron_ingot"), "Obter 1 pack de lingotes de ferro", 64)], [it(M("coal"), 32), xp(300)]),
("c2_copper", "Cobre para o Silo", M("copper_ingot"),
 "O Silo de Cobre do Farm & Charm usa 8 lingotes de cobre em volta de um Silo de madeira. Silos secam grãos e fazem Fertilizer.",
 [get(M("copper_ingot"), "Obter 1 pack de lingotes de cobre", 64)], [xp(250)]),
("c2_gold", "Ouro", M("gold_ingot"),
 "Ouro vira cenouras douradas e maçãs douradas, ótimas para criar animais e sobreviver.",
 [get(M("gold_ingot"), "Obter 32 lingotes de ouro", 32)], [it(M("golden_apple"), 2), xp(250)]),
("c2_redstone_lapis", "Redstone e Lápis", M("redstone"),
 "Lápis vai para os encantamentos. Redstone serve para automatizar a fazenda depois.",
 [get(M("redstone"), "Obter 1 pack de redstone", 64), get(M("lapis_lazuli"), "Obter 32 lápis-lazúli", 32)],
 [it(M("experience_bottle"), 8), xp(250)]),
("c2_diamonds", "Diamantes", M("diamond"),
 "Diamantes ficam bem fundo, perto do nível de lava. O Farm & Charm também tem o Cleaver de Diamante.",
 [get(M("diamond"), "Obter 10 diamantes", 10)], [xp(400)]),
("c2_silk", "Toque Suave", M("enchanted_book"),
 "Encante uma picareta com Toque Suave (Silk Touch) na mesa de encantamento. Livro na bigorna não conta. Com ela você pega o bloco de minério inteiro, e isso vai valer muito no próximo passo.",
 [ob("enchant", "Encantar com Toque Suave", 1, enchantment=M("silk_touch"))],
 [it(M("lapis_lazuli"), 32), xp(300)]),
("c2_mincer", "O Segredo do Mincer", F("mincer"),
 "O Mincer do Farm & Charm moe minério e rende mais: 1 bloco de minério de ferro vira 3 raw iron, e cobre, ouro, redstone e lápis também rendem mais.\n\n[Passe o mouse aqui para ver a receita do Mincer](image:fcquests:textures/gui/recipes/mincer.png:176:77)\n\nColoque o minério e segure o botão direito para girar a manivela.",
 [craft(F("mincer"), "Fabricar o Mincer"), ob("block_interact", "Usar o Mincer", 1, block=F("mincer"))],
 [it(M("iron_ingot"), 16), xp(300)]),
("c2_iron2", "Reserva de Ferro", M("iron_block"),
 "Use o Mincer com minério pego por Toque Suave e dobre sua produção de ferro.\n\nOs lingotes precisam estar no inventário ao mesmo tempo.",
 [get(M("iron_ingot"), "Ter 2 packs de lingotes de ferro no inventário", 128)],
 [choice(it(M("iron_block"), 4), it(M("diamond"), 3), it(M("golden_apple"), 4)), xp(500)]),
])

# ---------- Capítulo 3: Terra e Criação ----------
end3 = chain("terra", end1, [
("c3_wheat", "Campo de Trigo", M("wheat"),
 "Trigo vira farinha no Mincer, ração de galinha e pão. Plante grande.",
 [get(M("wheat"), "Colher 3 packs de trigo", 192)], [it(M("hay_block"), 8), xp(250)]),
("c3_roots", "Horta de Raízes", M("carrot"),
 "Cenoura, batata e beterraba entram em quase todos os pratos assados do Farm & Charm.",
 [get(M("carrot"), "1 pack de cenouras", 64), get(M("potato"), "1 pack de batatas", 64), get(M("beetroot"), "32 beterrabas", 32)],
 [it(M("bone_meal"), 32), xp(250)]),
("c3_sugar", "Canavial", M("sugar_cane"),
 "Açúcar entra na sopa de tomate, no bolo de morango e no fermento (Yeast).",
 [get(M("sugar_cane"), "Obter 1 pack de cana-de-açúcar", 64)], [xp(150)]),
("c3_ranch", "Rancho", M("lead"),
 "Monte cercados grandes para cada animal. Os pratos do mod usam carne, leite, ovos e lã.",
 [breed(M("cow"), "Reproduzir 6 vacas", 6), breed(M("pig"), "Reproduzir 6 porcos", 6),
  breed(M("chicken"), "Reproduzir 6 galinhas", 6), breed(M("sheep"), "Reproduzir 6 ovelhas", 6)],
 [it(M("lead"), 4), it(M("golden_carrot"), 16), xp(400)]),
("c3_pantry", "Despensa da Fazenda", M("milk_bucket"),
 "Leite vira manteiga no Crafting Bowl, ovos entram nos assados e lã vira barbante para a Rope.",
 [get(M("egg"), "32 ovos", 32), get(M("leather"), "32 couros", 32), get("#minecraft:wool", "32 lãs", 32), get(M("milk_bucket"), "4 baldes de leite", 4)],
 [it(M("bucket"), 4), xp(300)]),
])

# Exploração depende do capítulo 3 começar e não da mineração
end3b = chain("terra", "c3_wheat", start=10, items=[
("c3_explore", "Expedição pelos Biomas", M("compass"),
 "O Farm & Charm espalha plantas selvagens por biomas diferentes:\n- Planície e savana: cevada, tomate e milho.\n- Meadow e taiga: aveia.\n- Floresta e pântano: urtiga e ribwort.\nProcure também os Campos Abandonados, plantações antigas cheias de colheita.",
 [biome(M("plains"), "Visitar uma planície"), biome(M("savanna"), "Visitar uma savana"),
  biome(M("meadow"), "Visitar um meadow"), biome(M("taiga"), "Visitar uma taiga"), biome(M("swamp"), "Visitar um pântano")],
 [it(M("spyglass")), xp(300)]),
("c3_wild", "Colheita Selvagem", F("barley"),
 "Colete as plantas selvagens do Farm & Charm. Elas são a semente de toda a cozinha do mod.",
 [get(F("barley"), "16 cevadas", 16), get(F("oat"), "16 aveias", 16), get(F("corn"), "8 milhos", 8),
  get(F("tomato"), "8 tomates", 8), get(F("onion"), "8 cebolas", 8), get(F("lettuce"), "8 alfaces", 8),
  get(F("strawberry"), "8 morangos", 8)],
 [choice(it(M("iron_ingot"), 24), it(M("bone_meal"), 64), it(M("golden_carrot"), 24)), xp(500)]),
("c3_herbs", "Ervas Medicinais", F("wild_nettle"),
 "Urtiga e ribwort viram chás no Cooking Pot: urtiga cura na hora e ribwort dá regeneração.",
 [get(F("wild_nettle"), "8 urtigas", 8), get(F("wild_ribwort"), "8 ribworts", 8)],
 [it(M("glass_bottle"), 16), xp(250)]),
])

# ---------- Capítulos 4 a 8: cozinha, pratos, fazenda, animais, banquete ----------
w(f"{C}/cozinha.json", {"name": "4. Primeira Cozinha", "icon": {"item": F("stove")}, "order": 4, "default_chapter": False, "hidden": False})
w(f"{C}/pratos.json", {"name": "5. Panela, Assadeira e Forno", "icon": {"item": F("roaster")}, "order": 5, "default_chapter": False, "hidden": False})
w(f"{C}/fazenda.json", {"name": "6. Fazenda Viva", "icon": {"item": F("water_sprinkler")}, "order": 6, "default_chapter": False, "hidden": False})
w(f"{C}/animais.json", {"name": "7. Animais Felizes", "icon": {"item": F("chicken_coop")}, "order": 7, "default_chapter": False, "hidden": False})
w(f"{C}/banquete.json", {"name": "8. Banquete", "icon": {"item": F("farmers_breakfast")}, "order": 8, "default_chapter": False, "hidden": False})

def place(block, n, amt=1): return ob("block_place", n, amt, block=block)
def tame(entity, n): return ob("entity_tame", n, 1, entity=entity)
def R(img, label): return f"[Receita: {label}](image:fcquests:textures/gui/recipes/{img}.png:176:77)"
def D(why, steps=(), ingr=(), recipes=(), extra=()):
    """Monta a descrição: motivo, 'Como fazer:' numerado, 'Ingredientes:' e imagens de receita."""
    parts = [why]
    if steps: parts.append("Como fazer:\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)))
    if ingr: parts.append("Ingredientes:\n" + "\n".join(f"- {s}" for s in ingr))
    parts += list(extra)
    if recipes: parts.append("\n".join(R(i, l) for i, l in recipes))
    return "\n\n".join(parts)

HOLD = "Para completar, tenha todos os itens pedidos no inventário ao mesmo tempo. Não coma antes!"
OPEN = "Colocar o bloco só conta depois que esta missão é desbloqueada. Se já tinha colocado antes, quebre e coloque de novo."
POT_REM = "Lembrete: o Cooking Pot fica em cima de um Stove aceso, leva até 6 ingredientes e o recipiente, e demora 45 s."
STOVE_REM = "Lembrete: o Stove leva até 3 ingredientes mais combustível e termina cada prato em uns 12 s."
ROAST_REM = "Lembrete: o Roaster fica em cima de um Stove aceso, leva até 6 ingredientes e uma tigela, e demora 45 s."
BOWL_REM = "Lembrete: no Crafting Bowl, clique com os ingredientes (até 4) e depois segure o botão direito de mão vazia por uns 8 s."
BOARD_REM = "Lembrete: coloque o Cleaver na Cutting Board e segure o botão direito com o ingrediente para cortar."

# ===== 4. Primeira Cozinha =====
quest("cozinha", "c4_board", "Tábua e Cutelo", F("cutting_board"),
 D("A Cutting Board é o balcão do açougueiro: ela transforma carne crua e lã em ingredientes de verdade.",
   ["Faça a Cutting Board (1 graveto e 2 tábuas) e o Iron Cleaver (3 lingotes de ferro e 1 graveto) na bancada.",
    "Coloque a Cutting Board em cima de um bloco.",
    "Com o Cleaver na mão, clique com o botão direito na tábua: ele fica cravado nela.",
    "Agora pegue o ingrediente na mão (ex.: carne crua) e segure o botão direito na tábua até cortar. O Iron Cleaver pede 5 cortes por item (o de diamante 3, o de netherite 1).",
    "Para recuperar o Cleaver, clique na tábua de mão vazia.",
    "Dica: 1 lã dá 4 barbantes e 1 cana-de-açúcar dá 2 açúcares. Machado na tábua descasca tronco (segure o botão direito com um tronco). A tábua também monta receitas: sem Cleaver nela, coloque os ingredientes um a um e clique de mão vazia. Errou? Agache + botão direito devolve o último.",
    HOLD],
   recipes=[("cutting_board", "Cutting Board"), ("iron_cleaver", "Iron Cleaver")]),
 [get(F("cutting_board"), "Cutting Board"), get(F("iron_cleaver"), "Iron Cleaver"),
  adv("farm_and_charm:main/use_cutting_board", "Usar a Cutting Board (conquista Chop Chop)")],
 [it(M("beef"), 16), xp(200)], after=["c3_wild", "c3_pantry", "c2_mincer"], order=0)

quest("cozinha", "c4_cuts", "Açougue da Fazenda", F("minced_beef"),
 D("Carne crua cortada rende ingredientes que viram pratos: ninguém aqui desperdiça um porquinho (quase ninguém).",
   [BOARD_REM,
    "Porkchop vira 2 Bacon, Beef vira 1 Minced Beef, Chicken vira 3 Chicken Parts (e ainda cai uma pena) e Mutton vira 1 Lamb Ham.",
    "Para os números: 4 Porkchops dão os 8 Bacon, 8 Beef dão os 8 Minced Beef, 3 Chickens dão os 9 Chicken Parts e 4 Mutton dão os 4 Lamb Ham.",
    HOLD],
   ["Bacon: 1 Porkchop = 2 Bacon", "Minced Beef: 1 Beef = 1", "Chicken Parts: 1 Chicken = 3", "Lamb Ham: 1 Mutton = 1"],
   [("board_bacon", "Bacon"), ("board_minced_beef", "Minced Beef"), ("board_chicken_parts", "Chicken Parts"), ("board_lamb_ham", "Lamb Ham")]),
 [get(F("bacon"), "8 Bacon", 8), get(F("minced_beef"), "8 Minced Beef", 8),
  get(F("chicken_parts"), "9 Chicken Parts", 9), get(F("lamb_ham"), "4 Lamb Ham", 4)],
 [it(M("campfire"), 2), xp(250)], after="c4_board", order=1)

quest("cozinha", "c4_campfire", "Churrasco", F("cooked_minced_beef"),
 D("Bacon, Minced Beef, Chicken Parts e Lamb Ham assam direto na fogueira e viram carne pronta para comer.",
   ["Coloque uma Campfire no chão.",
    "Ponha uma dessas carnes preparadas em cima e espere assar (cerca de 30 s).",
    "Pegue a carne assada. A conquista Campfire Cuisine conta ao ter uma carne de fogueira (Cooked Bacon, Cooked Minced Beef, Cooked Chicken Parts ou Cooked Lamb Ham) no inventário."],
   recipes=[]),
 [adv("farm_and_charm:main/campfire_meats", "Cozinhar carne preparada na fogueira (Campfire Cuisine)")],
 [it(M("coal"), 32), xp(150)], after="c4_cuts", order=2)

quest("cozinha", "c4_stove", "O Coração da Cozinha", F("stove"),
 D("O Stove assa, e o calor dele também aquece o Cooking Pot e o Roaster em cima. Sem ele, nada de panela.",
   ["Faça o Stove na bancada (veja a receita) e coloque no chão.",
    "Clique nele com o botão direito para abrir. Ponha combustível (carvão serve) e até 3 ingredientes: ele começa a assar sozinho. Cada prato leva uns 12 s e dá experiência ao ser pego.",
    "Enquanto está aceso, ele esquenta o Cooking Pot ou o Roaster colocado em cima. Se a panela não esquentar, ponha algo para assar no Stove junto com o carvão.",
    "A grelha no topo tem 4 espaços: clique com a carne para colocar, clique para virar e agache + clique para tirar.",
    "Para apagar, clique com uma garrafa de água."],
   ["Stove: 3 lingotes de ferro + 5 tijolos + 1 Campfire"],
   [("stove", "Stove")]),
 [adv("farm_and_charm:main/place_stove", "Colocar o Stove (conquista Dinner Is Coming)")],
 [it(M("coal_block"), 4), xp(300)], after="c4_cuts", order=3)

quest("cozinha", "c4_bowl", "Braço Forte", F("crafting_bowl"),
 D("O Crafting Bowl é a tigela de mexer: manteiga, massa e saladas saem daqui. É treino de bíceps com direito a xp.",
   ["Faça o Crafting Bowl (5 lajes de madeira, 1 lingote de ferro e 1 graveto) e coloque no chão.",
    "Clique no bowl com os ingredientes na mão (até 4 ao todo).",
    "Com a mão vazia, segure o botão direito para mexer. Mexendo firme leva uns 8 s.",
    "Pegue o resultado.",
    "A Butter sai de 1 balde de leite: mexa e você recebe 4. Com 8 Butter você já tem a meta (2 baldes de leite).",
    HOLD],
   ["Butter: 1 balde de leite = 4 Butter (o balde de leite vem do capítulo 3)."],
   [("crafting_bowl", "Crafting Bowl"), ("bowl_butter", "Butter")]),
 [get(F("crafting_bowl"), "Crafting Bowl"), get(F("butter"), "8 Butter", 8)],
 [it(M("bucket"), 2), xp(250)], after="c4_board", order=4)

quest("cozinha", "c4_oven1", "Primeiros Assados", F("roasted_corn"),
 D("Dois pratos simples no Stove para estrear a cozinha. Cheiro de milho assado é a melhor propaganda.",
   [STOVE_REM,
    "Ponha carvão e os ingredientes de um prato no Stove e espere uns 12 s.",
    "Pegue o prato. A experiência vem junto.",
    HOLD],
   ["Roasted Corn: 2 Corn + 1 Butter", "Stuffed Chicken: 1 Onion + 1 Chicken (cru, inteira) + 1 Carrot",
    "Os Corn e Onion vêm da Colheita Selvagem ou da sua plantação."],
   [("oven_roasted_corn", "Roasted Corn"), ("oven_stuffed_chicken", "Stuffed Chicken")]),
 [get(F("roasted_corn"), "2 Roasted Corn", 2), get(F("stuffed_chicken"), "2 Stuffed Chicken", 2)],
 [it(F("corn"), 16), xp(300)], after=["c4_stove", "c4_bowl"], order=5)

quest("cozinha", "c4_pot", "Panela no Fogo", F("cooking_pot"),
 D("O Cooking Pot faz sopas, chás e fermento. Sem fogo embaixo ela não esquenta.",
   ["Faça o Cooking Pot na bancada (veja a receita).",
    "Coloque em cima de um Stove aceso. Magma ou um caldeirão de lava embaixo também servem.",
    "Ponha até 6 ingredientes e o recipiente (tigela; frasco de vidro para chá).",
    "Espere 45 s e pegue o prato.",
    "A conquista Potluck Preparations conta ao fazer e colocar o Cooking Pot."],
   ["Cooking Pot: 5 lingotes de ferro + 1 pá de madeira"],
   [("cooking_pot", "Cooking Pot")]),
 [adv("farm_and_charm:main/place_cooking_pot", "Colocar o Cooking Pot (conquista Potluck Preparations)")],
 [it(M("bowl"), 16), xp(250)], after="c4_stove", order=6)

quest("cozinha", "c4_soup1", "Sopa do Dia", F("simple_tomato_soup"),
 D("Duas sopas fáceis para a panela estrear: uma de tomate com açúcar, outra de batata com cebola.",
   [POT_REM,
    "Faça uma sopa por vez: ponha os ingredientes dela e 1 tigela. Cada rodada rende 1, então faça cada receita 2 vezes.",
    "Espere 45 s e pegue as sopas.",
    HOLD],
   ["Simple Tomato Soup: 2 Tomato + 1 Sugar + 1 tigela", "Potato Soup: 1 Potato + 1 Onion + 1 tigela"],
   [("pot_simple_tomato_soup", "Simple Tomato Soup"), ("pot_potato_soup", "Potato Soup")]),
 [get(F("simple_tomato_soup"), "2 Simple Tomato Soup", 2), get(F("potato_soup"), "2 Potato Soup", 2)],
 [it(F("tomato"), 16), xp(300)], after="c4_pot", order=7)

quest("cozinha", "c4_yeast", "Fermento e Farinha", F("yeast"),
 D("Farinha e fermento são a base de toda massa. Sem eles, o pão fica só na vontade.",
   ["Farinha: no Mincer, clique com trigo na mão e segure o botão direito para girar a manivela. 1 trigo vira 4 Flour, que caem embaixo.",
    "Fermento: no Cooking Pot aceso, ponha 1 Sugar, 1 balde de água e 1 Wheat, mais 1 tigela. Em 45 s saem 12 Yeast.",
    HOLD],
   ["Flour: 1 Wheat (no Mincer) = 4", "Yeast: 1 Sugar + 1 balde de água + 1 Wheat + 1 tigela = 12"],
   [("mincer_flour", "Flour"), ("pot_yeast", "Yeast")]),
 [get(F("flour"), "32 Flour", 32), get(F("yeast"), "12 Yeast", 12)],
 [it(M("sugar"), 16), xp(250)], after="c4_pot", order=8)

quest("cozinha", "c4_bread", "Pão da Fazenda", F("farmers_bread"),
 D("Dough e Farmer's Bread: a massa que vira pão, bolo e macarrão mais à frente. Aqui a cozinha ganha ritmo de padaria.",
   [BOWL_REM,
    "Dough: no Crafting Bowl, ponha 1 Flour, 1 Yeast e 1 balde de água. Mexa de mão vazia e saem 5 Dough.",
    STOVE_REM,
    "Farmer's Bread: no Stove, ponha 1 Dough e 1 balde de água. Saem 3 pães.",
    "Atenção: assar gasta massa. Faça as 10 Dough primeiro e mais massa depois, se precisar, porque as metas contam o que está no inventário agora.",
    HOLD],
   ["Dough: 1 Flour + 1 Yeast + 1 balde de água = 5", "Farmer's Bread: 1 Dough + 1 balde de água = 3"],
   [("bowl_dough", "Dough"), ("oven_farmers_bread", "Farmer's Bread")]),
 [get(F("dough"), "10 Dough", 10), get(F("farmers_bread"), "6 Farmer's Bread", 6)],
 [choice(it(M("golden_carrot"), 16), it(M("diamond"), 2), it(M("honey_bottle"), 4)), xp(500)],
 after=["c4_yeast", "c4_bowl"], order=9)

# ===== 5. Panela, Assadeira e Forno =====
quest("pratos", "c5_tea", "Hora do Chá", F("nettle_tea"),
 D("Chás dão efeitos: Strawberry Tea dá Haste, Nettle Tea cura na hora e Ribwort Tea dá regeneração. Mindinho para fora, por favor.",
   [POT_REM,
    "Aqui o recipiente é o frasco de vidro (Glass Bottle), não a tigela.",
    "Em cada chá: 1 balde de água + 2 plantas iguais + 1 frasco de vidro.",
    "Espere 45 s e pegue o chá.",
    HOLD],
   ["Nettle Tea: 1 balde de água + 2 Wild Nettle + 1 Glass Bottle", "Ribwort Tea: 1 balde de água + 2 Wild Ribwort + 1 Glass Bottle",
    "Strawberry Tea: 1 balde de água + 2 Strawberry + 1 Glass Bottle"],
   [("pot_nettle_tea", "Nettle Tea"), ("pot_ribwort_tea", "Ribwort Tea"), ("pot_strawberry_tea", "Strawberry Tea")]),
 [get(F("nettle_tea"), "1 Nettle Tea"), get(F("ribwort_tea"), "1 Ribwort Tea"), get(F("strawberry_tea"), "1 Strawberry Tea")],
 [it(M("glass_bottle"), 16), xp(300)], after=["c4_bread", "c3_herbs"], order=0)

quest("pratos", "c5_soups", "Caldeirão Cheio", F("onion_soup"),
 D("Mais três sopas para a panela. Pão na sopa de cebola e farinha no mingau de milho: nada se perde.",
   [POT_REM,
    "Faça uma sopa por vez: ingredientes + 1 tigela, 45 s. Cada rodada rende 1, então faça cada receita 2 vezes.",
    HOLD],
   ["Barley Soup: 2 Barley + 1 balde de água + 1 ovo + 1 tigela", "Onion Soup: 1 Farmer's Bread + 2 Onion + 1 tigela",
    "Corn Grits: 2 Corn + 1 Flour + 1 tigela"],
   [("pot_barley_soup", "Barley Soup"), ("pot_onion_soup", "Onion Soup"), ("pot_corn_grits", "Corn Grits")]),
 [get(F("barley_soup"), "2 Barley Soup", 2), get(F("onion_soup"), "2 Onion Soup", 2), get(F("corn_grits"), "2 Corn Grits", 2)],
 [it(M("bowl"), 16), xp(350)], after="c4_bread", order=1)

quest("pratos", "c5_goulash", "Goulash de Respeito", F("goulash"),
 D("O prato-chefe da panela. Ele leva uma Simple Tomato Soup já pronta como base.",
   [POT_REM,
    "Faça a Simple Tomato Soup primeiro (2 Tomato + 1 Sugar + tigela).",
    "Depois ponha os ingredientes no pot. Este prato não pede tigela vazia: a da sopa já serve.",
    "Espere 45 s e pegue o Goulash.",
    "Dica: a Simple Tomato Soup é gasta no preparo, então faça 2 sopas para os 2 Goulash."],
   ["Goulash: 1 Onion + 1 Cooked Beef + 1 Simple Tomato Soup + 1 Carrot + 1 Potato",
    "Cooked Beef é o bife vanilla (assado na fornalha ou na fogueira)."],
   [("pot_goulash", "Goulash"), ("pot_simple_tomato_soup", "Simple Tomato Soup")]),
 [get(F("goulash"), "2 Goulash", 2)],
 [it(M("cooked_beef"), 32), xp(400)], after="c5_soups", order=2)

quest("pratos", "c5_cook_all", "Mestre da Panela", F("goulash"),
 D("A conquista Culinary Conqueror pede todos os pratos do Cooking Pot, feitos pelo menos uma vez. Quase todos você já fez nas missões anteriores.",
   ["Faça cada prato abaixo no Cooking Pot.",
    "A conquista conta o que você já fez. Se faltar algum, repita a receita.",
    "Os 10 pratos: Barley Soup, Corn Grits, Goulash, Nettle Tea, Onion Soup, Potato Soup, Ribwort Tea, Simple Tomato Soup, Strawberry Tea e Yeast."]),
 [adv("farm_and_charm:main/cook_everything", "Fazer todos os pratos do Cooking Pot (Culinary Conqueror)")],
 [it(M("diamond"), 3), xp(800)], after=["c5_tea", "c5_goulash"], order=3)

quest("pratos", "c5_roaster", "Assadeira Nova", F("roaster"),
 D("O Roaster é a assadeira: pratos de carne e café da manhã saem dele. Funciona como o Cooking Pot, em cima do fogo.",
   ["Faça o Roaster na bancada (veja a receita).",
    "Coloque em cima de um Stove aceso (magma ou caldeirão de lava também servem).",
    "Ponha até 6 ingredientes e 1 tigela. Espere 45 s e pegue o prato.",
    "A conquista Roast and Boast conta ao fazer e colocar o Roaster."],
   ["Roaster: 5 lingotes de ferro + 3 pepitas de ferro"],
   [("roaster", "Roaster")]),
 [adv("farm_and_charm:main/place_roaster", "Colocar o Roaster (conquista Roast and Boast)")],
 [it(F("butter"), 8), xp(250)], after="c4_bread", order=4)

quest("pratos", "c5_breakfast", "Café Reforçado", F("bacon_with_eggs"),
 D("Bacon com ovos, panquecas e aveia: o café que põe o fazendeiro de pé antes do galo.",
   [ROAST_REM,
    "Bacon with Eggs e Oat Pancake saem do Roaster com 1 tigela. Oatmeal with Strawberries sai do Crafting Bowl.",
    "Para a aveia, ponha leite (balde), Oat e Strawberry no bowl e mexa de mão vazia por uns 8 s.",
    HOLD],
   ["Bacon with Eggs: 2 Bacon + 2 ovos + 1 Butter + tigela = 3",
    "Oat Pancake: 3 Oat + 1 Dough + 1 Butter + 1 Strawberry + tigela = 3",
    "Oatmeal with Strawberries (Crafting Bowl): 1 balde de leite + 1 Oat + 1 Strawberry = 2"],
   [("roaster_bacon_with_eggs", "Bacon with Eggs"), ("roaster_oat_pancake", "Oat Pancake"),
    ("bowl_oatmeal_with_strawberries", "Oatmeal with Strawberries")]),
 [get(F("bacon_with_eggs"), "3 Bacon with Eggs", 3), get(F("oat_pancake"), "3 Oat Pancake", 3),
  get(F("oatmeal_with_strawberries"), "2 Oatmeal with Strawberries", 2)],
 [it(F("strawberry"), 16), xp(350)], after="c5_roaster", order=5)

quest("pratos", "c5_fish", "Peixe na Brasa", F("cooked_cod"),
 D("Peixe de assadeira, com legumes e manteiga. Atenção: valem os pratos do Farm & Charm, não o peixe assado vanilla.",
   [ROAST_REM,
    "Pesque (ou mate) um Cod e um Salmon crus.",
    "Ponha os ingredientes e 1 tigela. Espere 45 s e pegue o prato.",
    HOLD],
   ["Roasted Cod: 1 Carrot + 1 Lettuce + 1 Cod cru + 1 Butter + tigela",
    "Roasted Salmon: 1 Corn + 1 Lettuce + 1 Salmon cru + 1 Butter + tigela"],
   [("roaster_cooked_cod", "Roasted Cod"), ("roaster_cooked_salmon", "Roasted Salmon")]),
 [get(F("cooked_cod"), "1 Roasted Cod"), get(F("cooked_salmon"), "1 Roasted Salmon")],
 [it(M("fishing_rod")), xp(300)], after="c5_roaster", order=6)

quest("pratos", "c5_meats", "Prato Feito", F("lamb_with_corn"),
 D("Cinco pratos de carne no Roaster. Um deles leva Raw Pasta, que sai da massa na Cutting Board ou no Mincer (como na missão Domingo de Macarrão).",
   [ROAST_REM,
    "Faça cada prato com 1 tigela e espere 45 s.",
    HOLD],
   ["Lamb with Corn: 1 Carrot + 1 Corn + 1 Lamb Ham + 1 Butter + tigela",
    "Beef Patty with Vegetables: 1 Beef + 1 Carrot + 1 Butter + 1 Potato + 1 Beetroot + 1 Lettuce + tigela = 2",
    "Sausage with Oat Patty: 1 Oat + 1 Butter + 1 Potato + 1 Carrot + 2 Minced Beef + tigela = 2",
    "Barley Patty with Potatoes: 2 Barley + 1 Potato + 1 Butter + 1 ovo + 1 Lettuce + tigela = 2",
    "Chicken Wrapped in Bacon with Noodles: 1 Bacon + 1 Chicken Parts + 1 Raw Pasta + 1 Butter + tigela"],
   [("roaster_lamb_with_corn", "Lamb with Corn"), ("roaster_beef_patty_with_vegetables", "Beef Patty with Vegetables"),
    ("roaster_sausage_with_oat_patty", "Sausage with Oat Patty"), ("roaster_barley_patties_with_potatoes", "Barley Patty with Potatoes"),
    ("roaster_chicken_wrapped_in_bacon", "Chicken Wrapped in Bacon")]),
 [get(F("lamb_with_corn"), "1 Lamb with Corn"), get(F("beef_patty_with_vegetables"), "2 Beef Patty with Vegetables", 2),
  get(F("sausage_with_oat_patty"), "2 Sausage with Oat Patty", 2), get(F("barley_patties_with_potatoes"), "2 Barley Patty with Potatoes", 2),
  get(F("chicken_wrapped_in_bacon"), "1 Chicken Wrapped in Bacon")],
 [it(M("golden_carrot"), 16), xp(500)], after=["c5_breakfast", "c5_pasta"], order=7)

quest("pratos", "c5_roast_all", "Fúria da Assadeira", F("bacon_with_eggs"),
 D("A conquista Roasting Rampage pede todos os pratos do Roaster, feitos pelo menos uma vez. As missões anteriores já cobrem quase todos.",
   ["Faça cada prato abaixo no Roaster.",
    "A conquista conta o que você já fez. Se faltar algum, repita a receita.",
    "Os 9 pratos: Bacon with Eggs, Barley Patty with Potatoes, Beef Patty with Vegetables, Chicken Wrapped in Bacon, Roasted Cod, Roasted Salmon, Lamb with Corn, Oat Pancake e Sausage with Oat Patty."]),
 [adv("farm_and_charm:main/roast_everything", "Fazer todos os pratos do Roaster (Roasting Rampage)")],
 [it(M("diamond"), 3), xp(800)], after=["c5_fish", "c5_meats"], order=8)

quest("pratos", "c5_pasta", "Domingo de Macarrão", F("raw_pasta"),
 D("Massa fresca vira macarrão e frango assado no Stove. Cuidado que dá fome.",
   ["Raw Pasta na Cutting Board: com o Cleaver cravado nela, segure o botão direito com 1 Dough na mão para cortar. Saem 2 Raw Pasta.",
    "Raw Pasta no Mincer: clique com a Dough e segure o botão direito para girar a manivela. Também saem 2.",
    STOVE_REM,
    "Os pratos: ponha os ingredientes e o combustível no Stove e espere uns 12 s.",
    HOLD],
   ["Raw Pasta: 1 Dough = 2", "Pasta with Onion Sauce: 2 Onion + 1 Raw Pasta = 4",
    "Roasted Chicken: 1 Raw Pasta + 1 Chicken Parts + 1 Carrot = 3"],
   [("board_raw_pasta", "Raw Pasta (Cutting Board)"), ("mincer_raw_pasta", "Raw Pasta (Mincer)"),
    ("oven_pasta_with_onion_sauce", "Pasta with Onion Sauce"), ("oven_roasted_chicken", "Roasted Chicken")]),
 [get(F("raw_pasta"), "8 Raw Pasta", 8), get(F("pasta_with_onion_sauce"), "4 Pasta with Onion Sauce", 4),
  get(F("roasted_chicken"), "3 Roasted Chicken", 3)],
 [it(F("onion"), 16), xp(350)], after="c4_bread", order=9)

quest("pratos", "c5_oven2", "Forno de Festa", F("stuffed_rabbit"),
 D("Prato de festa no Stove. O mel vem da colmeia e o coelho, da natureza.",
   [STOVE_REM,
    "Honey Bottle: segure um Glass Bottle e clique numa colmeia cheia, com uma fogueira embaixo para as abelhas não se irritarem.",
    "Coelho: procure em desertos, taigas e planícies nevadas.",
    "Ponha os ingredientes e combustível no Stove e espere uns 12 s.",
    HOLD],
   ["Baked Lamb Ham: 1 Lettuce + 1 Lamb Ham", "Potato with Roast Meat: 1 Potato + 1 Beef cru + 1 Honey Bottle = 2",
    "Stuffed Rabbit: 1 Onion + 1 Rabbit cru + 1 Carrot"],
   [("oven_baked_lamb_ham", "Baked Lamb Ham"), ("oven_potato_with_roast_meat", "Potato with Roast Meat"),
    ("oven_stuffed_rabbit", "Stuffed Rabbit")]),
 [get(F("baked_lamb_ham"), "1 Baked Lamb Ham"), get(F("potato_with_roast_meat"), "2 Potato with Roast Meat", 2),
  get(F("stuffed_rabbit"), "1 Stuffed Rabbit")],
 [it(M("honey_bottle"), 4), xp(400)], after="c5_pasta", order=10)

quest("pratos", "c5_cake", "Bolo da Vovó", F("grandmothers_strawberry_cake"),
 D("O bolo da vovó é de morango, com o carinho de quem só deixa pegar depois que esfria.",
   [STOVE_REM,
    "Ponha os ingredientes e combustível no Stove e espere uns 12 s.",
    "Saem 2 bolos por fornada.",
    HOLD],
   ["Grandma's Strawberry Cake: 1 Dough + 1 Strawberry + 1 Sugar = 2"],
   [("oven_grandmothers_strawberry_cake", "Grandma's Strawberry Cake")]),
 [get(F("grandmothers_strawberry_cake"), "2 Grandma's Strawberry Cake", 2)],
 [it(M("cake")), xp(350)], after="c5_pasta", order=11)

quest("pratos", "c5_bake_all", "Padeiro Lendário", F("baked_lamb_ham"),
 D("A conquista Baking Bonanza pede todos os pratos do Stove, feitos pelo menos uma vez. A maioria já veio nas missões anteriores.",
   ["Faça cada prato abaixo no Stove.",
    "A conquista conta o que você já fez. Se faltar algum, repita a receita.",
    "Os 9 pratos: Baked Lamb Ham, Farmer's Bread, Grandma's Strawberry Cake, Pasta with Onion Sauce, Potato with Roast Meat, Roasted Chicken, Stuffed Rabbit, Stuffed Chicken e Roasted Corn."]),
 [adv("farm_and_charm:main/bake_everything", "Fazer todos os pratos do Stove (Baking Bonanza)")],
 [it(M("diamond"), 3), xp(800)], after=["c5_oven2", "c5_cake", "c4_oven1"], order=12)

# ===== 6. Fazenda Viva =====
quest("fazenda", "c6_silo", "Torre de Secagem", F("silo_wood"),
 D("O Silo seca coisas e rende Fertilizer, que deixa a plantação mais forte. Pense nele como uma secadora gigante.",
   ["Faça os Wooden Silo na bancada (9 tábuas rendem 2) e junte os blocos: a torre vai até 3x3x9.",
    "Com o item na mão (ex.: Bone Meal), clique com o botão direito no silo para encher. Olhe para ele para ver o quanto tem dentro.",
    "Espere secar e abra a escotilha do silo para os itens saírem. Fechada, ela guarda tudo lá dentro, e a secagem continua.",
    "Bone Meal ou carne podre (Rotten Flesh) viram Fertilizer. Rotten Flesh também pode ser moída no Mincer.",
    OPEN, HOLD],
   ["Fertilizer: 1 Bone Meal (no Silo) = 1 Fertilizer"],
   [("silo_wood", "Wooden Silo"), ("silo_fertilizer_from_bone_meal", "Fertilizer (Silo)")]),
 [place(F("silo_wood"), "Colocar 6 Wooden Silo", 6), get(F("fertilizer"), "16 Fertilizer", 16)],
 [it(M("bone_meal"), 32), xp(250)], after=["c3_wild", "c2_iron1"], order=0)

quest("fazenda", "c6_silo_copper", "Silo de Cobre", F("silo_copper"),
 D("O Silo de Cobre é a versão chique do Wooden Silo. Fica reluzente e o cobre agradece.",
   ["Faça na bancada com 1 Wooden Silo no centro e cobre em volta.",
    "Use como o silo de madeira: clique com o item para encher e abra a escotilha para soltar.",
    HOLD],
   ["Copper Silo: 8 lingotes de cobre + 1 Wooden Silo no centro"],
   [("silo_copper", "Copper Silo")]),
 [get(F("silo_copper"), "4 Copper Silo", 4)],
 [it(M("bone_block"), 8), xp(300)], after=["c6_silo", "c2_copper"], order=1)

quest("fazenda", "c6_soil", "Terra Turbinada", F("fertilized_soil"),
 D("A Fertilized Soil acelera as plantas em volta. O Pitchfork (forcado) espalha o adubo.",
   ["Fertilized Soil: 9 Fertilizer na bancada, ou podzol seco no Silo.",
    "Coloque a Fertilized Soil no chão (conquista Groundwork Laid).",
    "Pitchfork: 1 pepita de ferro e 2 gravetos. Clique com ele na Fertilized Soil: o adubo é gasto e as plantas num raio de 5 blocos podem crescer um estágio. Cada bloco tem 4 usos.",
    "A conquista Pitchfork Perfection conta ao usar o forcado na Fertilized Soil."],
   ["Fertilized Soil: 9 Fertilizer (3x3) ou 1 Podzol seco no Silo", "Pitchfork: 1 pepita de ferro + 2 gravetos"],
   [("fertilized_soil", "Fertilized Soil"), ("silo_fertilized_soil_from_podzol", "Fertilized Soil (Silo)"), ("pitchfork", "Pitchfork")]),
 [adv("farm_and_charm:main/place_fertilized_soil", "Colocar Fertilized Soil (Groundwork Laid)"), get(F("pitchfork"), "Pitchfork"),
  adv("farm_and_charm:main/use_pitchfork_on_fertilized_soil", "Usar o Pitchfork na Fertilized Soil")],
 [it(F("fertilizer"), 16), xp(300)], after="c6_silo", order=2)

quest("fazenda", "c6_farmland", "Canteiro Premium", M("iron_hoe"),
 D("Com a enxada, a Fertilized Soil vira Fertilized Farmland: a terra que não é pisoteada.",
   ["Coloque uma Fertilized Soil nova no chão, em que você ainda não usou o Pitchfork: ela precisa estar cheia.",
    "Clique com qualquer enxada na Fertilized Soil. A conquista To Hoe or Not to Hoe conta ao usar a enxada nela.",
    "Pronto: Fertilized Farmland não é pisoteada e deixa o plantio tranquilo."],
   ["Se faltar Fertilized Soil, faça outra: 9 Fertilizer."]),
 [adv("farm_and_charm:main/use_hoe_on_fertilized_soil", "Usar uma enxada na Fertilized Soil (To Hoe or Not to Hoe)")],
 [it(F("fertilized_soil"), 8), xp(300)], after="c6_soil", order=3)

quest("fazenda", "c6_water", "Água na Roça", F("timber_well"),
 D("O Timber Well bombeia água e o Water Sprinkler rega sozinho em um raio de 8 blocos, sem precisar de fonte.",
   ["Faça o Timber Well (3 troncos, 4 tábuas e 1 balde) e coloque com uma fonte de água até 6 blocos abaixo.",
    "Clique com a mão vazia para bombear; ele guarda 3 baldes e enche devagar na chuva.",
    "Faça o Water Sprinkler (veja a receita) e coloque no campo.",
    "A conquista Splash and Sprinkle conta ao colocar o sprinkler.",
    OPEN],
   ["Timber Well: 3 troncos + 4 tábuas + 1 balde", "Water Sprinkler: 2 lingotes de ferro + 6 tábuas + 1 balde de água"],
   [("timber_well", "Timber Well"), ("water_sprinkler", "Water Sprinkler")]),
 [place(F("timber_well"), "Colocar o Timber Well"), adv("farm_and_charm:main/place_water_sprinkler", "Colocar o Water Sprinkler (Splash and Sprinkle)")],
 [it(F("water_sprinkler")), xp(300)], after=["c3_wild", "c2_iron1"], order=4)

quest("fazenda", "c6_giant", "Legumes Gigantes", F("onion"),
 D("Cebola e alface plantadas perto do Water Sprinkler podem virar gigantes. Só essas duas.",
   ["Plante cebola e alface coladas no Water Sprinkler. Usar Compost (botão direito) nas que já estão grandes dá chance de ficarem gigantes.",
    "Compost: junte 4 Fertilizer na bancada (2x2) ou na Cutting Board (coloque os 4 e clique de mão vazia). Cada Compost tem 10 usos.",
    "Colha 64 de cada. As gigantes rendem mais, mas as normais também contam.",
    HOLD],
   ["Compost: 4 Fertilizer"],
   [("compost", "Compost")]),
 [get(F("compost"), "4 Compost", 4), get(F("onion"), "64 Onion", 64), get(F("lettuce"), "64 Lettuce", 64)],
 [choice(it(F("compost"), 8), it(M("golden_apple"), 2), it(M("diamond"), 2)), xp(450)], after=["c6_water", "c6_soil"], order=5)

quest("fazenda", "c6_rope", "Tomateiro na Corda", F("rope"),
 D("A Rope, presa em cercas, sustenta o tomateiro.",
   ["Rope na bancada: barbante, cevada, barbante em linha. Saem 6.",
    "Na Cutting Board: coloque barbante, Barley, barbante nessa ordem e clique de mão vazia.",
    "Plante o tomate e ponha a Rope acima dele, presa em uma cerca ou bloco sólido (sem apoio ela cai). O tomateiro sobe por ela.",
    HOLD],
   ["Rope: 1 String + 1 Barley + 1 String = 6"],
   [("rope", "Rope"), ("board_rope", "Rope (Cutting Board)")]),
 [get(F("rope"), "12 Rope", 12), get(F("tomato"), "64 Tomato", 64)],
 [it(M("lantern"), 4), xp(250)], after="c6_water", order=6)

quest("fazenda", "c6_carts", "Frota da Fazenda", F("plow"),
 D("Plow, Seeder e Supply Cart: você ou um cavalo domado puxa. Dá para arar, semear e carregar a colheita em uma volta só.",
   ["Faça os três na bancada (veja as receitas).",
    "Para usar, coloque no chão e clique com o botão direito: você passa a puxar. Para engatar num cavalo ou burro domado, clique no animal.", "Plow: agache + botão direito abaixa o arado. Ande e ele ara a terra.",
    "Seeder: leva sementes dentro e planta na terra arada enquanto anda. Supply Cart: agache + botão direito abre o baú.",
    "Para um cavalo puxar, ele precisa ser domado (veja o capítulo 7).",
    HOLD],
   ["Plow: 3 pepitas de ferro + 2 tábuas", "Seeder: 3 Wheat Seeds + 3 pepitas de ferro + 2 tábuas",
    "Supply Cart: 2 lingotes de ferro + 1 baú + 3 lajes + 2 tábuas"],
   [("plow", "Plow"), ("seeder", "Seeder"), ("supply_cart", "Supply Cart")]),
 [get(F("plow"), "Plow"), get(F("seeder"), "Seeder"), get(F("supply_cart"), "Supply Cart")],
 [it(M("saddle")), xp(400)], after="c6_farmland", order=7)

quest("fazenda", "c6_bags", "Colheita Ensacada", F("corn_bag"),
 D("Sacos e fardos compactam a colheita: 9 itens iguais viram 1 bloco. Aqui é arrumação com muito xp.",
   ["Junte 9 do item em uma grade 3x3 na bancada.",
    "Cada receita se desfaz depois no mesmo formato (1 bloco vira 9 itens).",
    HOLD],
   ["9 Corn = 1 Bag of Corn", "9 Tomato = 1 Bag of Tomatoes", "9 Onion = 1 Bag of Onions",
    "9 Lettuce = 1 Bag of Lettuce", "9 Strawberry = 1 Bag of Strawberries", "9 Barley = 1 Barley Bale", "9 Oat = 1 Oat Bale"],
   [("corn_bag", "Bag of Corn"), ("tomato_bag", "Bag of Tomatoes"), ("onion_bag", "Bag of Onions"), ("lettuce_bag", "Bag of Lettuce"),
    ("strawberry_bag", "Bag of Strawberries"), ("barley_ball", "Barley Bale"), ("oat_ball", "Oat Bale")]),
 [get(F("corn_bag"), "2 Bag of Corn", 2), get(F("tomato_bag"), "2 Bag of Tomatoes", 2), get(F("onion_bag"), "2 Bag of Onions", 2),
  get(F("lettuce_bag"), "2 Bag of Lettuce", 2), get(F("strawberry_bag"), "2 Bag of Strawberries", 2),
  get(F("barley_ball"), "2 Barley Bale", 2), get(F("oat_ball"), "2 Oat Bale", 2)],
 [choice(it(M("diamond"), 5), it(M("emerald"), 32), it(M("iron_block"), 8)), xp(700)], after=["c6_giant", "c6_rope"], order=8)

# ===== 7. Animais Felizes =====
quest("animais", "c7_troughs", "Cocho e Bebedouro", F("feeding_trough"),
 D("Animais bem alimentados ficam prontos para reproduzir. Feeding Trough para comida, Water Trough para água.",
   ["Feeding Trough: faça na bancada (veja a receita) e coloque no chão.",
    "Clique nele com sementes na mão. Cabem 4, de um tipo só (qualquer semente serve para qualquer animal).",
    "Water Trough: faça, coloque e clique com um balde de água. Ele reduz a espera para reproduzir.",
    "A conquista Dinner Bell Rings conta ao colocar o Feeding Trough.",
    OPEN],
   ["Feeding Trough: 4 lingotes de ferro + 3 tábuas + 2 lajes = 2", "Water Trough: 2 tábuas + 3 lajes = 2"],
   [("feeding_trough", "Feeding Trough"), ("water_trough", "Water Trough")]),
 [adv("farm_and_charm:main/place_feeding_trough", "Colocar o Feeding Trough (Dinner Bell Rings)"), place(F("water_trough"), "Colocar 2 Water Trough", 2)],
 [it(M("wheat_seeds"), 64), xp(250)], after=["c3_ranch", "c4_board"], order=0)

quest("animais", "c7_nest", "Quem Veio Primeiro?", F("chicken_nest"),
 D("O Chicken Nest guarda 2 ovos. Com Chicken Feed, as galinhas botam mais. Pronto, resolvemos o dilema.",
   ["Faça o Chicken Nest (3 trigos formam 2) e coloque no chão.",
    "A conquista What Came First...? conta ao colocar o Nest.",
    "Chicken Feed na Cutting Board: coloque Wheat, Carrot e Wheat Seeds e clique de mão vazia. Saem 3.",
    HOLD],
   ["Chicken Nest: 3 Wheat = 2", "Chicken Feed: 1 Wheat + 1 Carrot + 1 Wheat Seeds = 3"],
   [("chicken_nest", "Chicken Nest"), ("board_chicken_feed", "Chicken Feed")]),
 [adv("farm_and_charm:main/place_chicken_nest", "Colocar o Chicken Nest (What Came First...?)"), get(F("chicken_feed"), "6 Chicken Feed", 6)],
 [it(M("egg"), 16), xp(250)], after=["c3_ranch", "c4_board"], order=1)

quest("animais", "c7_coop", "Palácio das Galinhas", F("chicken_coop"),
 D("O Chicken Coop abriga 3 galinhas e até 9 ovos. Clique nele para recolher tudo de uma vez.",
   ["Faça o Chicken Coop (3 lingotes de ferro, 2 lajes de madeira e 1 Chicken Nest) e coloque no chão.",
    "As galinhas próximas entram sozinhas, ou você leva uma até lá na corda (Lead).",
    "Clique no coop para pegar todos os ovos.",
    "A conquista Cluckingham Palace conta ao colocar o Coop. Para soltar as galinhas, use o Pitchfork.",
    HOLD],
   ["Chicken Coop: 3 lingotes de ferro + 2 lajes de madeira + 1 Chicken Nest"],
   [("chicken_coop", "Chicken Coop")]),
 [adv("farm_and_charm:main/place_chicken_coop", "Colocar o Chicken Coop (Cluckingham Palace)"), get(M("egg"), "48 ovos", 48)],
 [it(M("feather"), 32), xp(350)], after="c7_nest", order=2)

quest("animais", "c7_fence", "Porteira Aberta", F("cattlegrid"),
 D("A Cattle Grid deixa você passar mas segura o gado. Com a Chicken Fence, nada de fuga.",
   ["Faça os dois na bancada (veja as receitas) e coloque.",
    "Cattle Grid: coloque no chão na entrada do cercado: você passa, o gado não.",
    "Chicken Fence: alinhe em volta do galinheiro.",
    "Stable Floor: 4 Packed Dirt na bancada (2x2). Packed Dirt: 4 terras (2x2).",
    OPEN],
   ["Cattle Grid: 5 pepitas de ferro + 2 gravetos + 1 cobblestone = 2", "Chicken Fence: 2 pepitas de ferro + 4 gravetos = 16"],
   [("cattlegrid", "Cattle Grid"), ("chicken_fence", "Chicken Fence")]),
 [place(F("cattlegrid"), "Colocar 2 Cattle Grid", 2), place(F("chicken_fence"), "Colocar 16 Chicken Fence", 16)],
 [it(F("stable_floor"), 32), xp(250)], after="c7_troughs", order=3)

quest("animais", "c7_dog", "Melhor Amigo", F("dog_food"),
 D("Dog Food dá ataque e resistência a empurrão por 3 minutos, e doma o lobo de primeira.",
   ["Dog Food na Cutting Board: coloque Cooked Beef, Beef cru e um Bone, e por último o Paper (finalizador). Clique de mão vazia. Saem 4.",
    "Procure um lobo (taigas). Com a Dog Food na mão, clique nele: ele doma na primeira.",
    "Domar só conta depois que esta missão é desbloqueada.",
    HOLD],
   ["Dog Food: 1 Cooked Beef + 1 Beef cru + 1 Bone + 1 Paper = 4"],
   [("board_dog_food", "Dog Food")]),
 [get(F("dog_food"), "4 Dog Food", 4), tame(M("wolf"), "Domar 1 lobo")],
 [it(M("name_tag")), xp(300)], after="c7_troughs", order=4)

quest("animais", "c7_cat", "Dono da Casa", F("cat_food"),
 D("Cat Food aumenta a chance de domar. Gatos desconfiados deixam de fugir com a ração na sua mão.",
   ["Cat Food na Cutting Board: coloque Raw Fish, Raw Chicken e Cooked Beef, e por último o Paper. Clique de mão vazia. Saem 6.",
    "Procure um gato (vilas). Com a Cat Food na mão, ele para de fugir. Clique nele: cada vez tem 1 chance em 3 de domar.",
    "Domar só conta depois que esta missão é desbloqueada.",
    HOLD],
   ["Cat Food: 1 peixe cru + 1 frango cru + 1 Cooked Beef + 1 Paper = 6"],
   [("board_cat_food", "Cat Food")]),
 [get(F("cat_food"), "6 Cat Food", 6), tame(M("cat"), "Domar 1 gato")],
 [it(M("name_tag")), xp(300)], after="c7_troughs", order=5)

quest("animais", "c7_bowl", "Pote com Nome", F("pet_bowl"),
 D("O Pet Bowl guarda ração e um Name Tag dá nome ao pote. Pets comem por volta do meio-dia e do fim da tarde.",
   ["Faça o Pet Bowl (2 gravetos e 1 laje) e coloque no chão.",
    "Clique com a Dog Food ou Cat Food para colocar a ração.",
    "Clique com um Name Tag para dar nome ao pote. Depois, agache + botão direito no pote abre a tela dele.",
    OPEN],
   ["Pet Bowl: 2 gravetos + 1 laje de madeira"],
   [("pet_bowl", "Pet Bowl")]),
 [place(F("pet_bowl"), "Colocar 2 Pet Bowl", 2)],
 [it(F("dog_food_bag")), it(F("cat_food_bag")), xp(250)], after=["c7_dog", "c7_cat"], order=6)

quest("animais", "c7_horse", "Puro-Sangue", F("horse_fodder"),
 D("Horse Fodder dá velocidade e pulo por 5 minutos e doma o cavalo de primeira. Um cavalo domado também puxa o Plow, o Seeder e o Supply Cart.",
   ["Horse Fodder na Cutting Board: coloque Wheat, Apple e Carrot e clique de mão vazia. Sai 1 por vez.",
    "Procure um cavalo (planícies). Com a Horse Fodder na mão, clique nele.",
    "Domar só conta depois que esta missão é desbloqueada.",
    HOLD],
   ["Horse Fodder: 1 Wheat + 1 Apple + 1 Carrot = 1"],
   [("board_horse_fodder", "Horse Fodder")]),
 [get(F("horse_fodder"), "4 Horse Fodder", 4), tame(M("horse"), "Domar 1 cavalo")],
 [it(M("saddle")), xp(350)], after="c7_troughs", order=7)

# ===== 8. Banquete =====
quest("banquete", "c8_salad", "Salada do Fazendeiro", F("farmer_salad"),
 D("Uma salada fresca, direto da horta. Leve e verde, para compensar o Goulash.",
   [BOWL_REM,
    "Ponha Tomato, Onion, Lettuce e Strawberry no bowl e mexa de mão vazia.",
    "Saem 2 Farmer Salad.",
    HOLD],
   ["Farmer Salad: 1 Tomato + 1 Onion + 1 Lettuce + 1 Strawberry = 2"],
   [("bowl_farmer_salad", "Farmer Salad")]),
 [get(F("farmer_salad"), "2 Farmer Salad", 2)],
 [xp(250)], after="c4_bread", order=0)

quest("banquete", "c8_breakfast", "Café do Campeão", F("farmers_breakfast"),
 D("O Farmer's Breakfast junta pão, bacon com ovos e milho assado: o café mais completo do mod.",
   ["Faça na bancada de crafting, sem fogo.",
    "Receita sem forma: Farmer's Bread + Bacon with Eggs + Roasted Corn.",
    HOLD],
   ["Farmer's Breakfast: 1 Farmer's Bread + 1 Bacon with Eggs + 1 Roasted Corn"],
   [("farmers_breakfast", "Farmer's Breakfast")]),
 [get(F("farmers_breakfast"), "1 Farmer's Breakfast")],
 [it(M("golden_apple"), 4), xp(400)], after=["c5_breakfast", "c4_oven1"], order=1)

quest("banquete", "c8_cleaver", "Açougueiro Lendário", F("diamond_cleaver"),
 D("O Diamond Cleaver corta mais rápido (3 cortes) e pode derrubar a cabeça de mobs. Sem exageros.",
   ["Faça o Diamond Cleaver na bancada.",
    "A conquista Heads Will Roll conta ao derrotar um mob com um Cleaver na mão.",
    "O Cleaver também funciona na Cutting Board."],
   ["Diamond Cleaver: 3 diamantes + 1 graveto"],
   [("diamond_cleaver", "Diamond Cleaver")]),
 [get(F("diamond_cleaver"), "Diamond Cleaver"), adv("farm_and_charm:main/cleaver_kill", "Derrotar um mob com um Cleaver (Heads Will Roll)")],
 [it(M("diamond"), 2), xp(500)], after=["c4_board", "c2_diamonds"], order=2)

quest("banquete", "c8_all", "Da Fazenda à Mesa", F("farmers_breakfast"),
 D("A conquista Farm to Table pede os 30 pratos e chás do Farm & Charm, feitos pelo menos uma vez, e dá 2 Scarecrows com Dungarees.",
   ["Faça cada prato uma vez, no lugar certo.",
    "A conquista conta o que você já fez.",
    "Os 30: Farmer Salad, Goulash, Simple Tomato Soup, Barley Soup, Onion Soup, Potato Soup, Pasta with Onion Sauce, Corn Grits, Oatmeal with Strawberries, Sausage with Oat Patty, Lamb with Corn, Beef Patty with Vegetables, Barley Patty with Potatoes, Bacon with Eggs, Chicken Wrapped in Bacon, Roasted Salmon, Roasted Cod, Roasted Chicken, Oat Pancake, Roasted Corn, Potato with Roast Meat, Baked Lamb Ham, Farmer's Breakfast, Stuffed Chicken, Stuffed Rabbit, Grandma's Strawberry Cake, Farmer's Bread, Strawberry Tea, Nettle Tea e Ribwort Tea."]),
 [adv("farm_and_charm:main/make_everything", "Fazer todos os pratos do mod (Farm to Table)")],
 [it(M("netherite_ingot")), xp(1500)], after=["c8_salad", "c8_breakfast", "c5_cook_all", "c5_roast_all", "c5_bake_all"], order=3)

quest("banquete", "c8_scarecrow", "Guardião da Plantação", F("scarecrow"),
 D("O Scarecrow acelera as plantas a cada 25 s num raio de 8 blocos. O Dungarees evita pisoteio e mostra a alimentação dos animais.",
   ["Coloque um Scarecrow no chão.",
    "Os Scarecrows da conquista Farm to Table já vêm com Dungarees. Clique nele com o botão direito, de mão vazia, para tirar o macacão e ficar com ele.",
    "O Dungarees também pode ser vestido no slot de pernas.",
    OPEN, HOLD],
   ["Os 2 Scarecrows da conquista Farm to Table já vêm com Dungarees."],
   []),
 [place(F("scarecrow"), "Colocar o Scarecrow"), get(F("dungarees"), "Dungarees")],
 [it(M("hay_block"), 32), xp(500)], after="c8_all", order=4)

quest("banquete", "c8_end", "Lenda da Fazenda", F("farmers_breakfast"),
 D("Último desafio: copie o Scarecrow e monte a mesa do banquete com pães, bolos e goulash. Dá fome só de ler.",
   ["Scarecrow: na bancada, 1 Scarecrow + 1 Barley Bale + 3 gravetos formam 2.",
    "Farmer's Bread (Stove): 1 Dough + 1 balde de água = 3. Grandma's Strawberry Cake: 1 Dough + 1 Strawberry + 1 Sugar = 2.",
    "Goulash (Cooking Pot): veja a missão Goulash de Respeito.",
    HOLD],
   ["Scarecrow: 1 Scarecrow + 1 Barley Bale + 3 gravetos = 2"],
   [("scarecrow", "Scarecrow"), ("oven_farmers_bread", "Farmer's Bread"), ("oven_grandmothers_strawberry_cake", "Grandma's Strawberry Cake"),
    ("pot_goulash", "Goulash")]),
 [get(F("scarecrow"), "2 Scarecrow", 2), get(F("farmers_bread"), "8 Farmer's Bread", 8),
  get(F("grandmothers_strawberry_cake"), "2 Grandma's Strawberry Cake", 2), get(F("goulash"), "2 Goulash", 2)],
 [choice(it(M("totem_of_undying")), it(M("beacon")), it(M("enchanted_golden_apple"), 2)), xp(2000)], after="c8_scarecrow", order=5)


print(len(os.listdir(Q)), "quests", len(os.listdir(C)), "capítulos")
