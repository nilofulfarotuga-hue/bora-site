#!/usr/bin/env python3
"""Gera as páginas do site novo do Bora (27/11/2026).

    python tools/site-novo/gerar.py

Escreve na raiz do bora-site: index, entregas, mais, festas, parceiros, ser-parceiro,
estafetas, faq, beleza, termos, privacidade, 404 e viagens (encaminha para o início,
o TVDE fechou a 04/11/2026). Os termos e a privacidade mantêm o texto legal tal como
está; só muda a moldura. Dados em dados.py.
"""
import html, json, re, subprocess, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from dados import *  # noqa

E = html.escape
V = "20261127"  # versão dos ficheiros comuns (cache)

IC = {
    "baixar": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v11m0 0 4.5-4.5M12 15l-4.5-4.5M5 20h14"/></svg>',
    "ecra": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8M12 17v4"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7Zm0 9.5a2.5 2.5 0 1 1 0-5 2.5 2.5 0 0 1 0 5Z"/></svg>',
    "whats": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8.5 8.5 0 0 1-12.4 7.6L3 21l1.4-5.4A8.5 8.5 0 1 1 21 12Z"/><path d="M9 9.5c.3 2 2.3 4.2 4.6 4.8l1.2-1.2 2 .9c-.3 1.2-1.4 1.9-2.6 1.8-3.4-.4-6.2-3.3-6.6-6.6-.1-1.2.6-2.3 1.8-2.6l.9 2-1.3.9Z"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="m4 7 8 6 8-6"/></svg>',
    "faq": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.5V14M12 17.2v.3"/></svg>',
    "cartao": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2.5" y="5" width="19" height="14" rx="2.5"/><path d="M2.5 10h19M7 15h3"/></svg>',
    "mapa": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 4 3 6.5v13L9 17l6 2.5 6-2.5V4l-6 2.5L9 4Z"/><path d="M9 4v13M15 6.5v13"/></svg>',
    "token": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5v9M9.5 10a2.5 2 0 0 1 5 0c0 2.5-5 1.5-5 4a2.5 2 0 0 0 5 0"/></svg>',
}

def wa(txt):
    from urllib.parse import quote
    return f"{WHATS}?text={quote(txt)}"

def head(titulo, desc, caminho, extra=""):
    return f'''<!DOCTYPE html>
<html lang="pt-PT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(titulo)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="https://boraguarda.com/{caminho}">
<meta name="theme-color" content="#16A34A">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_PT">
<meta property="og:title" content="{E(titulo)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="https://boraguarda.com/{caminho}">
<meta property="og:image" content="https://boraguarda.com/assets/img/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/img/favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="manifest" href="manifest.json">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/novo/bora.css?v={V}">
{extra}</head>
<body>
'''

NAV = [("Lojas", "entregas.html"), ("Serviços", "mais.html"), ("Amigo", "index.html#amigo"),
       ("Parceiros", "parceiros.html"), ("Estafetas", "estafetas.html"), ("Ajuda", "ajuda/index.html")]

def cabecalho(solido=False, ref="topo"):
    nav = "".join(f'<a href="{h}">{t}</a>' for t, h in NAV)
    gav = "".join(f'<a href="{h}">{t}</a>' for t, h in NAV)
    return f'''<header class="topo{' solido' if solido else ''}" id="topo">
  <div class="wrap">
    <a class="marca" href="index.html" aria-label="Bora, início"><img src="assets/novo/bora-logo.webp" alt="Bora" width="520" height="290"></a>
    <nav class="nav" aria-label="Principal">{nav}</nav>
    <div class="topo-acoes">
      <a class="btn btn-site" href="{APP}">Pedir pelo site</a>
      <a class="btn btn-laranja" href="{BAIXAR}?de=site-{ref}">Descarregar</a>
      <button class="menu-btn" id="menuBtn" aria-expanded="false" aria-controls="gaveta" aria-label="Abrir menu">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
      </button>
    </div>
  </div>
</header>
<div class="gaveta" id="gaveta">{gav}<a href="{APP}">Pedir pelo site</a></div>
'''

def portas(ref, claro=True, attr=""):
    return f'''<div class="portas"{attr}>
  <div class="porta"><a class="btn btn-laranja" href="{BAIXAR}?de=site-{ref}">{IC["baixar"]}Descarregar a app</a><small>Grátis no iPhone e no Android</small></div>
  <div class="porta"><a class="btn {'btn-claro' if claro else 'btn-verde'}" href="{APP}">{IC["ecra"]}Pedir pelo site</a><small>No computador, sem instalar nada</small></div>
</div>'''

def bloco_ajuda():
    return f'''<section class="band granito" id="ajuda" aria-labelledby="t-ajuda">
  <div class="wrap">
    <div class="cab"><div><h2 id="t-ajuda">Precisas de ajuda?</h2><p class="lead">Respondemos a qualquer hora. Escolhe o caminho que te dá mais jeito.</p></div></div>
    <div class="ajuda">
      <a href="{APP}"><img src="assets/novo/amigo-icone.webp" alt="" width="144" height="144"><b>Na app, a qualquer hora</b><span>O botão laranja de ajuda e o Amigo respondem 24 horas por dia.</span></a>
      <a href="{wa('Olá! Preciso de ajuda com o Bora App')}">{IC["whats"]}<b>WhatsApp do Bora</b><span>937 501 673. A equipa da Guarda responde por escrito.</span></a>
      <a href="mailto:{EMAIL}?subject=Ajuda%20Bora">{IC["mail"]}<b>Email</b><span>{EMAIL}</span></a>
      <a href="ajuda/index.html">{IC["faq"]}<b>Centro de ajuda</b><span>Entregas, pagamentos, cancelamentos, serviços e mais.</span></a>
    </div>
  </div>
</section>
'''

def rodape(ref):
    return f'''<footer>
  <div class="wrap">
    <div class="rod">
      <div>
        <img src="assets/novo/bora-logo.webp" alt="Bora" width="520" height="290" loading="lazy">
        <p>Entregas, compras e serviços na Guarda, numa app só.</p>
      </div>
      <div><h4>Pedir</h4><ul><li><a href="entregas.html">Lojas e entregas</a></li><li><a href="mais.html">Serviços</a></li><li><a href="festas.html">Festas</a></li><li><a href="{APP}">Pedir pelo site</a></li><li><a href="{BAIXAR}?de=site-rodape-{ref}">Descarregar a app</a></li></ul></div>
      <div><h4>Bora</h4><ul><li><a href="index.html#amigo">Amigo Bora</a></li><li><a href="parceiros.html">Parceiros</a></li><li><a href="ser-parceiro.html">Ser parceiro</a></li><li><a href="estafetas.html">Ser estafeta</a></li><li><a href="trabalhar.html">Trabalhar no Bora</a></li><li><a href="anunciar.html">Anunciar no Bora</a></li><li><a href="bora-mais.html">Bora+</a></li></ul></div>
      <div><h4>Contacto</h4><ul><li><a href="ajuda/index.html">Centro de ajuda</a></li><li><a href="faq.html">Perguntas frequentes</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="{wa('Olá! Preciso de ajuda com o Bora App')}">WhatsApp 937 501 673</a></li><li><a href="termos.html">Termos</a></li><li><a href="regras-checkin.html">Regras do check-in</a></li><li><a href="privacidade.html">Privacidade</a></li><li><a href="{LIVRO}">Livro de Reclamações</a></li></ul></div>
    </div>
    <div class="rod-fim"><span>© 2026 Bora · Feito na Guarda · <a href="en/index.html" hreflang="en" lang="en">English</a></span><span>Este site foi feito por nós. Queres um assim para o teu negócio? <a href="orcamento.html">Pede orçamento</a></span></div>
  </div>
</footer>
<div class="barra" id="barra">
  <a class="btn btn-laranja" href="{BAIXAR}?de=site-barra-{ref}">Descarregar</a>
  <a class="btn btn-verde" href="{APP}">Pedir pelo site</a>
</div>
'''

def fim(scripts=""):
    return f'<script src="assets/novo/bora.js?v={V}"></script>\n{scripts}</body>\n</html>\n'

def cabeca(titulo, texto, migalha, ref, com_portas=True):
    p = portas(ref, attr=' data-portas-topo') if com_portas else '<span data-portas-topo></span>'
    return f'''<section class="cabeca" data-marco-topo>
  <div class="wrap">
    <p class="migalha"><a href="index.html">Início</a> › {E(migalha)}</p>
    <h1>{E(titulo)}</h1>
    <p>{texto}</p>
    {p}
  </div>
</section>
'''

# Páginas com versão inglesa (geradas por gerar_b40.py). Caminho limpo PT -> EN.
EN_PAR = {"index.html": "en/", "entregas.html": "en/stores", "mais.html": "en/services",
          "ser-parceiro.html": "en/partners", "estafetas.html": "en/couriers", "faq.html": "en/help"}

def hreflang(pt, en):
    return (f'<link rel="alternate" hreflang="pt-PT" href="https://boraguarda.com/{pt}">\n'
            f'<link rel="alternate" hreflang="en" href="https://boraguarda.com/{en}">\n'
            f'<link rel="alternate" hreflang="x-default" href="https://boraguarda.com/{pt}">\n')

def pagina(nome, titulo, desc, corpo, ref, scripts="", extra_head=""):
    if nome in EN_PAR:
        extra_head = hreflang("" if nome == "index.html" else nome.replace(".html", ""), EN_PAR[nome]) + extra_head
    doc = head(titulo, desc, "" if nome == "index.html" else nome.replace(".html", ""), extra_head) + corpo + fim(scripts)
    (RAIZ / nome).write_text(doc, encoding="utf-8")
    print("escrito", nome, len(doc))

def card_loja(i, nome, linha=None):
    logo = LOGOS.get(i)
    img = f"assets/novo/{logo}" if logo else None
    return img

# ---------------------------------------------------------------- início
def inicio():
    from dados import GRELHA_APP
    ladrilhos = []
    for rot, img, k in GRELHA_APP:
        cls = "app-t amigo" if k == "amigo" else "app-t"
        longo = ' class="longo"' if max(len(x) for x in rot.split(chr(10))) > 11 else ''
        ladrilhos.append(f'<button class="{cls}" data-k="{k}" aria-label="{E(rot.replace(chr(10), " "))}"><img src="assets/novo/{img}" alt="" width="200" height="200"><span{longo}>{E(rot)}</span></button>')
    serv = {s[0]: s for s in SERVICOS}
    def f(k, nome, img, txt, preco, link=APP, botao="Abrir na app"):
        return {"nome": nome, "img": f"assets/novo/{img}", "txt": txt, "preco": preco, "link": link, "botao": botao}
    fichas = {
        "i-lojas": f("i-lojas", "Lojas", "cat-lojas.webp", "Worten, Zippy, Leroy Merlin, Kiwoko e Natur House. Um estafeta compra por ti e leva-te o talão.", "Entrega desde 2,50 €", "entregas.html#lojas", "Ver as lojas"),
        "i-encomenda": f("i-encomenda", "Enviar encomenda", "cat-encomenda.webp", serv["encomenda"][3], serv["encomenda"][4]),
        "i-compras": f("i-compras", "Levar compras", "cat-compras.webp", serv["compras"][3], serv["compras"][4]),
        "i-favores": f("i-favores", "Favores", "cat-favores.webp", serv["favores"][3], serv["favores"][4]),
        "i-mesa": f("i-mesa", "Reservar mesa", "cat-reservar_mesa.webp", serv["mesa"][3], serv["mesa"][4]),
        "i-beleza": f("i-beleza", "Beleza", "cat-beleza.webp", serv["beleza"][3], serv["beleza"][4], "beleza.html", "Saber mais"),
        "i-casa": f("i-casa", "Casa e manutenção", "cat-casa.webp", serv["casa"][3], serv["casa"][4]),
        "i-festas": f("i-festas", "Festas", "cat-festas.webp", serv["festas"][3], serv["festas"][4], "festas.html", "Ver o que há"),
        "i-lavagem": f("i-lavagem", "Lavagem auto", "cat-lavagem_auto.webp", serv["lavagem"][3], serv["lavagem"][4]),
        "i-online": f("i-online", "Loja Online", "cat-lojas.webp", serv["online"][3], serv["online"][4]),
    }
    cenarios = {
        "boom": {"nome": "Boom! Burger", "sub": "Hambúrgueres artesanais", "logo": "assets/novo/logo-boom.webp", "link": loja_url("boom-burger-guarda"),
                 "itens": [["Boom! Bombástico", 13.65], ["Batata gulosa", 6.83]], "pag": "mbway", "linha": "Entrega desde 2,50 € até 4 km", "ladrilho": "boom",
                 "passos": ["A Boom está a preparar", "O estafeta recolheu o pedido", "A caminho da tua porta"], "fim": "Chegou. Bom apetite!"},
        "goola": {"nome": "Goola Açaí", "sub": "Bowls de açaí do La Vie", "logo": "assets/novo/logo-goola.webp", "link": loja_url("goola-acai-guarda"),
                  "itens": [["Big Bowl", 11.55]], "pag": "cartao", "linha": "Entrega desde 2,50 € até 4 km", "ladrilho": "goola",
                  "passos": ["A Goola está a preparar", "O estafeta recolheu o pedido", "A caminho da tua porta"], "fim": "Chegou. Está fresquinho!"},
        "mercado": {"nome": "Continente", "sub": "Um estafeta compra por ti", "logo": "assets/novo/cat-supermercados.webp", "link": loja_url("continente-guarda"),
                    "itens": [["Leite meio gordo 1 L", .86], ["Ovos classe M/L, 12 un.", 3.49], ["Azeite virgem extra 75 cl", 4.29]], "pag": "dinheiro", "linha": "Entrega desde 2,50 € até 4 km", "ladrilho": "mercado",
                    "passos": ["O estafeta está a fazer as tuas compras", "Compras pagas, talão na app", "A caminho da tua porta"], "fim": "Chegou. O talão está na app."},
        "farmacia": {"nome": "Farmácia da Sé", "sub": "Farmácia parceira", "logo": "assets/novo/logo-farmacia-se.webp", "link": loja_url("farmacia-se-guarda"),
                     "itens": [["Creme muda-fraldas Halibut 150 g", 15.40]], "pag": "mbway", "linha": "Entrega desde 2,50 € até 4 km", "ladrilho": "farmacia",
                     "passos": ["A farmácia está a preparar", "O estafeta recolheu o pedido", "A caminho da tua porta"], "fim": "Chegou. Melhoras!"},
        "limpeza": {"nome": "Limpeza da casa", "sub": "Profissionais da Guarda", "logo": "assets/novo/cat-limpeza.webp", "link": APP,
                    "itens": [["Limpeza de casa T2", 45.00]], "pag": "cartao", "linha": "Escolhes o dia e a hora na app", "ladrilho": "limpeza",
                    "passos": ["Profissional confirmada", "A sair para tua casa", "A chegar à tua porta"], "fim": "A tua casa vai ficar impecável."},
    }
    amigo = {
        "hamburguer": {"p": "Apetece-me um hambúrguer. O que há?", "r": ["Na Boom! Burger, aqui na Guarda, o Clássico custa 11,55 € e o Bombástico 13,65 €.", "Queres que ponha um no carrinho? A entrega até 4 km custa 2,50 €."]},
        "receita": {"p": "Preciso de um remédio com receita.", "r": ["Isso trata-se com um Favor: o estafeta passa em tua casa para levar a receita, vai à farmácia e traz-te o remédio.", "O Favor custa 6 € e a paragem em tua casa mais 2 €. Abro-te o pedido?"]},
        "limpeza": {"p": "Quero a casa limpa esta semana.", "r": ["Marcas na app o dia e a hora, e uma profissional da Guarda vai a tua casa.", "Um T2 fica em 45 € e podes cancelar sem custos até 24 horas antes. Ajudo-te a marcar?"]},
        "jantar": {"p": "Não sei o que jantar.", "r": ["Que tal sushi? Há o Jyosmi e o Fuku. Ou um kebab no Doner Kebab, atrás da Sé.", "Diz-me o que te apetece e eu mostro-te o que está aberto agora."]},
    }
    dados_demo = json.dumps({"cenarios": cenarios, "fichas": fichas, "amigo": amigo}, ensure_ascii=False).replace("</", "<\\/")

    parceiros = "".join(
        f'<a class="loja r" style="--d:{d}ms" href="{loja_url(i)}"><img src="assets/novo/{img}" alt="{E(n)}" width="240" height="240" loading="lazy"><div><b>{E(n)}</b><span>{E(l)}</span><em>Ver a loja →</em></div></a>'
        for (i, n, l, img), d in zip(PARCEIROS, [0, 60, 110, 150, 180, 200]))
    outras = []
    for sec, ico, lojas in SECCOES:
        for i, n in lojas:
            if i in PARCEIRO_IDS: continue
            outras.append(f'<a href="{loja_url(i)}"><img src="assets/novo/{ico}" alt="" width="24" height="24" loading="lazy">{E(n)}</a>')

    perguntas = "".join(f'<button class="pergunta" data-p="{k}" aria-pressed="false">{E(v["p"])}</button>' for k, v in amigo.items())

    corpo = cabecalho(ref="topo") + f'''<main id="inicio">
<section class="heroi" aria-labelledby="titulo">
  <img class="heroi-foto" src="assets/novo/guarda.webp" alt="" width="1376" height="768" fetchpriority="high">
  <div class="wrap">
    <div>
      <p class="selo e" style="--d:0ms">{IC["pin"]}Feito na Guarda, para a Guarda</p>
      <h1 id="titulo" class="e" style="--d:40ms;--y:18px">A Guarda inteira, à tua porta.</h1>
      <p class="sub e" style="--d:130ms">Comida, compras do mercado, farmácia, limpeza e favores. Pedes numa app só e quem leva é gente da cidade.</p>
      <div class="e" style="--d:200ms" data-marco-topo data-portas-topo>{portas("heroi")}</div>
      <p class="bemvindo e" style="--d:240ms">Primeiro pedido? Usa o código <b>BEMVINDO</b> e ganhas 5 € para estrear.</p>
    </div>
    <div class="demo e-demo" aria-label="O início da app Bora, para experimentar">
      <div class="telemovel">
        <div class="ilha"></div>
        <div class="ecra">
          <div class="ecra-topo"><span>9:41</span><span>Bora</span></div>
          <div class="vistas" id="vistas">
            <section class="v v-inicio on" data-v="inicio">
              <div class="app-bar"><div><b>Olá!</b><small>O que precisas hoje?</small></div><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9a6 6 0 1 1 12 0c0 6 2.5 7.5 2.5 7.5h-17S6 15 6 9Z"/><path d="M10 20a2 2 0 0 0 4 0"/></svg></div>
              <div class="app-corpo">
                <div class="app-morada">{IC["pin"]}<div><span>Entrega em</span> <b>Guarda</b></div></div>
                <div class="app-busca"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>O que queres pedir hoje?</div>
                <button class="app-amigo" id="appAmigo"><img src="assets/novo/amigo-alegre.webp" alt="" width="200" height="249">Ajuda-me a escolher</button>
                <div class="app-grelha">{"".join(ladrilhos)}</div>
              </div>
              <button class="app-fab" id="appFab" aria-label="Ajuda">?</button>
            </section>
            <section class="v v-info" data-v="info">
              <div class="info"><button class="voltar" id="infoVoltar">← Voltar ao início</button><img id="infoImg" src="assets/novo/cat-favores.webp" alt="" width="200" height="200"><b id="infoNome">Favores</b><p id="infoTxt"></p><span class="preco" id="infoPreco"></span><a id="infoLink" href="{APP}">Abrir na app</a></div>
            </section>
            <section class="v v-loja" data-v="loja">
              <div class="v-cab loja-cab"><img id="lojaLogo" src="assets/novo/logo-boom.webp" alt="" width="240" height="240"><div><b id="lojaNome">Boom! Burger</b><small id="lojaSub">Hambúrgueres artesanais</small></div></div>
              <div class="itens" id="itens"></div>
              <p class="entrega-linha" id="entregaLinha"></p>
              <div class="carrinho" id="carrinho"><span class="carrinho-n" id="carrinhoN"></span><span>Ver carrinho</span></div>
            </section>
            <section class="v v-pagar" data-v="pagar">
              <div class="v-cab"><small id="pagarLoja"></small><b>Como queres pagar?</b></div>
              <div class="pagar"><div class="opcao" data-op="cartao"><i></i>Cartão</div><div class="opcao" data-op="mbway"><i></i>MB Way</div><div class="opcao" data-op="dinheiro"><i></i>Dinheiro à porta</div></div>
              <div class="confirmar" id="confirmar">Confirmar pedido</div>
            </section>
            <section class="v v-mapa" data-v="mapa">
              <div class="mapa">{MAPA}</div>
              <div class="estado" id="estado" aria-live="polite"></div>
            </section>
            <section class="v v-fim" data-v="fim">
              <div class="fim">
                <svg viewBox="0 0 84 84" aria-hidden="true"><circle cx="42" cy="42" r="40" fill="#E8F6EC"/><path class="visto" d="M27 43l10 10 20-21" fill="none" stroke="#16A34A" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>
                <b id="fimTitulo">Chegou.</b>
                <p>Cada pedido dá tokens para descontar no próximo.</p>
                <a id="fimLink" href="{APP}">Pedir de verdade</a>
              </div>
            </section>
          </div>
        </div>
      </div>
      <div class="fichas" id="fichas" role="group" aria-label="Escolhe um pedido de exemplo">
        <button class="ficha" data-c="boom" aria-pressed="false"><img src="assets/novo/logo-boom.webp" alt="" width="32" height="32">Hambúrguer</button>
        <button class="ficha" data-c="goola" aria-pressed="false"><img src="assets/novo/logo-goola.webp" alt="" width="32" height="32">Açaí</button>
        <button class="ficha" data-c="mercado" aria-pressed="false"><img src="assets/novo/cat-supermercados.webp" alt="" width="32" height="32">Compras</button>
        <button class="ficha" data-c="farmacia" aria-pressed="false"><img src="assets/novo/logo-farmacia-se.webp" alt="" width="32" height="32">Farmácia</button>
        <button class="ficha" data-c="limpeza" aria-pressed="false"><img src="assets/novo/cat-limpeza.webp" alt="" width="32" height="32">Limpeza</button>
      </div>
      <div class="demo-rodape">
        <span>Toca num pedido ou numa categoria da app.</span>
        <button class="som" data-som aria-pressed="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9v6h4l5 4V5L8 9H4Z" fill="currentColor"/><path class="onda" d="M16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12"/></svg><span data-som-txt>Som ligado</span></button>
      </div>
    </div>
  </div>
</section>

<section class="factos" aria-label="O Bora em números">
  <div class="wrap"><ul>
    <li><b>27 lojas</b><span>restaurantes, mercados, farmácias e lojas</span></li>
    <li><b>+60 mil</b><span>produtos com o preço à vista</span></li>
    <li><b>2,50 €</b><span>entrega até 4 km</span></li>
    <li><b>3 formas</b><span>cartão, MB Way ou dinheiro</span></li>
  </ul></div>
</section>

<section class="band amigo-banda" id="amigo" aria-labelledby="t-amigo">
  <div class="wrap amigo">
    <div class="amigo-cara">
      <div class="rosto rosto-flutua" aria-hidden="true">
        <img data-r="alegre" src="assets/novo/amigo-alegre.webp" alt="" width="200" height="249">
        <img data-r="a-falar" src="assets/novo/amigo-a-falar.webp" alt="" width="200" height="249" style="opacity:0">
        <img data-r="pensativo" src="assets/novo/amigo-pensativo.webp" alt="" width="200" height="249" style="opacity:0">
        <img data-r="surpreso" src="assets/novo/amigo-surpreso.webp" alt="" width="200" height="249" style="opacity:0">
      </div>
      <button class="som" data-som aria-pressed="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9v6h4l5 4V5L8 9H4Z" fill="currentColor"/><path class="onda" d="M16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12"/></svg><span data-som-txt>Som ligado</span></button>
    </div>
    <div>
      <h2 id="t-amigo">Conhece o Amigo Bora.</h2>
      <p class="lead">Está dentro da app, a qualquer hora. Sabe o que há na Guarda e o que costumas pedir. Pergunta-lhe o que quiseres: comida, mercado, farmácia, favores. Também fala contigo em voz alta.</p>
      <div class="chat" id="chat" aria-live="polite"></div>
      <div class="perguntas" id="perguntas" role="group" aria-label="Perguntas de exemplo">{perguntas}</div>
      <p class="nota">Exemplo de conversa com preços verdadeiros da app. Na app, o Amigo responde com o que está aberto na hora.</p>
      <div class="amigo-acoes"><a class="btn btn-claro" href="{APP}">Abrir a app e falar com o Amigo</a><a class="btn btn-laranja" href="{BAIXAR}?de=site-amigo">Descarregar a app</a></div>
    </div>
  </div>
</section>

<section class="band" id="lojas" aria-labelledby="t-lojas">
  <div class="wrap">
    <div class="cab"><div><h2 id="t-lojas">As casas da Guarda que já estão no Bora.</h2><p class="lead">Parceiros da cidade, com a loja inteira na app. Tocas e vais direto à loja para pedir.</p></div><a class="btn btn-linha" href="entregas.html">Ver todas as lojas</a></div>
    <div class="lojas" data-reveal>{parceiros}</div>
    <div class="tambem">
      <p>E fazemos as tuas compras em mais {len(outras)} lojas da Guarda:</p>
      <div class="pilulas">{"".join(outras)}</div>
      <p class="nota">Nestas lojas um estafeta do Bora compra por ti e leva-te o talão. O Bora é um serviço de entrega independente destas marcas.</p>
    </div>
  </div>
</section>

<section class="band granito" aria-labelledby="t-boom">
  <div class="wrap">
    <div class="video" data-video>
      <video muted autoplay loop playsinline preload="metadata" poster="assets/novo/boom-na-chapa-poster.jpg" width="1280" height="720"><source src="assets/novo/boom-na-chapa.mp4" type="video/mp4"></video>
      <div class="video-txt">
        <p class="video-etq"><img src="assets/novo/logo-boom.webp" alt="" width="30" height="30">Filmado na cozinha da Boom, na Guarda</p>
        <h2 id="t-boom">Da chapa da Boom para a tua mesa.</h2>
        <p>Hambúrgueres feitos na hora. Pedes na app, a Boom prepara e um estafeta da cidade leva-te tudo quente.</p>
      </div>
      <button class="ver-video" aria-label="Ver o vídeo da Boom"><span>Ver o vídeo</span></button>
    </div>
    <div class="pratos" data-reveal>
      <a class="prato r" style="--d:0ms" href="{loja_url('boom-burger-guarda')}"><img src="assets/novo/boom-bombastico.webp" alt="Hambúrguer Boom! Bombástico" width="600" height="400" loading="lazy"><div><b>Bombástico</b><span>13,65 €</span></div></a>
      <a class="prato r" style="--d:60ms" href="{loja_url('boom-burger-guarda')}"><img src="assets/novo/boom-classico.webp" alt="Hambúrguer Boom! Clássico" width="600" height="400" loading="lazy"><div><b>Clássico</b><span>11,55 €</span></div></a>
      <a class="prato r" style="--d:110ms" href="{loja_url('boom-burger-guarda')}"><img src="assets/novo/boom-serra-da-estrela.webp" alt="Hambúrguer Boom! Serra da Estrela" width="600" height="400" loading="lazy"><div><b>Serra da Estrela</b><span>13,77 €</span></div></a>
      <a class="prato r" style="--d:150ms" href="{loja_url('boom-burger-guarda')}"><img src="assets/novo/boom-batata-gulosa.webp" alt="Batata gulosa da Boom" width="600" height="400" loading="lazy"><div><b>Batata gulosa</b><span>6,83 €</span></div></a>
    </div>
    <div class="boom-fim"><a class="btn btn-verde" href="{loja_url('boom-burger-guarda')}">Pedir à Boom</a><p class="nota">Preços da app a 27 de novembro de 2026.</p></div>
  </div>
</section>

<section class="band" id="servicos" aria-labelledby="t-serv">
  <div class="wrap">
    <div class="cab"><div><h2 id="t-serv">Não é só comida.</h2><p class="lead">A casa, o carro e os recados também se tratam no Bora, com gente de confiança da cidade.</p></div><a class="btn btn-linha" href="mais.html">Ver todos os serviços</a></div>
    <div class="servicos" data-reveal>
      {"".join(f'<a class="servico r" style="--d:{d}ms;text-decoration:none" href="mais.html#{k}"><img src="assets/novo/{img}" alt="" width="200" height="200" loading="lazy"><h3>{E(n)}</h3><p>{E(t)}</p><span class="preco">{E(p.split(" · ")[0] if k != "lavagem" else p)}</span></a>' for (k, n, img, t, p), d in zip([s for s in SERVICOS if s[0] in ("limpeza", "lavagem", "favores", "casa", "festas", "compras")], [0, 60, 110, 150, 180, 200]))}
    </div>
  </div>
</section>

<section class="band granito" id="app" aria-labelledby="t-app">
  <div class="wrap dentro">
    <div class="ecras">
      <figure><img src="assets/novo/app-mercado.webp" alt="Ecrã da app Bora com produtos do Continente e preços" width="560" height="1031" loading="lazy"><figcaption>O mercado com os preços à vista</figcaption></figure>
      <figure><img src="assets/novo/app-favores.webp" alt="Ecrã da app Bora para pedir um favor" width="560" height="1128" loading="lazy"><figcaption>Um favor em três toques</figcaption></figure>
    </div>
    <div>
      <h2 id="t-app">Simples como pedir a um vizinho.</h2>
      <p class="lead" style="margin-top:14px">Estes são ecrãs reais da app. Escolhes, pagas como te der jeito e acompanhas até à porta.</p>
      <ul class="lista-sim">
        <li>{IC["cartao"]}<div><b>Pagas como quiseres</b><span>Cartão, MB Way ou dinheiro à porta (até 40 €).</span></div></li>
        <li>{IC["mapa"]}<div><b>Vês o estafeta no mapa</b><span>Sabes onde vai o teu pedido, sem ligares a ninguém.</span></div></li>
        <li>{IC["whats"]}<div><b>Ajuda a qualquer hora</b><span>O Amigo e o suporte da app respondem 24 horas, e a equipa do Bora, aqui na Guarda, segue por escrito.</span></div></li>
        <li>{IC["token"]}<div><b>Ganhas a cada pedido</b><span>Os pedidos dão tokens, que descontam nos pedidos seguintes.</span></div></li>
      </ul>
    </div>
  </div>
</section>

<section class="band" id="download" aria-labelledby="t-baixar" data-portas-fim>
  <div class="wrap">
    <div class="baixar">
      <div>
        <h2 id="t-baixar">Bora? Em dois minutos estás a pedir.</h2>
        <p class="lead">Descarrega grátis, cria a conta e usa o código <b>BEMVINDO</b> para estrear com 5 €. Se estás no computador, pede pelo site.</p>
        {portas("fim")}
        <div class="lojas-app"><a href="{APPSTORE}">App Store →</a><a href="{PLAY}">Google Play →</a></div>
      </div>
      <div class="qr"><img src="assets/novo/qr-baixar.svg" alt="Código QR para descarregar a app Bora" width="188" height="188"><span>Aponta a câmara do telemóvel</span></div>
    </div>
  </div>
</section>

<section class="band" aria-labelledby="t-trab" style="padding-top:0">
  <div class="wrap">
    <h2 id="t-trab" style="margin-bottom:28px">O Bora também é para quem trabalha cá.</h2>
    <div class="trabalha">
      <a class="cartao-t" href="ser-parceiro.html"><img src="assets/novo/cat-lojas.webp" alt="" width="200" height="200" loading="lazy"><div><b>Tens um negócio?</b><span>Põe a tua loja no Bora e vende para a cidade inteira.</span><em>Ser parceiro →</em></div></a>
      <a class="cartao-t" href="estafetas.html"><img src="assets/novo/cat-encomenda.webp" alt="" width="200" height="200" loading="lazy"><div><b>Queres ganhar a entregar?</b><span>Trabalha nas horas que te dão jeito, aqui na Guarda.</span><em>Ser estafeta →</em></div></a>
    </div>
  </div>
</section>
</main>
''' + bloco_ajuda() + rodape("inicio")
    scripts = f'<script type="application/json" id="dados-demo">{dados_demo}</script>\n<script src="assets/novo/inicio.js?v={V}"></script>\n'
    ld = '<script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization","name":"Bora","url":"https://boraguarda.com/","logo":"https://boraguarda.com/assets/img/apple-touch-icon.png","areaServed":"Guarda, Portugal","email":"suporte@boraguarda.com","telephone":"+351937501673","sameAs":["' + APPSTORE + '","' + PLAY + '"]}</script>\n<link rel="preload" as="image" href="assets/novo/guarda.webp">\n'
    pagina("index.html", "Bora — Entregas e serviços na Guarda",
           "Comida, compras do mercado, farmácia, limpeza e favores na Guarda, numa app só. 27 lojas, mais de 60 mil produtos e entrega desde 2,50 €.",
           corpo, "inicio", scripts, ld)

MAPA = ('<svg viewBox="0 0 300 440" preserveAspectRatio="xMidYMid meet" aria-hidden="true"><rect width="300" height="440" fill="#EEF1EC"/><g fill="#dfe6df">'
        + "".join(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="10"/>' for (x0, x1) in [(8,50),(70,140),(160,230),(250,292)] for (y0, y1) in [(8,100),(120,190),(210,280),(300,432)] if (x0, y0) != (70, 120))
        + '</g><rect x="70" y="120" width="70" height="70" rx="10" fill="#cfe3d4"/><text x="105" y="160" text-anchor="middle" font-size="13" font-weight="700" fill="#4A5A52" font-family="Inter,sans-serif">Sé</text>'
        '<path d="M60 70 V200 H150 V290 H240 V372" fill="none" stroke="#16A34A" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" opacity=".22"/>'
        '<path id="rotaFeita" d="M60 70 V200 H150 V290 H240 V372" fill="none" stroke="#16A34A" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
        '<g transform="translate(60 70)"><circle r="17" fill="#fff" stroke="#16A34A" stroke-width="3"/><image id="mapaLogo" href="assets/novo/logo-boom.webp" x="-12" y="-12" width="24" height="24"/></g>'
        '<g transform="translate(240 372)"><circle r="17" fill="#F97316"/><path d="M-8 1 0-7 8 1v8h-5V3h-6v6h-5Z" fill="#fff"/></g>'
        '<g id="estafeta"><circle r="12" fill="#16A34A" stroke="#fff" stroke-width="3"/><circle r="4.5" fill="#fff"/></g></svg>')

# ---------------------------------------------------------------- lojas e entregas
def entregas():
    grupos = []
    ids = {"Restaurantes": "restaurantes", "Supermercados": "mercados", "Farmácia": "farmacia", "Lojas": "lojas", "Festas": "festas"}
    for sec, ico, lojas in SECCOES:
        cards = []
        for i, n in lojas:
            logo = LOGOS.get(i)
            img = f"assets/novo/{logo}" if logo else f"assets/novo/{ico}"
            selo = '<span class="selo-p">Parceiro</span>' if i in PARCEIRO_IDS else ""
            cards.append(f'<a class="loja-l" href="{loja_url(i)}"><img src="{img}" alt="" width="48" height="48" loading="lazy"><div><b>{E(n)}</b>{selo}</div><em>Pedir →</em></a>')
        grupos.append(f'<div class="grupo" id="{ids[sec]}"><h2><img src="assets/novo/{ico}" alt="" width="44" height="44">{E(sec)}</h2><div class="lojas-lista">{"".join(cards)}</div></div>')
    corpo = cabecalho(ref="lojas") + "<main>" + cabeca("Tudo o que a Guarda vende, à tua porta.",
        "27 lojas e mais de 60 mil produtos com o preço à vista. Tocas numa loja e abre-se na app, pronta para pedir.", "Lojas e entregas", "lojas") + f'''
<section class="band"><div class="wrap">{"".join(grupos)}</div></section>
<section class="band granito"><div class="wrap">
  <h2 style="margin-bottom:22px">Como funciona a entrega.</h2>
  <div class="duas">
    <div class="caixa"><h3>Quanto custa</h3><ul><li>2,50 € até 4 km.</li><li>A partir dos 4 km, mais 0,50 € por km.</li><li>Entregamos na Guarda, até 15 km do centro.</li><li>O valor exato aparece na app antes de confirmares.</li></ul></div>
    <div class="caixa"><h3>Lojas parceiras e as outras</h3><p>Nas lojas parceiras a loja prepara o teu pedido e um estafeta leva-o. Nas outras lojas, um estafeta do Bora compra por ti e mostra-te o talão na app. O Bora é um serviço de entrega independente das marcas que não são parceiras.</p></div>
  </div>
</div></section>
</main>
''' + bloco_ajuda() + rodape("lojas")
    pagina("entregas.html", "Lojas e entregas na Guarda — Bora", "Restaurantes, supermercados, farmácias e lojas da Guarda com entrega pelo Bora. Entrega desde 2,50 €.", corpo, "lojas")

# ---------------------------------------------------------------- serviços
def mais():
    linhas = []
    for k, n, img, t, p in SERVICOS:
        if k == "festas":
            btn = f'<a class="btn btn-verde" href="festas.html">Ver as encomendas</a>'
        elif k == "beleza":
            btn = f'<a class="btn btn-linha" href="beleza.html">Saber mais</a>'
        else:
            btn = f'<a class="btn btn-verde" href="{APP}">Pedir na app</a>'
        linhas.append(f'<div class="serv" id="{k}"><img src="assets/novo/{img}" alt="" width="200" height="200" loading="lazy"><div><h3>{E(n)}</h3><p>{E(t)}</p><span class="preco">{E(p)}</span></div>{btn}</div>')
    corpo = cabecalho(ref="servicos") + "<main>" + cabeca("A casa, o carro e os recados, tratados.",
        "Limpeza, manutenção, lavagem do carro e favores, com gente de confiança da Guarda. Preços da app a 27 de novembro de 2026.", "Serviços", "servicos") + f'''
<section class="band"><div class="wrap">{"".join(linhas)}</div></section>
</main>
''' + bloco_ajuda() + rodape("servicos")
    pagina("mais.html", "Serviços na Guarda — Bora", "Limpeza, casa e manutenção, lavagem auto, favores, encomendas e reservas na Guarda, pela app Bora.", corpo, "servicos")

# ---------------------------------------------------------------- festas
def festas():
    menu = "".join(f'<div><b>{E(n)}</b><span>{E(p)}</span></div>' for n, p in FESTAS_MENU)
    corpo = cabecalho(ref="festas") + "<main>" + cabeca("Salgados e doces para a tua festa.",
        "Encomendas com data marcada, feitas na Guarda pela Sabores do Brasil. Escolhes, marcas o dia e recebes em casa.", "Festas", "festas", com_portas=False) + f'''
<section class="band"><div class="wrap">
  <div class="cab"><div style="display:flex;align-items:center;gap:16px"><img src="assets/novo/logo-sabores-do-brasil.webp" alt="Sabores do Brasil" width="240" height="271" style="width:72px;height:auto;border-radius:14px"><div><h2>Sabores do Brasil</h2><p class="lead">Salgados crocantes e doces caseiros, também por unidade.</p></div></div><a class="btn btn-verde" href="{loja_url('sabores-brasil-guarda')}">Encomendar na app</a></div>
  <div class="menu-k">{menu}</div>
  <p class="nota" style="margin-top:14px">Preços da app a 27 de novembro de 2026.</p>
</div></section>
</main>
''' + bloco_ajuda() + rodape("festas")
    pagina("festas.html", "Festas por encomenda na Guarda — Bora", "Salgados, doces e bolos por encomenda na Guarda, com data marcada, pela app Bora.", corpo, "festas")

# ---------------------------------------------------------------- parceiros
def menus_parceiros():
    """Ligações às páginas de menu (loja/<slug>.html), geradas todos os dias por
    gerar_b40.py a partir da base. Sem o ficheiro de dados, não aparece nada."""
    f = RAIZ / "dados" / "lojas-menu.json"
    if not f.exists():
        return ""
    lojas = json.loads(f.read_text(encoding="utf-8")).get("lojas", [])
    if not lojas:
        return ""
    links = "".join(f'<a href="loja/{E(l["slug"])}.html">{E(l["name"])}</a>' for l in lojas)
    return f'<div class="tambem"><p>O menu e os preços de cada casa:</p><div class="pilulas">{links}</div></div>'

def parceiros():
    cards = "".join(f'<a class="loja" href="{loja_url(i)}"><img src="assets/novo/{img}" alt="{E(n)}" width="240" height="240" loading="lazy"><div><b>{E(n)}</b><span>{E(l)}</span><em>Ver a loja →</em></div></a>' for i, n, l, img in PARCEIROS)
    corpo = cabecalho(ref="parceiros") + "<main>" + cabeca("Os parceiros do Bora.",
        "Casas da Guarda com a loja inteira na app. Cada pedido feito aqui é dinheiro que fica na cidade.", "Parceiros", "parceiros", com_portas=False) + f'''
<section class="band"><div class="wrap"><div class="lojas">{cards}</div>
{menus_parceiros()}
<div class="contacto-acoes" style="margin-top:32px"><a class="btn btn-verde" href="entregas.html">Ver todas as lojas</a><a class="btn btn-linha" href="ser-parceiro.html">Quero ser parceiro</a></div></div></section>
</main>
''' + bloco_ajuda() + rodape("parceiros")
    pagina("parceiros.html", "Parceiros do Bora na Guarda", "As lojas parceiras do Bora na Guarda: Boom! Burger, Goola Açaí, Sabores de Casa, Farmácia da Sé, Farmácia Teixeira e Sabores do Brasil.", corpo, "parceiros")

# ---------------------------------------------------------------- ser parceiro
def ser_parceiro():
    w = wa("Olá! Tenho um negócio na Guarda e quero entrar no Bora.")
    corpo = cabecalho(ref="ser-parceiro") + "<main>" + cabeca("O cliente já procura no telemóvel. Falta lá estares.",
        "Entras sem pagar nada para começar. Montamos a tua loja na app, com os teus produtos e as tuas fotos.", "Ser parceiro", "ser-parceiro", com_portas=False) + f'''
<section class="band"><div class="wrap">
  <h2 style="margin-bottom:22px">Como funciona.</h2>
  <div class="passos"><div class="passo-c"><b>Falamos</b><span>Ouvimos como trabalhas e vemos o que faz sentido para a tua casa.</span></div><div class="passo-c"><b>Montamos</b><span>A tua loja é montada por nós, com os teus produtos, fotos e preços.</span></div><div class="passo-c"><b>Abres</b><span>A Guarda inteira passa a ver-te na app e no site.</span></div><div class="passo-c"><b>Ajustamos</b><span>O que não estiver bem muda-se, sem burocracia.</span></div></div>
</div></section>
<section class="band granito"><div class="wrap duas">
  <div class="caixa"><h3>O que ganhas</h3><ul><li>Clientes novos: quem vem pela tua loja vê o resto do Bora, e quem vem pelo resto do Bora vê-te a ti.</li><li>Estafetas da cidade para as entregas.</li><li>Pagamentos por cartão, MB Way ou dinheiro.</li><li>Um site para o teu negócio, de presente.</li></ul></div>
  <div class="caixa"><h3>O que custa</h3><ul><li>Sem mensalidade e sem taxa de adesão.</li><li>O Bora só ganha quando tu vendes.</li><li>As condições ficam por escrito antes de começares, sem letra pequena.</li></ul></div>
</div></section>
<section class="band" data-portas-fim><div class="wrap"><div class="baixar"><div><h2>Bora pôr o teu negócio no mapa?</h2><p class="lead">Fala connosco por escrito. Mostramos-te tudo com calma.</p><div class="contacto-acoes"><a class="btn btn-laranja" href="{w}">{IC["whats"]}Falar por WhatsApp</a><a class="btn btn-claro" href="mailto:{EMAIL}?subject=Quero%20ser%20parceiro%20do%20Bora">{IC["mail"]}Escrever um email</a></div></div></div></div></section>
</main>
''' + rodape("ser-parceiro")
    pagina("ser-parceiro.html", "Pôr o meu negócio no Bora — Guarda", "Põe a tua loja no Bora e vende para a Guarda inteira. Sem mensalidade nem taxa de adesão.", corpo, "ser-parceiro")

# ---------------------------------------------------------------- estafetas
def estafetas():
    w = wa("Olá! Quero ser estafeta do Bora.")
    corpo = cabecalho(ref="estafetas") + "<main>" + cabeca("Queres ganhar dinheiro a entregar?",
        "Torna-te estafeta do Bora e faz entregas na Guarda, ao teu ritmo.", "Estafetas", "estafetas", com_portas=False) + f'''
<section class="band"><div class="wrap">
  <h2 style="margin-bottom:22px">Porque entregar com o Bora.</h2>
  <div class="passos"><div class="passo-c"><b>Horário teu</b><span>Liga-te quando quiseres, sem horários fixos.</span></div><div class="passo-c"><b>Ganhas por entrega</b><span>Recebes por cada pedido, e vês os ganhos do dia na app.</span></div><div class="passo-c"><b>Gente da cidade</b><span>Entregas na Guarda, ruas que conheces.</span></div><div class="passo-c"><b>Apoio da equipa</b><span>Suporte por escrito sempre que precisares.</span></div></div>
</div></section>
<section class="band granito"><div class="wrap duas">
  <div class="caixa"><h3>O que precisas</h3><ul><li>18 anos ou mais.</li><li>Veículo próprio: bicicleta, mota ou carro.</li><li>Telemóvel com internet.</li><li>Os documentos que a app te pede no registo.</li></ul></div>
  <div class="caixa"><h3>Como começar</h3><p>Fala connosco pelo WhatsApp e explicamos-te tudo. Depois descarregas a app, crias a conta e envias os documentos.</p><div class="contacto-acoes"><a class="btn btn-verde" href="{w}">{IC["whats"]}Falar por WhatsApp</a><a class="btn btn-linha" href="{BAIXAR}?de=site-estafetas">Descarregar a app</a></div></div>
</div></section>
<span data-portas-fim></span>
</main>
''' + bloco_ajuda() + rodape("estafetas")
    pagina("estafetas.html", "Ser estafeta do Bora na Guarda", "Faz entregas na Guarda com o Bora, ao teu ritmo. Requisitos e como começar.", corpo, "estafetas")

# ---------------------------------------------------------------- perguntas frequentes
def faq():
    qs = [
        ("O que é o Bora?", "Uma app da Guarda que junta restaurantes, supermercados, farmácias, lojas, limpeza, lavagem do carro, favores e encomendas para festas num só sítio. Também podes pedir pelo site, sem instalar nada."),
        ("Onde entregam?", "Na cidade da Guarda e arredores, até 15 km do centro. A app diz-te se a tua morada está dentro da zona."),
        ("Quanto custa a entrega?", "2,50 € até 4 km. A partir dos 4 km, mais 0,50 € por km. Vês sempre o valor exato antes de confirmares."),
        ("Como posso pagar?", "Com cartão, MB Way ou dinheiro à porta. Em dinheiro, o pedido pode ir até 40 €."),
        ("O que é o código BEMVINDO?", "Um presente para estreares: usas o código na app e ganhas 5 € em tokens, uma vez por pessoa."),
        ("O que são os tokens?", "Cada pedido dá-te tokens. Na app podes usá-los para descontar nos pedidos seguintes, dentro do limite que a app te mostra."),
        ("O que é o Amigo Bora?", "O assistente que vive dentro da app. Sabe o que há na Guarda e o que costumas pedir, ajuda-te a escolher e responde a qualquer hora."),
        ("O que são os Favores?", "Um recado que um estafeta faz por ti: levantar uma encomenda, pagar uma conta, entregar chaves, ir à farmácia com a tua receita. Custa 6 € (expresso 10 €), e passar primeiro em tua casa custa mais 2 €."),
        ("Como funciona a limpeza?", "Marcas o dia e a hora na app e uma profissional da Guarda vai a tua casa. T0 ou T1 35 €, T2 45 €, T3 55 €, T4 ou maior 70 €. Cancelas sem custos até 24 horas antes."),
        ("Posso cancelar um pedido?", "Sim, na app. As regras de cancelamento estão nos <a href=\"termos.html\">Termos e Condições</a>."),
        ("Como falo com o suporte?", f"Na app, pelo botão laranja de ajuda ou pelo Amigo, a qualquer hora. Ou pelo <a href=\"{wa('Olá! Preciso de ajuda com o Bora App')}\">WhatsApp 937 501 673</a> e por <a href=\"mailto:{EMAIL}\">{EMAIL}</a>."),
        ("Como ponho o meu negócio no Bora?", "Vê a página <a href=\"ser-parceiro.html\">Ser parceiro</a> e fala connosco. Montamos a tua loja por ti."),
        ("Como me torno estafeta?", "Vê a página <a href=\"estafetas.html\">Ser estafeta</a> e fala connosco pelo WhatsApp."),
    ]
    lista = "".join(f"<details><summary>{E(q)}</summary><p>{a}</p></details>" for q, a in qs)
    corpo = cabecalho(ref="ajuda") + "<main>" + cabeca("Perguntas frequentes.", "As respostas rápidas. Se faltar alguma, fala connosco: respondemos a qualquer hora.", "Ajuda", "ajuda", com_portas=False) + f'''
<section class="band"><div class="wrap faq" style="max-width:860px">{lista}</div></section>
<span data-portas-fim></span>
</main>
''' + bloco_ajuda() + rodape("ajuda")
    pagina("faq.html", "Perguntas frequentes — Bora", "Entregas, pagamentos, tokens, favores, limpeza e suporte do Bora na Guarda.", corpo, "ajuda")

# ---------------------------------------------------------------- beleza
def beleza():
    corpo = cabecalho(ref="beleza") + "<main>" + cabeca("Beleza: em breve no Bora.",
        "Barbearias e salões da Guarda com marcação pela app. Estamos a preparar as primeiras casas.", "Beleza", "beleza", com_portas=False) + f'''
<section class="band"><div class="wrap duas">
  <div class="caixa"><h3>Tens uma barbearia ou um salão?</h3><p>Montamos a tua página com os serviços, os preços e o horário, e os clientes marcam pela app.</p><div class="contacto-acoes"><a class="btn btn-verde" href="ser-parceiro.html">Quero entrar</a></div></div>
  <div class="caixa"><h3>Enquanto isso</h3><p>Já podes pedir comida, mercado, farmácia, limpeza e favores.</p><div class="contacto-acoes"><a class="btn btn-linha" href="mais.html">Ver os serviços</a></div></div>
</div></section>
<span data-portas-fim></span>
</main>
''' + rodape("beleza")
    pagina("beleza.html", "Beleza na Guarda — em breve no Bora", "Barbearias e salões da Guarda com marcação pela app Bora: em breve.", corpo, "beleza")

# ---------------------------------------------------------------- legal (texto mantido)
def legal(nome, ref_git, titulo, migalha):
    src = subprocess.run(["git", "-C", str(RAIZ), "show", f"{ref_git}:{nome}"], capture_output=True, text=True).stdout
    m = re.search(r"<main[^>]*>([\s\S]*?)</main>", src)
    txt = m.group(1)
    txt = re.sub(r'\sclass="[^"]*"', "", txt)
    txt = re.sub(r"<h1>[\s\S]*?</h1>", "", txt, count=1)
    txt = re.sub(r"</?(section|div)[^>]*>", "", txt)
    corpo = cabecalho(ref=nome.replace(".html", "")) + "<main>" + cabeca(titulo, "Texto legal do Bora.", migalha, nome, com_portas=False) + f'''
<section class="band"><div class="wrap legal">{txt}</div></section>
<span data-portas-fim></span>
</main>
''' + rodape(nome.replace(".html", ""))
    pagina(nome, f"{titulo} — Bora", f"{titulo} do Bora App, Guarda.", corpo, nome)

def erro404():
    corpo = cabecalho(solido=True, ref="404") + f'''<main><section class="cabeca" data-marco-topo><div class="wrap"><h1>Esta página não existe.</h1><p>Mas a Guarda inteira está a um toque.</p>{portas("404", attr=" data-portas-topo")}<p style="margin-top:20px"><a href="index.html" style="color:#fff">← Voltar ao início</a></p></div></section></main>''' + rodape("404")
    pagina("404.html", "Página não encontrada — Bora", "Esta página não existe.", corpo, "404")

def viagens():
    doc = '<!DOCTYPE html><html lang="pt-PT"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=/"><link rel="canonical" href="https://boraguarda.com/"><title>Bora</title></head><body><a href="/">Ir para o início do Bora</a></body></html>\n'
    (RAIZ / "viagens.html").write_text(doc, encoding="utf-8"); print("escrito viagens.html (encaminha)")

if __name__ == "__main__":
    REF_LEGAL = sys.argv[1] if len(sys.argv) > 1 else "origin/ai/2026-11-25-atendente-voz-site"
    inicio(); entregas(); mais(); festas(); parceiros(); ser_parceiro(); estafetas(); faq(); beleza()
    legal("termos.html", REF_LEGAL, "Termos e Condições", "Termos")
    legal("privacidade.html", REF_LEGAL, "Política de Privacidade", "Privacidade")
    erro404(); viagens()
