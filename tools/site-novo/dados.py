# Dados do site novo (27/11/2026). Tudo lido da base (Supabase) nesse dia:
# lojas visíveis na app (aprovadas, não "em breve", não escondidas), preços da app
# e definições da plataforma. Quando mudar a app, muda-se aqui e corre-se gerar.py.

APP = "https://app.boraguarda.com"
BAIXAR = "https://boraguarda.com/baixar"
WHATS = "https://wa.me/351937501673"
EMAIL = "suporte@boraguarda.com"
APPSTORE = "https://apps.apple.com/pt/app/bora-entregas-e-servicos/id6809954739"
PLAY = "https://play.google.com/store/apps/details?id=pt.boraapp.bora"
LIVRO = "https://www.livroreclamacoes.pt/Inicio/"

def loja_url(i):
    return f"{APP}/#/loja/{i}"

# (id, nome, linha curta, imagem ou None, parceiro)
PARCEIROS = [
    ("boom-burger-guarda", "Boom! Burger", "Hambúrgueres artesanais, entradas e sobremesas", "logo-boom.webp"),
    ("goola-acai-guarda", "Goola Açaí", "Bowls de açaí, do quiosque do La Vie", "logo-goola.webp"),
    ("12aa2cbb-01bd-443b-a17e-633c169d4864", "Sabores de Casa Açaí", "Mercado brasileiro e açaí, mais de 100 produtos", "logo-sabores-de-casa.webp"),
    ("farmacia-se-guarda", "Farmácia da Sé", "Mais de 900 produtos de farmácia e bem-estar", "logo-farmacia-se.webp"),
    ("farmacia-teixeira-guarda", "Farmácia Teixeira", "Mais de 500 produtos de farmácia e bem-estar", "logo-farmacia-teixeira.webp"),
    ("sabores-brasil-guarda", "Sabores do Brasil", "Salgados e doces, também por encomenda para festas", "logo-sabores-do-brasil.webp"),
]
PARCEIRO_IDS = {p[0] for p in PARCEIROS}

# Todas as lojas visíveis, por secção da app. (id, nome mostrado)
SECCOES = [
    ("Restaurantes", "cat-restaurantes.webp", [
        ("boom-burger-guarda", "Boom! Burger"), ("goola-acai-guarda", "Goola Açaí"),
        ("12aa2cbb-01bd-443b-a17e-633c169d4864", "Sabores de Casa Açaí"),
        ("mcdonalds-guarda", "McDonald's"), ("burgerking-guarda", "Burger King"), ("kfc-guarda", "KFC"),
        ("jyosmi-sushi-guarda", "Jyosmi Sushi"), ("fuku-sushi-guarda", "Fuku Sushi"),
        ("pordosol-guarda", "Pôr do Sol Kebab & Pizza"), ("donerkebab-guarda", "Doner Kebab & Pizza"),
        ("pizzaria-central-guarda", "Pizzaria Central"), ("tiagos-pizza-guarda", "Tiago's Pizza"),
        ("leonidas-guarda", "Leonidas Chocolates"),
    ]),
    ("Supermercados", "cat-supermercados.webp", [
        ("continente-guarda", "Continente"), ("auchan-guarda", "Auchan"), ("pingodoce-guarda", "Pingo Doce"),
        ("intermarche-guarda", "Intermarché"), ("mercadona-guarda", "Mercadona (beleza e higiene)"),
    ]),
    ("Farmácia", "cat-farmacia.webp", [
        ("farmacia-se-guarda", "Farmácia da Sé"), ("farmacia-teixeira-guarda", "Farmácia Teixeira"), ("wells-guarda", "Wells"),
    ]),
    ("Lojas", "cat-lojas.webp", [
        ("worten-guarda", "Worten"), ("zippy-guarda", "Zippy"), ("leroy-merlin-guarda", "Leroy Merlin"),
        ("kiwoko-guarda", "Kiwoko"), ("naturhouse-guarda", "Natur House"),
    ]),
    ("Festas", "cat-festas.webp", [
        ("sabores-brasil-guarda", "Sabores do Brasil"),
    ]),
]
LOGOS = {p[0]: p[3] for p in PARCEIROS}

# Grelha do início da app, pela mesma ordem do client_home_screen.dart (27/11/2026).
# (rótulo, imagem, chave do pedido de exemplo ou da ficha)
GRELHA_APP = [
    ("Amigo", "amigo-icone.webp", "amigo"),
    ("Restaurantes", "cat-restaurantes.webp", "boom"),
    ("Supermercados", "cat-supermercados.webp", "mercado"),
    ("Farmácia", "cat-farmacia.webp", "farmacia"),
    ("Lojas", "cat-lojas.webp", "i-lojas"),
    ("Enviar\nEncomenda", "cat-encomenda.webp", "i-encomenda"),
    ("Levar\nCompras", "cat-compras.webp", "i-compras"),
    ("Favores", "cat-favores.webp", "i-favores"),
    ("Reservar\nMesa", "cat-reservar_mesa.webp", "i-mesa"),
    ("Beleza", "cat-beleza.webp", "i-beleza"),
    ("Limpeza", "cat-limpeza.webp", "limpeza"),
    ("Casa e\nManutenção", "cat-casa.webp", "i-casa"),
    ("Festas", "cat-festas.webp", "i-festas"),
    ("Sobremesas", "cat-sobremesas.webp", "goola"),
    ("Lavagem Auto", "cat-lavagem_auto.webp", "i-lavagem"),
    ("Loja Online", "cat-lojas.webp", "i-online"),
]

# Serviços (definições da plataforma a 27/11/2026)
SERVICOS = [
    ("limpeza", "Limpeza da casa", "cat-limpeza.webp",
     "Uma profissional de confiança vai a tua casa e deixa tudo impecável. Marcas o dia e a hora na app e cancelas sem custos até 24 horas antes.",
     "T0 ou T1 35 € · T2 45 € · T3 55 € · T4 ou maior 70 €"),
    ("casa", "Casa e manutenção", "cat-casa.webp",
     "Montagens, pequenas reparações, jardim e pequenas mudanças, com profissionais da Guarda.",
     "Descreves o trabalho e recebes o preço na app"),
    ("lavagem", "Lavagem auto", "cat-lavagem_auto.webp",
     "Vamos buscar o carro, lavamos e devolvemos-to limpo. Não perdes tempo nenhum.",
     "Exterior 12 € · Completa 20 €"),
    ("favores", "Favores", "cat-favores.webp",
     "Levantar uma encomenda, pagar uma conta, entregar ou buscar chaves, ir à farmácia com a tua receita. Descreves o que precisas e um estafeta trata.",
     "Normal 6 € · Expresso 10 € · Passar em tua casa primeiro +2 €"),
    ("encomenda", "Enviar encomenda", "cat-encomenda.webp",
     "Levamos uma encomenda de uma porta para outra, dentro da Guarda.",
     "Vês o preço na app antes de confirmar"),
    ("compras", "Levar compras", "cat-compras.webp",
     "Um estafeta faz as compras por ti e leva-tas a casa, com o talão na app.",
     "Vês o preço na app antes de confirmar"),
    ("mesa", "Reservar mesa", "cat-reservar_mesa.webp",
     "Escolhes o restaurante, o dia e a hora, e a mesa fica reservada.",
     "Reserva feita na app"),
    ("festas", "Festas por encomenda", "cat-festas.webp",
     "Salgados, doces e bolos com data marcada, para o aniversário ou para a festa lá de casa.",
     "Cento de salgados 52,50 € · Pudim de leite 26,25 €"),
    ("online", "Loja Online", "cat-lojas.webp",
     "Produtos da loja online do Bora, enviados pelo correio.",
     "Portes e prazos na ficha de cada produto"),
    ("beleza", "Beleza", "cat-beleza.webp",
     "Barbearias e salões da Guarda com marcação pela app. Estamos a preparar as primeiras casas.",
     "Em breve"),
]

FESTAS_MENU = [
    ("Salgados variados (unidade)", "0,53 €"), ("Brigadeiro ou beijinho de coco", "1,05 €"),
    ("Salgados grandes", "3,15 €"), ("Coxinha com catupiri (grande)", "3,68 €"),
    ("Bolo de cenoura simples", "12,60 €"), ("Pudim de leite", "26,25 €"),
    ("Bolo de cenoura com recheio e cobertura de brigadeiro", "29,40 €"), ("Cento de salgados (qualquer sabor)", "52,50 €"),
]
