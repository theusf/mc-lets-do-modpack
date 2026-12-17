# Plano das missoes: capitulos 4 a 8

Base: receitas, conquistas e config do jar (Farm & Charm 1.1.31) e wiki oficial. Em caso de conflito, vale o jar.

## Ideia do road map

    1 Estabelecendo -> 2 Mineracao
                    -> 3 Terra e Criacao
    (c3_wild + c3_pantry + c2_mincer) -> 4 Primeira Cozinha -> 5 Panela, Assadeira e Forno -> 8 Banquete
    (c3_wild + c2_iron1)              -> 6 Fazenda Viva      (paralelo, ajuda a produzir)
    (c3_ranch + c4_board)             -> 7 Animais Felizes   (paralelo, ajuda a produzir)

- Cada receita so e pedida depois das estacoes e ingredientes dela. Exemplo: Yeast precisa do Cooking Pot, entao a massa vem depois dele.
- O capitulo 5 tem tres trilhas independentes (panela, assadeira, forno). Cada uma termina na conquista de desafio do mod.
- 6 e 7 sao opcionais: nunca bloqueiam o capitulo 8.

## Regras de objetivo

- `item_obtain` e `advancement` sao checados o tempo todo e contam o que ja foi feito. Use esses por padrao.
- `item_craft`, `block_place`, `block_interact`, `entity_tame`, `item_use` so contam com a missao aberta. Use apenas onde a tabela pede.
- Prato de estacao do mod: sempre `get` (nao dispara `item_craft`).
- Conquistas: `farm_and_charm:main/<nome>`.

## Missoes

Formato: id | titulo | depende de | objetivos | recompensa. Sem namespace = farm_and_charm; `mc:` = minecraft.

### 4. Primeira Cozinha (`cozinha`, icone stove)
- c4_board | Tabua e Cutelo | c3_wild, c3_pantry, c2_mincer | get cutting_board 1; get iron_cleaver 1; adv use_cutting_board | mc:beef 16, xp 200
- c4_cuts | Acougue da Fazenda | c4_board | get bacon 8; minced_beef 8; chicken_parts 9; lamb_ham 4 | mc:campfire 2, xp 250
- c4_campfire | Churrasco | c4_cuts | adv campfire_meats | mc:coal 32, xp 150
- c4_stove | O Coracao da Cozinha | c4_cuts | adv place_stove | mc:coal_block 4, xp 300
- c4_bowl | Braco Forte | c4_board | get crafting_bowl 1; get butter 8 | mc:bucket 2, xp 250
- c4_oven1 | Primeiros Assados | c4_stove, c4_bowl | get roasted_corn 2; stuffed_chicken 2 | corn 16, xp 300
- c4_pot | Panela no Fogo | c4_stove | adv place_cooking_pot | mc:bowl 16, xp 250
- c4_soup1 | Sopa do Dia | c4_pot | get simple_tomato_soup 2; potato_soup 2 | tomato 16, xp 300
- c4_yeast | Fermento e Farinha | c4_pot | get flour 32; yeast 12 | mc:sugar 16, xp 250
- c4_bread | Pao da Fazenda | c4_yeast, c4_bowl | get dough 10; farmers_bread 6 | choice(mc:golden_carrot 16 / mc:diamond 2 / mc:honey_bottle 4), xp 500

### 5. Panela, Assadeira e Forno (`pratos`, icone roaster)
Trilha panela:
- c5_tea | Hora do Cha | c4_bread, c3_herbs | get nettle_tea 1; ribwort_tea 1; strawberry_tea 1 | mc:glass_bottle 16, xp 300
- c5_soups | Caldeirao Cheio | c4_bread | get barley_soup 2; onion_soup 2; corn_grits 2 | mc:bowl 16, xp 350
- c5_goulash | Goulash de Respeito | c5_soups | get goulash 2 | mc:cooked_beef 32, xp 400
- c5_cook_all | Mestre da Panela | c5_tea, c5_goulash | adv cook_everything | mc:diamond 3, xp 800
Trilha assadeira:
- c5_roaster | Assadeira Nova | c4_bread | adv place_roaster | butter 8, xp 250
- c5_breakfast | Cafe Reforcado | c5_roaster | get bacon_with_eggs 3; oat_pancake 3; oatmeal_with_strawberries 2 | strawberry 16, xp 350
- c5_fish | Peixe na Brasa | c5_roaster | get cooked_cod 1; cooked_salmon 1 (os do farm_and_charm, nao os vanilla) | mc:fishing_rod 1, xp 300
- c5_meats | Prato Feito | c5_breakfast, c5_pasta | get lamb_with_corn 1; beef_patty_with_vegetables 2; sausage_with_oat_patty 2; barley_patties_with_potatoes 2; chicken_wrapped_in_bacon 1 | mc:golden_carrot 16, xp 500
- c5_roast_all | Furia da Assadeira | c5_fish, c5_meats | adv roast_everything | mc:diamond 3, xp 800
Trilha forno:
- c5_pasta | Domingo de Macarrao | c4_bread | get raw_pasta 8; pasta_with_onion_sauce 4; roasted_chicken 3 | onion 16, xp 350
- c5_oven2 | Forno de Festa | c5_pasta | get baked_lamb_ham 1; potato_with_roast_meat 2; stuffed_rabbit 1 | mc:honey_bottle 4, xp 400
- c5_cake | Bolo da Vovo | c5_pasta | get grandmothers_strawberry_cake 2 | mc:cake 1, xp 350
- c5_bake_all | Padeiro Lendario | c5_oven2, c5_cake, c4_oven1 | adv bake_everything | mc:diamond 3, xp 800

### 6. Fazenda Viva (`fazenda`, icone water_sprinkler)
- c6_silo | Torre de Secagem | c3_wild, c2_iron1 | block_place silo_wood 6; get fertilizer 16 | mc:bone_meal 32, xp 250
- c6_silo_copper | Silo de Cobre | c6_silo, c2_copper | get silo_copper 4 | mc:bone_block 8, xp 300
- c6_soil | Terra Turbinada | c6_silo | adv place_fertilized_soil; get pitchfork 1; adv use_pitchfork_on_fertilized_soil | fertilizer 16, xp 300
- c6_farmland | Canteiro Premium | c6_soil | adv use_hoe_on_fertilized_soil | fertilized_soil 8, xp 300
- c6_water | Agua na Roca | c3_wild, c2_iron1 | block_place timber_well 1; adv place_water_sprinkler | water_sprinkler 1, xp 300
- c6_giant | Legumes Gigantes | c6_water, c6_soil | get compost 4; get onion 64; lettuce 64 | choice(compost 8 / mc:golden_apple 2 / mc:diamond 2), xp 450
- c6_rope | Tomateiro na Corda | c6_water | get rope 12; tomato 64 | mc:lantern 4, xp 250
- c6_carts | Frota da Fazenda | c6_farmland | get plow 1; seeder 1; supply_cart 1 | mc:saddle 1, xp 400
- c6_bags | Colheita Ensacada | c6_giant, c6_rope | get corn_bag 2; tomato_bag 2; onion_bag 2; lettuce_bag 2; strawberry_bag 2; barley_ball 2; oat_ball 2 | choice(mc:diamond 5 / mc:emerald 32 / mc:iron_block 8), xp 700

### 7. Animais Felizes (`animais`, icone chicken_coop)
- c7_troughs | Cocho e Bebedouro | c3_ranch, c4_board | adv place_feeding_trough; block_place water_trough 2 | mc:wheat_seeds 64, xp 250
- c7_nest | Quem Veio Primeiro? | c3_ranch, c4_board | adv place_chicken_nest; get chicken_feed 6 | mc:egg 16, xp 250
- c7_coop | Palacio das Galinhas | c7_nest | adv place_chicken_coop; get mc:egg 48 | mc:feather 32, xp 350
- c7_fence | Porteira Aberta | c7_troughs | block_place cattlegrid 2; block_place chicken_fence 16 | stable_floor 32, xp 250
- c7_dog | Melhor Amigo | c7_troughs | get dog_food 4; entity_tame mc:wolf 1 | mc:name_tag 1, xp 300
- c7_cat | Dono da Casa | c7_troughs | get cat_food 6; entity_tame mc:cat 1 | mc:name_tag 1, xp 300
- c7_bowl | Pote com Nome | or(c7_dog, c7_cat): usar c7_dog, c7_cat os dois | block_place pet_bowl 2 | dog_food_bag 1, cat_food_bag 1, xp 250
- c7_horse | Puro-Sangue | c7_troughs | get horse_fodder 4; entity_tame mc:horse 1 | mc:saddle 1, xp 350

### 8. Banquete (`banquete`, icone farmers_breakfast)
- c8_salad | Salada do Fazendeiro | c4_bread | get farmer_salad 2 | xp 250
- c8_breakfast | Cafe do Campeao | c5_breakfast, c4_oven1 | get farmers_breakfast 1 | mc:golden_apple 4, xp 400
- c8_cleaver | Acougueiro Lendario | c4_board, c2_diamonds | get diamond_cleaver 1; adv cleaver_kill | mc:diamond 2, xp 500
- c8_all | Da Fazenda a Mesa | c8_salad, c8_breakfast, c5_cook_all, c5_roast_all, c5_bake_all | adv make_everything | mc:netherite_ingot 1, xp 1500
- c8_scarecrow | Guardiao da Plantacao | c8_all | block_place scarecrow 1; get dungarees 1 | mc:hay_block 32, xp 500
- c8_end | Lenda da Fazenda | c8_scarecrow | get scarecrow 2 (copiar); get farmers_bread 8; grandmothers_strawberry_cake 2; goulash 2 (a mesa do banquete) | choice(mc:totem_of_undying 1 / mc:beacon 1 / mc:enchanted_golden_apple 2), xp 2000

## Fatos para as descricoes (nao inventar outros)

- Cutting Board: clique com o item e corte com o Cleaver. Cleaver de ferro 5 cortes, diamante 3, netherite 1. Cleaver pode derrubar cabeca de mob. 1 la = 4 barbantes; 1 cana = 2 acucares; machado na tabua descasca tronco. Montagem: coloque os ingredientes e clique com a mao vazia.
- Carnes preparadas (bacon, minced beef, chicken parts, lamb ham) assam na fogueira. Conquista: cozinhar uma delas na fogueira.
- Stove: 3 ingredientes + combustivel, uns 12 s por prato. Aceso, esquenta Cooking Pot e Roaster em cima. A grelha no topo tem 4 espacos: clique para por a carne, clique para virar, agachado + clique para tirar. Garrafa de agua apaga.
- Cooking Pot e Roaster: 6 ingredientes + recipiente (tigela; frasco de vidro para cha), 45 s, precisam de calor embaixo (Stove aceso; magma ou caldeirao de lava tambem).
- Crafting Bowl: ate 4 ingredientes, segure o botao direito com a mao vazia para mexer (uns 8 s). Leite = 4 Butter. Dough x5 = Flour + Yeast + agua.
- Mincer: trigo = 4 Flour; massa = 2 Raw Pasta; carne podre = Fertilizer.
- Agua nas receitas: a tag aceita balde de agua (nao dizer que frasco serve).
- Silo: junte blocos ate 3x3x9; clique com o item para encher; a escotilha aberta solta os itens secos. Bone meal ou carne podre = Fertilizer; podzol = Fertilized Soil.
- Fertilizer fertiliza varias plantas proximas. Compost (4 Fertilizer): 10 usos. Fertilized Soil: forcado gasta o adubo e acelera plantas em 5 blocos, 4 usos; enxada com o bloco cheio vira Fertilized Farmland, que nao e pisoteada.
- Sprinkler: alcance 8 blocos, nao precisa de fonte. Cebola e alface ao lado dele podem virar gigantes (so essas duas).
- Timber Well: mao vazia bombeia agua de fonte ate 6 blocos abaixo; enche devagar na chuva; guarda 3 baldes.
- Rope: barbante, cevada, barbante. Presa em cercas, sustenta o tomateiro.
- Plow/Seeder/Supply Cart: voce ou um cavalo domado puxa. Agachado + clique abaixa/levanta o arado. O Seeder semeia enquanto anda.
- Feeding Trough: 4 sementes de um tipo; qualquer semente serve para qualquer animal. Water Trough: balde de agua; reduz a espera para reproduzir.
- Chicken Nest guarda 2 ovos; Coop: 3 galinhas e 9 ovos, clique recolhe. Chicken Feed faz botar mais.
- Cattle Grid: jogador passa, gado nao. Pet Bowl: ponha racao; name tag da nome ao pote. Comem por volta do meio-dia e do fim da tarde.
- Dog Food: ataque e resistencia a empurrao por 3 min. Cat Food: mais chance de domar. Horse Fodder: velocidade e pulo por 5 min.
- Chas: morango = Haste, urtiga = cura instantanea, ribwort = regeneracao. Goulash leva uma Simple Tomato Soup pronta. Feast = Sustenance + Satiation.
- Potato with Roast Meat: batata, carne crua e frasco de mel. Farmer's Breakfast (bancada): pao, Bacon with Eggs, Roasted Corn.
- make_everything: 30 pratos e chas, da 800 xp e 2 Scarecrows com Dungarees. Scarecrow: alcance 8, acelera a cada 25 s. Mao vazia tira o Dungarees. Copia: Scarecrow + Barley Bale + gravetos = 2.
- Dungarees: evita pisotear a plantacao e mostra a alimentacao dos animais.
