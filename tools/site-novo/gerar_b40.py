#!/usr/bin/env python3
"""Bloco B40 (nota 90, 06/12/2026): páginas do site que vêm da base e as novas.

    python tools/site-novo/gerar_b40.py                 # lê a base e gera tudo
    python tools/site-novo/gerar_b40.py --so-dados      # só escreve dados/lojas-menu.json
    python tools/site-novo/gerar_b40.py --de-json F     # gera a partir de um JSON já exportado

O que escreve (na raiz do bora-site):
  - dados/lojas-menu.json      as lojas parceiras visíveis na app, com o menu e os preços
  - loja/<slug>.html           uma página por loja, com o menu em HTML e em JSON-LD
                               (schema.org Restaurant/Menu, ou Store/OfferCatalog)
  - en/*.html                  a versão inglesa das páginas principais
  - ajuda/*.html               o centro de ajuda, um artigo por tema
  - bora-mais.html, anunciar.html, trabalhar.html
  - parceiros.html e as páginas da moldura comum (rodapé com as ligações novas)
  - sitemap.xml

Pensado para correr todos os dias pela GitHub Action `.github/workflows/lojas-diario.yml`
(só corre quando esse ficheiro estiver no ramo por omissão `main` e o segredo
CLOUDFLARE_API_TOKEN existir; até lá corre-se à mão).

Chave: a chave PUBLICÁVEL do Supabase (a mesma que a página /verificar já publica,
só lê o que a app mostra a qualquer pessoa). Pode vir de SUPABASE_PUBLISHABLE_KEY.
O script recusa uma chave secreta (service_role / sb_secret_): esta página é pública.

Não inventa nada: o que não está na base não aparece. Medicamentos e produtos com
receita ficam fora da página (só na app, com as regras da farmácia).
"""
import argparse
import base64
import datetime
import html
import json
import os
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import gerar as G  # noqa: E402  (moldura do site novo: cabeçalho, rodapé, ajuda)
from dados import APP, BAIXAR, EMAIL, WHATS, APPSTORE, PLAY, LIVRO, SERVICOS  # noqa: E402

RAIZ = G.RAIZ
SITE = "https://boraguarda.com"
E = html.escape

SUPABASE_URL = os.environ.get("SUPABASE_URL", "https://ojykpzwqrtusfeakzrna.supabase.co").rstrip("/")
# Chave publicável (pública por desenho; já está em verificar/index.html).
CHAVE_PUBLICA = "sb_publishable_ylfhSuS2D_JoKmtFY-x6-A_DlOgHhVP"


def chave():
    k = (os.environ.get("SUPABASE_PUBLISHABLE_KEY") or os.environ.get("SUPABASE_ANON_KEY")
         or CHAVE_PUBLICA).strip()
    if k.startswith("sb_secret_"):
        sys.exit("Recusado: isto é uma chave secreta. O site só usa a chave publicável.")
    if k.startswith("eyJ"):
        try:
            meio = k.split(".")[1]
            papel = json.loads(base64.urlsafe_b64decode(meio + "=" * (-len(meio) % 4))).get("role")
        except Exception:
            papel = None
        if papel != "anon":
            sys.exit("Recusado: a chave não é a anon (papel %r)." % papel)
    return k


# ───────────────────────── dados ─────────────────────────

def rest(caminho):
    k = chave()
    saida, passo, inicio = [], 1000, 0
    while True:
        req = urllib.request.Request(
            SUPABASE_URL + "/rest/v1/" + caminho,
            headers={"apikey": k, "Authorization": "Bearer " + k,
                     "Range-Unit": "items", "Range": f"{inicio}-{inicio + passo - 1}"})
        with urllib.request.urlopen(req, timeout=120) as r:
            parte = json.loads(r.read().decode())
        saida.extend(parte)
        if len(parte) < passo:
            return saida
        inicio += passo


def slug(texto):
    t = unicodedata.normalize("NFKD", texto or "")
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"[^a-zA-Z0-9]+", "-", t).strip("-").lower()
    return t or "loja"


def e_teste(loja):
    alvo = (str(loja.get("id")) + " " + str(loja.get("name"))).lower()
    return "demo" in alvo or "teste" in alvo or "test " in alvo


# Lojas sem montra (encomendas feitas em casa, como as de festas): a morada e as
# coordenadas são da pessoa, não de uma loja aberta ao público. Nunca vão para o site.
SEM_MORADA_CATEGORIAS = {"festas"}
SEM_MORADA_IDS = {"sabores-brasil-guarda"}


def tirar_morada_privada(l):
    if l.get("category") in SEM_MORADA_CATEGORIAS or str(l.get("id")) in SEM_MORADA_IDS:
        for k in ("address", "lat", "lng"):
            l.pop(k, None)
    return l


def recolher():
    """Lojas parceiras que a app mostra a toda a gente, com o menu."""
    lojas = rest(
        "restaurants?approval_status=eq.approved&is_partner=eq.true&coming_soon=eq.false"
        "&is_active_admin=eq.true&select=id,name,category,cuisine_type,address,lat,lng,"
        "photo_url,hero_image_url,about_text,business_hours&order=name")
    saida = []
    for l in lojas:
        if e_teste(l):
            continue
        prods = rest(
            "products?restaurant_id=eq.%s&is_available=eq.true&requires_prescription=not.is.true"
            "&or=(is_medicine.is.null,is_medicine.eq.false)"
            "&select=name,description,price,category,sort_order&order=sort_order.asc.nullslast,name.asc"
            % urllib.parse.quote(str(l["id"])))
        seccoes, ordem = {}, {}
        for i, p in enumerate(prods):
            if not p.get("price") or float(p["price"]) <= 0:
                continue
            cat = (p.get("category") or "Outros").strip()
            if "medicament" in cat.lower():
                continue
            seccoes.setdefault(cat, []).append({
                "name": p["name"].strip(),
                "description": (p.get("description") or "").strip(),
                "price": round(float(p["price"]), 2)})
            ordem.setdefault(cat, i)
        if not seccoes:
            continue
        tirar_morada_privada(l)
        l["slug"] = slug(l["name"])
        l["seccoes"] = [{"nome": c, "itens": seccoes[c]} for c in sorted(seccoes, key=lambda c: ordem[c])]
        saida.append(l)
    return {"gerado_em": datetime.date.today().isoformat(), "lojas": saida}


# ───────────────────────── peças comuns ─────────────────────────

def com_base(doc):
    """Páginas em pastas (loja/, ajuda/, en/): a moldura usa caminhos relativos à
    raiz, por isso o <base href="/"> vai logo a seguir ao charset."""
    return doc.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="/">', 1)


def escrever(nome, doc):
    destino = RAIZ / nome
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(doc, encoding="utf-8", newline="\n")
    print("escrito", nome, len(doc))


def pagina_pt(nome, titulo, desc, corpo, ref, extra=""):
    caminho = nome[:-len("index.html")] if nome.endswith("index.html") else nome[:-5]
    doc = G.head(titulo, desc, caminho, extra + '<link rel="stylesheet" href="assets/novo/b40.css?v=20261206">\n') + corpo + G.fim()
    escrever(nome, com_base(doc) if "/" in nome else doc)


def topo_pt(titulo, texto, migalhas, ref):
    m = " › ".join(f'<a href="{h}">{E(t)}</a>' if h else E(t) for t, h in migalhas)
    return f'''<section class="cabeca" data-marco-topo>
  <div class="wrap">
    <p class="migalha"><a href="index.html">Início</a> › {m}</p>
    <h1>{E(titulo)}</h1>
    <p>{texto}</p>
    <span data-portas-topo></span>
  </div>
</section>
'''


def euro(v):
    return ("%.2f" % v).replace(".", ",") + " €"


def ld(obj):
    return ('<script type="application/ld+json">'
            + json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
            + "</script>\n")


DIAS = [("mon", "Segunda", "Monday"), ("tue", "Terça", "Tuesday"), ("wed", "Quarta", "Wednesday"),
        ("thu", "Quinta", "Thursday"), ("fri", "Sexta", "Friday"), ("sat", "Sábado", "Saturday"),
        ("sun", "Domingo", "Sunday")]


def horas(loja):
    bh = loja.get("business_hours")
    if not isinstance(bh, dict):
        return []
    out = []
    for k, pt, en in DIAS:
        v = bh.get(k)
        if isinstance(v, dict):
            ab, fe = v.get("open"), v.get("close")
            out.append((pt, en, None if (v.get("closed") or not ab or not fe) else (ab, fe)))
    return out


# ───────────────────────── página de uma loja ─────────────────────────

TIPO = {"restaurant": "Restaurant", "festas": "Bakery", "pharmacy": "Pharmacy"}
O_QUE = {"restaurant": "Restaurante", "festas": "Encomendas para festas", "pharmacy": "Farmácia",
         "supermarket": "Mercado", "store": "Loja"}


def json_ld_loja(l, url, data):
    tipo = TIPO.get(l.get("category"), "Store")
    obj = {"@context": "https://schema.org", "@type": tipo, "@id": url + "#loja",
           "name": l["name"], "url": url}
    img = l.get("hero_image_url") or l.get("photo_url")
    if img:
        obj["image"] = img
    if l.get("address"):
        obj["address"] = {"@type": "PostalAddress", "streetAddress": l["address"],
                          "addressLocality": "Guarda", "addressCountry": "PT"}
    if l.get("lat") and l.get("lng"):
        obj["geo"] = {"@type": "GeoCoordinates", "latitude": float(l["lat"]), "longitude": float(l["lng"])}
    if l.get("cuisine_type") and tipo != "Pharmacy":
        obj["servesCuisine"] = l["cuisine_type"]
    esp = []
    for _, en, h in horas(l):
        if h:
            esp.append({"@type": "OpeningHoursSpecification", "dayOfWeek": "https://schema.org/" + en,
                        "opens": h[0], "closes": h[1]})
    if esp:
        obj["openingHoursSpecification"] = esp

    def oferta(it):
        return {"@type": "Offer", "price": "%.2f" % it["price"], "priceCurrency": "EUR"}

    if tipo in ("Restaurant", "Bakery"):
        obj["hasMenu"] = {"@type": "Menu", "name": "Menu de " + l["name"], "inLanguage": "pt-PT",
                          "hasMenuSection": [{
                              "@type": "MenuSection", "name": s["nome"],
                              "hasMenuItem": [dict({"@type": "MenuItem", "name": it["name"], "offers": oferta(it)},
                                                   **({"description": it["description"]} if it["description"] else {}))
                                              for it in s["itens"]]} for s in l["seccoes"]]}
    else:
        obj["hasOfferCatalog"] = {"@type": "OfferCatalog", "name": "Produtos de " + l["name"],
                                  "itemListElement": [{
                                      "@type": "OfferCatalog", "name": s["nome"],
                                      "itemListElement": [dict(oferta(it), itemOffered={"@type": "Product", "name": it["name"]})
                                                          for it in s["itens"]]} for s in l["seccoes"]]}
    return obj


def data_pt(iso):
    meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
             "setembro", "outubro", "novembro", "dezembro"]
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} de {meses[d.month - 1]} de {d.year}"


def pagina_loja(l, data):
    url = f"{SITE}/loja/{l['slug']}"
    o_que = O_QUE.get(l.get("category"), "Loja")
    n = sum(len(s["itens"]) for s in l["seccoes"])
    rotulo = "Menu" if l.get("category") in TIPO and l.get("category") != "pharmacy" else "Produtos"
    sobre = " ".join((l.get("about_text") or "").split())
    texto = E(sobre[:260]) if sobre else f"{E(o_que)} na Guarda, no Bora. {n} artigos com o preço da app."
    ref = "loja-" + l["slug"][:30]
    pedir = G.loja_url(l["id"])

    seccoes = []
    for s in l["seccoes"]:
        itens = "".join(
            f'<div><p><b>{E(it["name"])}</b>' + (f'<small>{E(it["description"])}</small>' if it["description"] else "")
            + f'</p><span>{euro(it["price"])}</span></div>' for it in s["itens"])
        seccoes.append(f'<div class="grupo"><h2>{E(s["nome"])}</h2><div class="menu-k">{itens}</div></div>')

    info = []
    if l.get("address"):
        mapa = "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(l["address"])
        info.append(f'<div class="caixa"><h3>Onde fica</h3><p><a href="{E(mapa)}">{E(l["address"])}</a></p></div>')
    hs = horas(l)
    if hs:
        linhas = "".join(f"<li><b>{d}</b> {('%s – %s' % h) if h else 'Fechado'}</li>" for d, _, h in hs)
        info.append(f'<div class="caixa"><h3>Horário</h3><ul class="horas">{linhas}</ul></div>')

    corpo = G.cabecalho(ref=ref) + "<main>" + topo_pt(
        l["name"], texto, [("Lojas e entregas", "entregas.html"), (l["name"], None)], ref) + f'''
<section class="band"><div class="wrap">
  <div class="cab"><div><h2>{rotulo} e preços</h2><p class="lead">{n} artigos. Preços da app a {data_pt(data)}. O preço final aparece sempre na app antes de confirmares; a entrega é à parte (2,50 € até 4 km).</p></div>
  <div class="contacto-acoes"><a class="btn btn-verde" href="{E(pedir)}">Pedir na app</a><a class="btn btn-laranja" href="{BAIXAR}?de=site-{ref}">Descarregar a app</a></div></div>
  {"".join(seccoes)}
</div></section>
''' + (f'<section class="band granito"><div class="wrap duas">{"".join(info)}</div></section>\n' if info else "") + '''<span data-portas-fim></span>
</main>
''' + G.bloco_ajuda() + G.rodape(ref)
    desc = f"{rotulo} e preços de {l['name']} na Guarda. Pede pelo Bora: entrega desde 2,50 €."
    pagina_pt(f"loja/{l['slug']}.html", f"{l['name']} — {rotulo.lower()} e preços | Bora Guarda", desc,
              corpo, ref, ld(json_ld_loja(l, url, data)))


# ───────────────────────── centro de ajuda (PT-PT) ─────────────────────────
# Fontes: docs/contexto/03-regras-de-negocio.md (repo da app) e tools/site-novo/dados.py
# (definições da plataforma lidas a 27/11/2026). Nada de promessas do que não existe.

SERV = {s[0]: s for s in SERVICOS}

ARTIGOS = [
    ("pedidos-e-entregas", "Pedidos e entregas", "Onde entregamos, quanto custa e como acompanhas o pedido.", [
        ("Onde entregam?", "Na cidade da Guarda e arredores, até 15 km do centro. A app diz-te se a tua morada está dentro da zona."),
        ("Quanto custa a entrega?", "2,50 € até 4 km. A partir dos 4 km, mais 0,50 € por km. O valor exato aparece na app antes de confirmares o pedido."),
        ("Qual é a diferença entre lojas parceiras e as outras?", "Nas lojas parceiras é a própria casa que prepara o teu pedido e um estafeta leva-o. Nas outras lojas (por exemplo, os supermercados) um estafeta do Bora faz as compras por ti e mostra-te o talão na app. O Bora é um serviço de entrega independente dessas marcas."),
        ("Os sacos pagam-se?", "Sim, aparecem na conta antes de confirmares: 0,30 € por pedido de restaurante e 0,10 € por saco nos mercados."),
        ("E os produtos ao quilo?", "A fruta, a carne e outros produtos ao peso só têm o preço certo depois de pesados. O estafeta escreve na app o valor da etiqueta da balança e tu recebes um aviso com o valor final. Se pagas em dinheiro, pagas esse valor à porta. Se pagaste com cartão ou MB Way e ficou mais barato, a diferença vai para a tua carteira Bora."),
        ("Consigo ver onde está o meu pedido?", "Sim. Depois de um estafeta aceitar, vês o caminho dele no mapa da app até à tua porta."),
    ]),
    ("pagamentos", "Pagamentos, carteira e tokens", "Como pagar, o que é a carteira Bora e como usar os tokens.", [
        ("Como posso pagar?", "Com cartão, MB Way ou dinheiro à porta. Em dinheiro, o pedido pode ir até 40 €."),
        ("O que é a carteira Bora?", "É o saldo que tens dentro da app. Quando há uma devolução e escolhes a carteira, o valor fica lá e podes usá-lo logo no pedido seguinte."),
        ("O que são os tokens?", "Cada pedido dá-te tokens. Podes usá-los para descontar nos pedidos seguintes. Num pedido usas, no máximo, metade do valor dos tokens que tens; a app mostra-te o limite."),
        ("O que é o código BEMVINDO?", "Um presente para estreares: usas o código na app e ganhas 5 € em tokens, uma vez por pessoa."),
    ]),
    ("cancelamentos-e-reembolsos", "Cancelamentos e reembolsos", "Quando cancelar é grátis e como recebes o dinheiro de volta.", [
        ("Posso cancelar um pedido?", "Sim, na app. O custo depende de onde o pedido já vai:"
         "<ul><li>Nos primeiros 3 minutos e sem estafeta: grátis.</li>"
         "<li>Depois dos 3 minutos, ainda sem estafeta: 1 €.</li>"
         "<li>Com um estafeta já a caminho da loja: 2,50 €.</li>"
         "<li>Depois de o estafeta recolher o pedido: o valor total.</li></ul>"
         "A app mostra-te sempre o custo antes de confirmares o cancelamento."),
        ("Como recebo o dinheiro de volta?", "Quando há devolução, escolhes na app: a carteira Bora, com o valor todo e para usar logo, ou a devolução para o cartão ou MB Way, também com o valor todo, que demora 5 a 10 dias úteis."),
        ("Veio alguma coisa mal no pedido.", "Fala connosco pela app, no botão laranja de ajuda, ou pelo WhatsApp. Diz-nos o número do pedido e, se puderes, manda uma fotografia."),
    ]),
    ("servicos", "Favores, limpeza e reservas", "Como funcionam os serviços que não são entregas.", [
        ("O que são os Favores?", "Um recado que um estafeta faz por ti: levantar uma encomenda, pagar uma conta, entregar chaves, ir à farmácia com a tua receita. " + SERV["favores"][4].replace(" · ", "; ") + "."),
        ("Um favor pode custar mais do que o combinado?", "Se o que pediste custar mais do que o orçamento que deste, a app pede-te autorização antes de o estafeta avançar."),
        ("Como funciona a limpeza da casa?", "Marcas o dia e a hora na app e uma profissional da Guarda vai a tua casa. Preços: " + SERV["limpeza"][4].replace(" · ", "; ") + ". Cancelas sem custos até 24 horas antes; se te enganaste a marcar, cancelar nos primeiros 5 minutos também não tem custo."),
        ("Como reservo uma mesa?", "Na app escolhes o restaurante, o dia e a hora. Algumas casas pedem 3 € adiantados para guardar a mesa: quando chegas, 2 € descontam na tua conta. Se cancelares com mais de 2 horas de antecedência, recebes os 3 € de volta; depois disso, ou se não apareceres, não há devolução."),
        ("E a lavagem do carro?", "Vamos buscar o carro, lavamos e devolvemos-to limpo. " + SERV["lavagem"][4].replace(" · ", "; ") + "."),
    ]),
    ("conta-e-seguranca", "Conta, privacidade e suporte", "Falar connosco, a tua conta e os teus dados.", [
        ("Como falo com o suporte?", f'Na app, pelo botão laranja de ajuda ou pelo Amigo, a qualquer hora. Ou pelo <a href="{G.wa("Olá! Preciso de ajuda com o Bora App")}">WhatsApp 937 501 673</a> e por <a href="mailto:{EMAIL}">{EMAIL}</a>.'),
        ("O que é o Amigo Bora?", "O assistente dentro da app. Sabe o que há na Guarda, ajuda-te a escolher e responde a qualquer hora."),
        ("Que dados guardam sobre mim?", 'Só o que é preciso para o pedido chegar a ti. Está tudo explicado na <a href="privacidade.html">Política de Privacidade</a>.'),
        ("Quero fazer uma reclamação formal.", f'Podes usar o <a href="{LIVRO}">Livro de Reclamações</a> eletrónico. Antes disso, fala connosco: quase sempre resolvemos logo.'),
    ]),
    ("lojas-parceiras", "Para lojas e restaurantes", "Pôr o teu negócio no Bora e o que esperar.", [
        ("Quanto custa entrar?", "Não há mensalidade nem taxa de adesão. O Bora só ganha quando vendes, e as condições ficam por escrito antes de começares."),
        ("Quem monta a loja na app?", "Nós. Montamos a tua loja com os teus produtos, fotos e preços, e ajustamos o que for preciso."),
        ("A minha loja aparece no Google?", "Cada loja parceira tem uma página neste site com o menu e os preços tirados da app, e mostra a data da última atualização."),
        ("Posso anunciar no Bora?", 'Os anúncios pagos ainda não abriram. Vê a página <a href="anunciar.html">Anunciar no Bora</a>.'),
        ("Como começo?", 'Vê <a href="ser-parceiro.html">Ser parceiro</a> e fala connosco por escrito.'),
    ]),
    ("estafetas", "Para estafetas", "Como começar, como se recebe e o que vem aí.", [
        ("O que preciso para ser estafeta?", "18 anos ou mais, veículo próprio (bicicleta, mota ou carro), telemóvel com internet e os documentos que a app pede no registo."),
        ("Como recebo?", "Ganhas por cada entrega e vês os ganhos do dia na app. As contas fazem-se uma vez por semana, no acerto semanal."),
        ("Há metas e bónus?", "Brevemente. Estamos a preparar metas semanais com bónus. Quando abrirem, as regras ficam escritas na app antes de contarem."),
        ("Posso levantar o saldo quando quiser?", "Brevemente. Por agora, o pagamento é feito no acerto semanal."),
        ("Como começo?", 'Vê <a href="trabalhar.html">Trabalhar no Bora</a>.'),
    ]),
]


def ajuda():
    cards = "".join(
        f'<a class="passo-c" style="text-decoration:none" href="ajuda/{k}.html"><b>{E(t)}</b><span>{E(d)}</span></a>'
        for k, t, d, _ in ARTIGOS)
    corpo = G.cabecalho(ref="ajuda") + "<main>" + topo_pt(
        "Centro de ajuda.", "Escolhe o tema. Se não encontrares a resposta, fala connosco: respondemos a qualquer hora.",
        [("Centro de ajuda", None)], "ajuda") + f'''
<section class="band"><div class="wrap"><div class="passos temas">{cards}</div>
<p class="nota">As respostas rápidas também estão nas <a href="faq.html">perguntas frequentes</a>.</p></div></section>
<span data-portas-fim></span>
</main>
''' + G.bloco_ajuda() + G.rodape("ajuda")
    pagina_pt("ajuda/index.html", "Centro de ajuda — Bora", "Ajuda do Bora na Guarda: entregas, pagamentos, cancelamentos, serviços, conta, lojas e estafetas.", corpo, "ajuda")

    for k, t, d, qs in ARTIGOS:
        lista = "".join(f'<details open><summary>{E(q)}</summary><div class="resp">{a if "<" in a else E(a)}</div></details>' for q, a in qs)
        outros = "".join(f'<a href="ajuda/{k2}.html">{E(t2)}</a>' for k2, t2, _, _ in ARTIGOS if k2 != k)
        faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": "pt-PT",
                  "mainEntity": [{"@type": "Question", "name": q,
                                  "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", " ", a).strip()}}
                                 for q, a in qs]}
        corpo = G.cabecalho(ref="ajuda-" + k) + "<main>" + topo_pt(
            t, E(d), [("Centro de ajuda", "ajuda/index.html"), (t, None)], "ajuda-" + k) + f'''
<section class="band"><div class="wrap faq" style="max-width:860px">{lista}
<div class="tambem"><p>Outros temas:</p><div class="pilulas">{outros}</div></div></div></section>
<span data-portas-fim></span>
</main>
''' + G.bloco_ajuda() + G.rodape("ajuda-" + k)
        pagina_pt(f"ajuda/{k}.html", f"{t} — Centro de ajuda do Bora", d, corpo, "ajuda-" + k, ld(faq_ld))


# ───────────────────────── Bora+, Anunciar, Trabalhar ─────────────────────────

def em_breve(texto):
    return f'<p><span class="selo-p">Brevemente</span></p><p>{texto}</p>'


def bora_mais():
    corpo = G.cabecalho(ref="bora-mais") + "<main>" + topo_pt(
        "Bora+. Brevemente.", "Estamos a preparar uma assinatura do Bora para quem pede muitas vezes. Ainda não está à venda.",
        [("Bora+", None)], "bora-mais") + f'''
<section class="band"><div class="wrap duas">
  <div class="caixa"><h3>O que vai ser</h3>{em_breve("Uma assinatura mensal, pensada para poupar nas entregas. Os detalhes (preço, o que inclui e como se cancela) ficam escritos aqui e na app antes de abrir.")}</div>
  <div class="caixa"><h3>Hoje</h3><p>Não há nada para pagar nem para subscrever. Continuas a pedir como sempre, e cada pedido já te dá tokens para descontar nos seguintes.</p><div class="contacto-acoes"><a class="btn btn-verde" href="ajuda/pagamentos.html">Como funcionam os tokens</a></div></div>
</div></section>
<span data-portas-fim></span>
</main>
''' + G.bloco_ajuda() + G.rodape("bora-mais")
    pagina_pt("bora-mais.html", "Bora+ — brevemente | Bora Guarda", "Bora+: a assinatura do Bora para quem pede muitas vezes. Brevemente; ainda não está à venda.", corpo, "bora-mais")


def anunciar():
    w = G.wa("Olá! Tenho um negócio na Guarda e quero saber como anunciar no Bora.")
    corpo = G.cabecalho(ref="anunciar") + "<main>" + topo_pt(
        "Anunciar no Bora.", "Para lojas, restaurantes e serviços da Guarda que querem ser vistos por quem já pede pelo Bora.",
        [("Anunciar no Bora", None)], "anunciar") + f'''
<section class="band"><div class="wrap duas">
  <div class="caixa"><h3>Anúncios na app</h3>{em_breve("Destaques pagos dentro da app, no início e nas categorias. Ainda não abriram. Se queres ser dos primeiros, deixa o teu contacto e avisamos-te quando houver preços.")}</div>
  <div class="caixa"><h3>O que já tens sem pagar nada</h3><ul><li>A tua loja na app, montada por nós.</li><li>Uma página neste site com o teu menu e os teus preços, com a data da última atualização, para quem te procura no Google.</li><li>Sem mensalidade nem taxa de adesão: o Bora só ganha quando vendes.</li></ul><div class="contacto-acoes"><a class="btn btn-linha" href="ser-parceiro.html">Ser parceiro</a></div></div>
</div></section>
<section class="band" data-portas-fim><div class="wrap"><div class="baixar"><div><h2>Falamos?</h2><p class="lead">Escreve-nos. Respondemos por escrito, com calma.</p><div class="contacto-acoes"><a class="btn btn-laranja" href="{w}">{G.IC["whats"]}WhatsApp</a><a class="btn btn-linha" href="mailto:{EMAIL}?subject=Anunciar%20no%20Bora">{G.IC["mail"]}{EMAIL}</a></div></div></div></div></section>
</main>
''' + G.rodape("anunciar")
    pagina_pt("anunciar.html", "Anunciar no Bora — Guarda", "Anúncios para negócios da Guarda na app Bora: brevemente. O que já tens sem pagar nada.", corpo, "anunciar")


def trabalhar():
    corpo = G.cabecalho(ref="trabalhar") + "<main>" + topo_pt(
        "Trabalhar no Bora.", "Entregar, ter a tua loja na app ou prestar serviços na Guarda. Escolhe o teu caminho.",
        [("Trabalhar no Bora", None)], "trabalhar") + f'''
<section class="band"><div class="wrap">
  <div class="trabalha">
    <a class="cartao-t" href="estafetas.html"><img src="assets/novo/cat-encomenda.webp" alt="" width="200" height="200" loading="lazy"><div><b>Estafeta</b><span>Entregas na Guarda, nas horas que te dão jeito. Ganhas por entrega.</span><em>Ser estafeta →</em></div></a>
    <a class="cartao-t" href="ser-parceiro.html"><img src="assets/novo/cat-lojas.webp" alt="" width="200" height="200" loading="lazy"><div><b>Loja ou restaurante</b><span>A tua casa na app, montada por nós. Sem mensalidade.</span><em>Ser parceiro →</em></div></a>
  </div>
</div></section>
<section class="band granito"><div class="wrap">
  <h2 style="margin-bottom:22px">Para estafetas: o que já existe e o que vem aí.</h2>
  <div class="duas">
    <div class="caixa"><h3>Hoje</h3><ul><li>Ganhas por cada entrega e vês os ganhos do dia na app.</li><li>As contas fazem-se uma vez por semana, no acerto semanal.</li><li>Liga-te quando quiseres, sem horários fixos.</li></ul></div>
    <div class="caixa"><h3>Metas da semana</h3>{em_breve("Bónus por cumprires metas de entregas na semana. As regras ficam escritas na app antes de contarem.")}</div>
    <div class="caixa"><h3>Levantar o saldo</h3>{em_breve("Pedir o saldo já ganho quando quiseres, sem esperar pelo acerto semanal.")}</div>
    <div class="caixa"><h3>Dúvidas</h3><p>Está tudo no <a href="ajuda/estafetas.html">centro de ajuda para estafetas</a>.</p></div>
  </div>
</div></section>
<span data-portas-fim></span>
</main>
''' + G.bloco_ajuda() + G.rodape("trabalhar")
    pagina_pt("trabalhar.html", "Trabalhar no Bora — Guarda", "Ser estafeta ou parceiro do Bora na Guarda. Metas da semana e levantamento do saldo: brevemente.", corpo, "trabalhar")


# ───────────────────────── versão inglesa ─────────────────────────

EN_PT = {"en/index.html": "", "en/stores.html": "entregas", "en/services.html": "mais",
         "en/partners.html": "ser-parceiro", "en/couriers.html": "estafetas", "en/help.html": "faq"}
EN_NAV = [("Stores", "en/stores.html"), ("Services", "en/services.html"), ("Partners", "en/partners.html"),
          ("Couriers", "en/couriers.html"), ("Help", "en/help.html")]

EN_SERV = {
    "limpeza": ("House cleaning", "A trusted cleaner from Guarda comes to your home. Book the day and time in the app; cancel free of charge up to 24 hours before.", "T0 or T1 €35 · T2 €45 · T3 €55 · T4 or larger €70"),
    "casa": ("Home and repairs", "Assembly, small repairs, garden work and small moves, with professionals from Guarda.", "Describe the job and get the price in the app"),
    "lavagem": ("Car wash", "We pick up your car, wash it and bring it back clean.", "Exterior €12 · Full €20"),
    "favores": ("Errands", "Pick up a parcel, pay a bill, drop off or collect keys, take your prescription to the pharmacy. Tell us what you need and a courier handles it.", "Normal €6 · Express €10 · Stop at your home first +€2"),
    "encomenda": ("Send a parcel", "We take a parcel from one door to another, within Guarda.", "See the price in the app before confirming"),
    "compras": ("Shopping run", "A courier does your shopping and brings it home, with the receipt in the app.", "See the price in the app before confirming"),
    "mesa": ("Book a table", "Choose the restaurant, the day and the time, and the table is booked.", "Booked in the app"),
    "festas": ("Party orders", "Savoury snacks, sweets and cakes for a set date.", "See the menu in the app"),
    "online": ("Online shop", "Products from the Bora online shop, sent by post.", "Shipping and times on each product"),
    "beleza": ("Beauty", "Barbers and salons in Guarda, booked through the app. Coming soon.", "Coming soon"),
}


def en_head(nome, titulo, desc, extra=""):
    pt = EN_PT[nome]
    en = "en/" if nome == "en/index.html" else nome[:-5]
    doc = G.head(titulo, desc, en, G.hreflang(pt, en) + extra + '<link rel="stylesheet" href="assets/novo/b40.css?v=20261206">\n')
    doc = doc.replace('<html lang="pt-PT">', '<html lang="en">', 1).replace(
        '<meta property="og:locale" content="pt_PT">', '<meta property="og:locale" content="en_GB">', 1)
    return com_base(doc)


def en_topo(ref):
    nav = "".join(f'<a href="{h}">{t}</a>' for t, h in EN_NAV)
    return f'''<header class="topo" id="topo">
  <div class="wrap">
    <a class="marca" href="en/index.html" aria-label="Bora, home"><img src="assets/novo/bora-logo.webp" alt="Bora" width="520" height="290"></a>
    <nav class="nav" aria-label="Main">{nav}</nav>
    <div class="topo-acoes">
      <a class="btn btn-site" href="{APP}">Order on the web</a>
      <a class="btn btn-laranja" href="{BAIXAR}?de=site-en-{ref}">Get the app</a>
      <button class="menu-btn" id="menuBtn" aria-expanded="false" aria-controls="gaveta" aria-label="Open menu">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
      </button>
    </div>
  </div>
</header>
<div class="gaveta" id="gaveta">{nav}<a href="{APP}">Order on the web</a><a href="index.html" hreflang="pt-PT" lang="pt-PT">Português</a></div>
'''


def en_cabeca(titulo, texto, migalha, pt_href):
    return f'''<section class="cabeca" data-marco-topo>
  <div class="wrap">
    <p class="migalha"><a href="en/index.html">Home</a> › {E(migalha)} · <a href="{pt_href}" hreflang="pt-PT" lang="pt-PT">Português</a></p>
    <h1>{E(titulo)}</h1>
    <p>{texto}</p>
    <span data-portas-topo></span>
  </div>
</section>
'''


def en_rodape(ref):
    w = G.wa("Hello! I need help with the Bora App")
    return f'''<footer>
  <div class="wrap">
    <div class="rod">
      <div><img src="assets/novo/bora-logo.webp" alt="Bora" width="520" height="290" loading="lazy"><p>Deliveries, shopping and services in Guarda, in one app.</p></div>
      <div><h4>Order</h4><ul><li><a href="en/stores.html">Stores and delivery</a></li><li><a href="en/services.html">Services</a></li><li><a href="{APP}">Order on the web</a></li><li><a href="{BAIXAR}?de=site-en-rodape-{ref}">Get the app</a></li></ul></div>
      <div><h4>Bora</h4><ul><li><a href="en/partners.html">Become a partner</a></li><li><a href="en/couriers.html">Become a courier</a></li><li><a href="en/help.html">Help</a></li></ul></div>
      <div><h4>Contact</h4><ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="{w}">WhatsApp 937 501 673</a></li><li><a href="termos.html" hreflang="pt-PT">Terms (Portuguese)</a></li><li><a href="regras-checkin.html" hreflang="pt-PT">Daily check-in rules (Portuguese)</a></li><li><a href="privacidade.html" hreflang="pt-PT">Privacy (Portuguese)</a></li><li><a href="{LIVRO}">Complaints book</a></li></ul></div>
    </div>
    <div class="rod-fim"><span>© 2026 Bora · Made in Guarda, Portugal · <a href="index.html" hreflang="pt-PT" lang="pt-PT">Português</a></span></div>
  </div>
</footer>
<div class="barra" id="barra">
  <a class="btn btn-laranja" href="{BAIXAR}?de=site-en-barra-{ref}">Get the app</a>
  <a class="btn btn-verde" href="{APP}">Order on the web</a>
</div>
'''


def en_ajuda():
    w = G.wa("Hello! I need help with the Bora App")
    return f'''<section class="band granito" aria-labelledby="t-help">
  <div class="wrap">
    <div class="cab"><div><h2 id="t-help">Need help?</h2><p class="lead">In the app, the orange help button and the Amigo assistant answer 24 hours a day (in Portuguese). Our team in Guarda also answers in writing.</p></div></div>
    <div class="contacto-acoes"><a class="btn btn-verde" href="{w}">{G.IC["whats"]}WhatsApp 937 501 673</a><a class="btn btn-linha" href="mailto:{EMAIL}?subject=Help%20Bora">{G.IC["mail"]}{EMAIL}</a></div>
  </div>
</section>
'''


def en_portas(ref):
    return f'''<div class="contacto-acoes"><a class="btn btn-laranja" href="{BAIXAR}?de=site-en-{ref}">{G.IC["baixar"]}Get the app</a><a class="btn btn-claro" href="{APP}">{G.IC["ecra"]}Order on the web</a></div>
<p class="nota">The app is free on iPhone (<a href="{APPSTORE}">App Store</a>) and Android (<a href="{PLAY}">Google Play</a>). It is in Portuguese.</p>'''


def en_pagina(nome, titulo, desc, corpo, ref, extra=""):
    escrever(nome, en_head(nome, titulo, desc, extra) + en_topo(ref) + "<main>" + corpo
             + "<span data-portas-fim></span>\n</main>\n" + en_ajuda() + en_rodape(ref) + G.fim())


def ingles(dados_lojas):
    from dados import PARCEIROS, SECCOES, PARCEIRO_IDS
    slugs = {l["id"]: l["slug"] for l in dados_lojas}
    n_lojas = sum(len(x[2]) for x in SECCOES)

    en_pagina("en/index.html", "Bora — Delivery and services in Guarda, Portugal",
              "Food, groceries, pharmacy, cleaning and errands in Guarda, Portugal, in one app. Delivery from €2.50.",
              en_cabeca("All of Guarda, at your door.",
                        "Food, groceries, pharmacy, cleaning and errands. Order in one app, and local people from Guarda bring it to you.",
                        "English", "index.html").replace("<span data-portas-topo></span>", en_portas("heroi")) + f'''
<section class="factos" aria-label="Bora in numbers"><div class="wrap"><ul>
  <li><b>{n_lojas} stores</b><span>restaurants, supermarkets, pharmacies and shops</span></li>
  <li><b>€2.50</b><span>delivery up to 4 km</span></li>
  <li><b>3 ways to pay</b><span>card, MB Way or cash</span></li>
</ul></div></section>
<section class="band"><div class="wrap duas">
  <div class="caixa"><h3>Order anything in town</h3><p>Local partner restaurants prepare your order and a courier brings it. In other stores, such as supermarkets, a Bora courier does the shopping for you and shows you the receipt in the app.</p><div class="contacto-acoes"><a class="btn btn-verde" href="en/stores.html">See the stores</a></div></div>
  <div class="caixa"><h3>Not just food</h3><p>House cleaning, car wash, errands, parcels and table bookings, with trusted people from Guarda.</p><div class="contacto-acoes"><a class="btn btn-linha" href="en/services.html">See the services</a></div></div>
</div></section>
<section class="band granito"><div class="wrap duas">
  <div class="caixa"><h3>Have a business?</h3><p>Put your shop on Bora and sell to the whole city. No monthly fee.</p><div class="contacto-acoes"><a class="btn btn-linha" href="en/partners.html">Become a partner</a></div></div>
  <div class="caixa"><h3>Want to earn delivering?</h3><p>Deliver in Guarda, at your own pace.</p><div class="contacto-acoes"><a class="btn btn-linha" href="en/couriers.html">Become a courier</a></div></div>
</div></section>
''', "inicio", ld({"@context": "https://schema.org", "@type": "Organization", "name": "Bora", "url": SITE + "/en/",
                  "logo": SITE + "/assets/img/apple-touch-icon.png", "areaServed": "Guarda, Portugal", "email": EMAIL}))

    grupos = []
    nomes_en = {"Restaurantes": "Restaurants", "Supermercados": "Supermarkets", "Farmácia": "Pharmacy",
                "Lojas": "Shops", "Festas": "Party orders"}
    for sec, ico, lojas in SECCOES:
        cards = []
        for i, n in lojas:
            selo = '<span class="selo-p">Partner</span>' if i in PARCEIRO_IDS else ""
            menu = (f'<a href="loja/{slugs[i]}.html" hreflang="pt-PT">Menu and prices (Portuguese)</a>'
                    if i in slugs else "")
            cards.append(f'<div class="loja-l"><div><b>{E(n)}</b>{selo}<span>{menu}</span></div>'
                         f'<em><a href="{G.loja_url(i)}">Order →</a></em></div>')
        grupos.append(f'<div class="grupo"><h2><img src="assets/novo/{ico}" alt="" width="44" height="44">{E(nomes_en[sec])}</h2><div class="lojas-lista">{"".join(cards)}</div></div>')
    en_pagina("en/stores.html", "Stores and delivery in Guarda — Bora",
              "Restaurants, supermarkets, pharmacies and shops in Guarda, Portugal, delivered by Bora. Delivery from €2.50.",
              en_cabeca("Everything Guarda sells, at your door.", "Tap a store and it opens in the app, ready to order.",
                        "Stores", "entregas.html") + f'''
<section class="band"><div class="wrap">{"".join(grupos)}</div></section>
<section class="band granito"><div class="wrap duas">
  <div class="caixa"><h3>Delivery price</h3><ul><li>€2.50 up to 4 km.</li><li>Beyond 4 km, €0.50 per extra km.</li><li>We deliver in Guarda, up to 15 km from the centre.</li><li>The exact price is shown in the app before you confirm.</li></ul></div>
  <div class="caixa"><h3>Partners and other stores</h3><p>Partner stores prepare your order and a courier brings it. In other stores a Bora courier does the shopping for you and shows you the receipt in the app. Bora is a delivery service independent of these brands.</p></div>
</div></section>
''', "stores")

    linhas = []
    for k, *_ in SERVICOS:
        n, t, p = EN_SERV[k]
        linhas.append(f'<div class="caixa"><h3>{E(n)}</h3><p>{E(t)}</p><p><span class="selo-p">{E(p)}</span></p></div>')
    en_pagina("en/services.html", "Services in Guarda — Bora",
              "House cleaning, repairs, car wash, errands, parcels and table bookings in Guarda, Portugal, through the Bora app.",
              en_cabeca("Your home, your car and your errands, sorted.", "Trusted people from Guarda. App prices as of 27 November 2026.",
                        "Services", "mais.html") + f'''
<section class="band"><div class="wrap duas">{"".join(linhas)}</div></section>
''', "services")

    w = G.wa("Hello! I have a business in Guarda and want to join Bora.")
    en_pagina("en/partners.html", "Put my business on Bora — Guarda",
              "Put your shop on Bora and sell to the whole of Guarda. No monthly fee and no joining fee.",
              en_cabeca("Customers already search on their phone. You just need to be there.",
                        "No cost to start. We set up your store in the app, with your products and your photos.",
                        "Partners", "ser-parceiro.html") + f'''
<section class="band"><div class="wrap duas">
  <div class="caixa"><h3>What you get</h3><ul><li>New customers from the whole city.</li><li>Local couriers for deliveries.</li><li>Payments by card, MB Way or cash.</li><li>A page on this website with your menu and prices, showing the date of the last update.</li></ul></div>
  <div class="caixa"><h3>What it costs</h3><ul><li>No monthly fee and no joining fee.</li><li>Bora only earns when you sell.</li><li>The terms are put in writing before you start.</li></ul></div>
  <div class="caixa"><h3>Advertising</h3><p><span class="selo-p">Coming soon</span></p><p>Paid highlights inside the app are not open yet.</p></div>
  <div class="caixa"><h3>Let's talk</h3><div class="contacto-acoes"><a class="btn btn-laranja" href="{w}">{G.IC["whats"]}WhatsApp</a><a class="btn btn-linha" href="mailto:{EMAIL}?subject=Partner%20Bora">{G.IC["mail"]}Email</a></div></div>
</div></section>
''', "partners")

    w = G.wa("Hello! I want to be a Bora courier.")
    en_pagina("en/couriers.html", "Become a Bora courier in Guarda",
              "Deliver in Guarda with Bora, at your own pace. Requirements and how to start.",
              en_cabeca("Want to earn money delivering?", "Become a Bora courier and deliver in Guarda, at your own pace.",
                        "Couriers", "estafetas.html") + f'''
<section class="band"><div class="wrap duas">
  <div class="caixa"><h3>What you need</h3><ul><li>18 years or older.</li><li>Your own vehicle: bicycle, motorbike or car.</li><li>A phone with internet.</li><li>The documents the app asks for when you sign up.</li></ul></div>
  <div class="caixa"><h3>How you are paid</h3><ul><li>You earn per delivery and see the day's earnings in the app.</li><li>Accounts are settled once a week.</li><li>Weekly goals with bonuses: <span class="selo-p">coming soon</span></li><li>Withdraw your balance whenever you want: <span class="selo-p">coming soon</span></li></ul></div>
  <div class="caixa"><h3>How to start</h3><p>Message us on WhatsApp and we explain everything. Then download the app, create your account and send your documents.</p><div class="contacto-acoes"><a class="btn btn-verde" href="{w}">{G.IC["whats"]}WhatsApp</a></div></div>
</div></section>
''', "couriers")

    qs = [
        ("What is Bora?", "An app from Guarda that brings restaurants, supermarkets, pharmacies, shops, cleaning, car wash, errands and party orders together. You can also order on the website, without installing anything."),
        ("Where do you deliver?", "In the city of Guarda and surroundings, up to 15 km from the centre. The app tells you if your address is inside the area."),
        ("How much is delivery?", "€2.50 up to 4 km. Beyond 4 km, €0.50 per extra km. You always see the exact price before confirming."),
        ("How can I pay?", "By card, MB Way or cash on delivery. Cash orders can go up to €40."),
        ("Can I cancel an order?", "Yes, in the app. It is free in the first 3 minutes if no courier has accepted it yet; after that €1 while there is no courier; €2.50 once a courier has accepted; and the full amount after the courier has picked it up. The app shows the cost before you confirm."),
        ("How do I get a refund?", "You choose in the app: your Bora wallet (the full amount, to use straight away) or back to your card or MB Way (the full amount, within 5 to 10 working days)."),
        ("Is the app in English?", "The app is in Portuguese. Our team answers on WhatsApp and by email."),
        ("Is there a subscription?", "Not yet. Bora+ is coming soon; it is not on sale."),
    ]
    lista = "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in qs)
    en_pagina("en/help.html", "Help — Bora", "Delivery, payments, cancellations and support for Bora in Guarda, Portugal.",
              en_cabeca("Help.", "Quick answers. The full help centre is in Portuguese.", "Help", "ajuda/index.html") + f'''
<section class="band"><div class="wrap faq" style="max-width:860px">{lista}
<p class="nota">More: <a href="ajuda/index.html" hreflang="pt-PT">Centro de ajuda (Portuguese)</a>.</p></div></section>
''', "help")


# ───────────────────────── moldura das páginas antigas + sitemap ─────────────────────────

def refrescar_moldura():
    """Volta a gerar as páginas do site novo (para levarem o rodapé e o hreflang
    novos). Os termos e a privacidade mantêm o texto: só se troca a moldura."""
    G.inicio(); G.entregas(); G.mais(); G.festas(); G.parceiros(); G.ser_parceiro()
    G.estafetas(); G.faq(); G.beleza(); G.erro404()
    for nome in ("termos.html", "privacidade.html"):
        f = RAIZ / nome
        s = f.read_text(encoding="utf-8")
        ref = nome[:-5]
        s = re.sub(r'<header class="topo[\s\S]*?</header>\n<div class="gaveta" id="gaveta">.*?</div>\n',
                   lambda m: G.cabecalho(ref=ref), s, count=1)
        s = re.sub(r"<footer>[\s\S]*?</footer>\n<div class=\"barra\" id=\"barra\">[\s\S]*?</div>\n",
                   lambda m: G.rodape(ref), s, count=1)
        f.write_text(s, encoding="utf-8")
        print("moldura", nome)


def sitemap(lojas):
    hoje = datetime.date.today().isoformat()
    urls = ["", "entregas", "mais", "festas", "parceiros", "ser-parceiro", "estafetas", "faq", "beleza",
            "bora-mais", "anunciar", "trabalhar", "trabalhos", "orcamento", "ajuda/"] + [f"ajuda/{a[0]}" for a in ARTIGOS] + \
           ["en/", "en/stores", "en/services", "en/partners", "en/couriers", "en/help"] + \
           [f"loja/{l['slug']}" for l in lojas] + ["regras-checkin", "termos", "privacidade"]
    linhas = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        freq = "daily" if u.startswith("loja/") else ("yearly" if u in ("termos", "privacidade") else "weekly")
        linhas.append(f"  <url><loc>{SITE}/{u}</loc><lastmod>{hoje}</lastmod><changefreq>{freq}</changefreq></url>")
    linhas.append("</urlset>\n")
    escrever("sitemap.xml", "\n".join(linhas))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--so-dados", action="store_true")
    ap.add_argument("--de-json")
    a = ap.parse_args()
    if a.de_json:
        dados = json.loads(Path(a.de_json).read_text(encoding="utf-8"))
    else:
        print("A ler da base (chave publicável)...")
        dados = recolher()
        escrever("dados/lojas-menu.json", json.dumps(dados, ensure_ascii=False, indent=1))
    if a.so_dados:
        return
    lojas = [tirar_morada_privada(l) for l in dados["lojas"]]
    print("%d lojas, %d artigos" % (len(lojas), sum(len(s["itens"]) for l in lojas for s in l["seccoes"])))
    for l in lojas:
        pagina_loja(l, dados["gerado_em"])
    ajuda(); bora_mais(); anunciar(); trabalhar(); ingles(lojas)
    refrescar_moldura()
    sitemap(lojas)


if __name__ == "__main__":
    main()
