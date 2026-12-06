#!/usr/bin/env python3
"""Testes do bloco B40. Corre depois de gerar_b40.py:

    python tools/site-novo/testar_b40.py

1. Página de uma loja de exemplo (dados fixos): o menu e os preços certos, no HTML e no JSON-LD.
2. Páginas reais: cada loja/<slug>.html tem exatamente o menu de dados/lojas-menu.json.
3. Ligações internas: todas as páginas a partir do início e do sitemap abrem (nenhum ficheiro em falta).
4. HTTP 200 das páginas novas num servidor local.
5. Fiscal de segurança: nenhuma chave secreta, nenhum e-mail ou telefone que não seja do Bora,
   nada do Guarda FC, nada de "só o Bora tem".
6. Morada: lojas sem montra (festas ou na lista de exclusão) não publicam morada, GPS nem mapa.
7. Deploy: `bash -n deploy-cloudflare.sh` passa e a cópia do _redirects/_headers (com CRLF)
   sai com as linhas todas, sem \r e com as regras ativas.
Sai com código 1 se alguma coisa falhar.
"""
import base64
import functools
import subprocess
import tempfile
import html
import http.server
import json
import re
import sys
import threading
import urllib.parse
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(AQUI))
import gerar_b40 as B  # noqa: E402

FALHAS = []


def ok(cond, msg):
    print(("  ok    " if cond else "  FALHA ") + msg)
    if not cond:
        FALHAS.append(msg)


def lds(doc):
    return [json.loads(m) for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', doc, re.S)]


def itens_ld(obj):
    """(secção, nome, preço) de um Restaurant/Menu ou de um Store/OfferCatalog."""
    out = []
    if "hasMenu" in obj:
        for s in obj["hasMenu"]["hasMenuSection"]:
            for it in s["hasMenuItem"]:
                out.append((s["name"], it["name"], it["offers"]["price"]))
    for s in obj.get("hasOfferCatalog", {}).get("itemListElement", []):
        for it in s["itemListElement"]:
            out.append((s["name"], it["itemOffered"]["name"], it["price"]))
    return out


# ───────────────────────── 1. loja de exemplo ─────────────────────────

def teste_exemplo():
    print("1. Loja de exemplo")
    loja = {"id": "exemplo-guarda", "name": "Casa Exemplo", "slug": "casa-exemplo", "category": "restaurant",
            "cuisine_type": "Hambúrgueres", "address": "Rua Exemplo 1, 6300-000 Guarda", "lat": 40.53, "lng": -7.26,
            "about_text": "Casa de exemplo para o teste.",
            "business_hours": {"mon": {"open": "12:00", "close": "23:00", "closed": False},
                               "sun": {"open": "00:00", "close": "00:00", "closed": True}},
            "seccoes": [{"nome": "Hambúrgueres", "itens": [
                {"name": "Clássico", "description": "Pão, carne & queijo", "price": 11.55},
                {"name": "Bombástico", "description": "", "price": 13.65}]},
                {"nome": "Bebidas", "itens": [{"name": "Água 50 cl", "description": "", "price": 1.2}]}]}
    escrito = {}
    original = B.escrever
    B.escrever = lambda nome, doc: escrito.__setitem__(nome, doc)
    try:
        B.pagina_loja(loja, "2026-12-06")
    finally:
        B.escrever = original
    doc = escrito.get("loja/casa-exemplo.html", "")
    ok(bool(doc), "a página loja/casa-exemplo.html foi gerada")
    for nome, preco in (("Clássico", "11,55 €"), ("Bombástico", "13,65 €"), ("Água 50 cl", "1,20 €")):
        ok(re.search(re.escape(html.escape(nome)) + r"</b>.*?<span>" + re.escape(preco), doc, re.S) is not None,
           f"HTML: {nome} com {preco}")
    ok("Pão, carne &amp; queijo" in doc, "HTML: a descrição vai escapada")
    ok('<base href="/">' in doc.split("<link")[0], "o <base href=\"/\"> vem antes dos ficheiros")
    ok('<link rel="canonical" href="https://boraguarda.com/loja/casa-exemplo">' in doc, "canonical certo")
    obj = [o for o in lds(doc) if o.get("@type") == "Restaurant"]
    ok(len(obj) == 1, "JSON-LD Restaurant presente e válido")
    if obj:
        o = obj[0]
        ok(itens_ld(o) == [("Hambúrgueres", "Clássico", "11.55"), ("Hambúrgueres", "Bombástico", "13.65"),
                           ("Bebidas", "Água 50 cl", "1.20")], "JSON-LD: secções, nomes e preços certos")
        ok(o["hasMenu"]["hasMenuSection"][0]["hasMenuItem"][0]["offers"]["priceCurrency"] == "EUR", "JSON-LD: moeda EUR")
        ok(len(o.get("openingHoursSpecification", [])) == 1, "JSON-LD: horário só com os dias abertos")
        ok(o["address"]["addressLocality"] == "Guarda", "JSON-LD: morada na Guarda")


# ───────────────────────── 2. páginas reais ─────────────────────────

def teste_reais():
    print("2. Páginas reais das lojas")
    f = RAIZ / "dados" / "lojas-menu.json"
    ok(f.exists(), "dados/lojas-menu.json existe")
    if not f.exists():
        return
    dados = json.loads(f.read_text(encoding="utf-8"))
    ok(len(dados["lojas"]) > 0, "%d lojas nos dados" % len(dados["lojas"]))
    for l in dados["lojas"]:
        p = RAIZ / "loja" / (l["slug"] + ".html")
        ok(p.exists(), f"loja/{l['slug']}.html existe")
        if not p.exists():
            continue
        doc = p.read_text(encoding="utf-8")
        esperado = [(s["nome"], it["name"], "%.2f" % it["price"]) for s in l["seccoes"] for it in s["itens"]]
        achado = [x for o in lds(doc) for x in itens_ld(o)]
        ok(achado == esperado, f"{l['name']}: JSON-LD com os {len(esperado)} artigos e preços da base")
        n_html = len(re.findall(r'<div><p><b>', doc))
        ok(n_html == len(esperado), f"{l['name']}: HTML com {n_html} artigos")
        ok(B.e_teste(l) is False, f"{l['name']}: não é loja de teste")
        ok(f"loja/{l['slug']}.html" in (RAIZ / "parceiros.html").read_text(encoding="utf-8"),
           f"{l['name']}: ligada a partir de parceiros.html")


# ───────────────────────── 3. ligações internas ─────────────────────────

def alvo_ficheiro(url_path):
    p = urllib.parse.unquote(url_path.split("#")[0].split("?")[0]).lstrip("/")
    cand = [RAIZ / p] if p else [RAIZ / "index.html"]
    if p and not p.endswith(".html"):
        cand += [RAIZ / (p.rstrip("/") + ".html"), RAIZ / p / "index.html"]
    for c in cand:
        if c.is_file():
            return c
    return None


def teste_links():
    print("3. Ligações internas")
    inicio = ["index.html"]
    sm = (RAIZ / "sitemap.xml").read_text(encoding="utf-8")
    for loc in re.findall(r"<loc>https://boraguarda\.com/(.*?)</loc>", sm):
        ok(alvo_ficheiro(loc) is not None, f"sitemap: /{loc} tem ficheiro")
        inicio.append(loc)
    vistos, por_ver, partidos = set(), list(inicio), []
    while por_ver:
        cam = por_ver.pop()
        f = alvo_ficheiro(cam)
        if f is None or f in vistos or f.suffix != ".html":
            continue
        vistos.add(f)
        doc = f.read_text(encoding="utf-8")
        rel = f.relative_to(RAIZ).as_posix()
        base = "/" if '<base href="/">' in doc else "/" + rel
        for h in re.findall(r'(?:href|src)="([^"]+)"', doc):
            h = html.unescape(h)
            if h.startswith(("http:", "https:", "mailto:", "tel:", "data:", "#", "javascript:")):
                continue
            destino = urllib.parse.urljoin("https://x" + base, h)[len("https://x"):]
            if alvo_ficheiro(destino) is None:
                partidos.append((rel, h))
            elif destino.split("#")[0].split("?")[0].endswith((".html", "/")) or destino == "":
                por_ver.append(destino)
    ok(len(vistos) >= 30, "%d páginas percorridas" % len(vistos))
    for rel, h in sorted(set(partidos)):
        print("        partido:", rel, "->", h)
    ok(not partidos, "nenhuma ligação interna partida")


# ───────────────────────── 4. HTTP 200 ─────────────────────────

NOVAS = ["index.html", "parceiros.html", "bora-mais.html", "anunciar.html", "trabalhar.html", "ajuda/index.html",
         "en/index.html", "en/stores.html", "en/help.html", "assets/novo/b40.css"]


def teste_http():
    print("4. HTTP 200 num servidor local")
    dados = json.loads((RAIZ / "dados" / "lojas-menu.json").read_text(encoding="utf-8"))
    paginas = NOVAS + [f"ajuda/{a[0]}.html" for a in B.ARTIGOS] + [f"loja/{l['slug']}.html" for l in dados["lojas"]]
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(RAIZ))
    http.server.SimpleHTTPRequestHandler.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    porta = srv.server_address[1]
    try:
        for p in paginas:
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{porta}/{p}", timeout=20) as r:
                    r.read()
                    estado = r.status
            except Exception as ex:
                estado = getattr(ex, "code", 0)
            ok(estado == 200, f"GET /{p} -> {estado}")
    finally:
        srv.shutdown()


# ───────────────────────── 5. fiscal de segurança ─────────────────────────

EMAILS_OK = {"suporte@boraguarda.com", "boraappbora@gmail.com"}
TELEFONES_OK = {"351937501673", "937501673"}


def papel_jwt(tok):
    try:
        meio = tok.split(".")[1]
        return json.loads(base64.urlsafe_b64decode(meio + "=" * (-len(meio) % 4))).get("role")
    except Exception:
        return "?"


def teste_fiscal():
    print("5. Fiscal de segurança")
    dados = json.loads((RAIZ / "dados" / "lojas-menu.json").read_text(encoding="utf-8"))
    # as páginas de loja geradas por este bloco (as antigas, de antes do site novo, ficam de fora)
    ficheiros = [RAIZ / "loja" / (l["slug"] + ".html") for l in dados["lojas"]]
    ficheiros += [p for pat in ("ajuda/*.html", "en/*.html") for p in RAIZ.glob(pat)]
    ficheiros += [RAIZ / n for n in ("bora-mais.html", "anunciar.html", "trabalhar.html", "parceiros.html",
                                     "index.html", "sitemap.xml", "dados/lojas-menu.json")]
    ficheiros += [AQUI / "gerar_b40.py", AQUI / "testar_b40.py", AQUI / "gerar.py",
                  RAIZ / ".github" / "workflows" / "lojas-diario.yml", RAIZ / "deploy-cloudflare.sh"]
    proibido = re.compile(r"service_role|sk_live_|sk_test_|sb_secret_|rk_live_|whsec_|ghp_[A-Za-z0-9]{20}|"
                          r"github_pat_|AKIA[0-9A-Z]{16}|BEGIN (?:RSA )?PRIVATE KEY", re.I)
    texto_mau = re.compile(r"só o bora tem|so o bora tem|guarda fc|guarda futebol", re.I)
    for f in ficheiros:
        if not f.exists():
            continue
        s = f.read_text(encoding="utf-8")
        rel = f.relative_to(RAIZ).as_posix()
        meu = f.name in ("testar_b40.py", "gerar_b40.py")  # os próprios padrões vivem aqui
        m = proibido.search(s)
        ok(meu or m is None, f"{rel}: sem chaves secretas" + (f" (achado {m.group(0)!r})" if m and not meu else ""))
        jwts = re.findall(r"eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]+", s)
        maus = [j[:20] for j in jwts if papel_jwt(j) != "anon"]
        ok(not maus, f"{rel}: nenhum token que não seja anon")
        if f.suffix in (".html", ".json"):
            emails = set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}", s)) - EMAILS_OK
            emails = {x for x in emails if not x.endswith((".webp", ".png", ".jpg"))}
            ok(not emails, f"{rel}: só e-mails do Bora" + (f" (achado {sorted(emails)})" if emails else ""))
            fones = {re.sub(r"\D", "", x) for x in re.findall(r"(?<![%\w-])(?:\+351[\s-]?)?9[1236]\d[\s-]?\d{3}[\s-]?\d{3}\b|(?<![%\w-])2\d{2}[\s-]?\d{3}[\s-]?\d{3}\b", s)}
            fones -= TELEFONES_OK
            ok(not fones, f"{rel}: só o telefone do Bora" + (f" (achado {sorted(fones)})" if fones else ""))
            ok(texto_mau.search(s) is None, f"{rel}: sem 'só o Bora tem' nem Guarda FC")


# ───────────────────────── 6. morada privada ─────────────────────────

def teste_morada():
    print("6. Morada de lojas sem montra")
    loja = {"id": "festas-exemplo", "name": "Festas Exemplo", "slug": "festas-exemplo", "category": "festas",
            "address": "Rua Privada 9, 2, 6300-000 Guarda", "lat": 40.5, "lng": -7.2,
            "seccoes": [{"nome": "Salgados", "itens": [{"name": "Coxinha", "description": "", "price": 0.8}]}]}
    escrito = {}
    original = B.escrever
    B.escrever = lambda nome, doc: escrito.__setitem__(nome, doc)
    try:
        B.pagina_loja(B.tirar_morada_privada(dict(loja)), "2026-12-06")
    finally:
        B.escrever = original
    doc = escrito.get("loja/festas-exemplo.html", "")
    ok(bool(doc), "a página de festas de exemplo foi gerada")
    ok("Rua Privada" not in doc and "Onde fica" not in doc and "google.com/maps" not in doc,
       "festas: sem morada nem mapa no HTML")
    ok(all("address" not in o and "geo" not in o for o in lds(doc)), "festas: sem address nem geo no JSON-LD")
    dados = json.loads((RAIZ / "dados" / "lojas-menu.json").read_text(encoding="utf-8"))
    for l in dados["lojas"]:
        if l.get("category") in B.SEM_MORADA_CATEGORIAS or str(l.get("id")) in B.SEM_MORADA_IDS:
            ok(not any(k in l for k in ("address", "lat", "lng")), f"{l['name']}: sem morada em dados/lojas-menu.json")
            p = RAIZ / "loja" / (l["slug"] + ".html")
            d = p.read_text(encoding="utf-8") if p.exists() else ""
            ok("Onde fica" not in d and all("address" not in o and "geo" not in o for o in lds(d)),
               f"{l['name']}: página sem morada nem GPS")


# ───────────────────────── 7. script de deploy ─────────────────────────

def teste_deploy():
    print("7. Script de deploy")
    script = RAIZ / "deploy-cloudflare.sh"
    r = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True)
    ok(r.returncode == 0, "bash -n deploy-cloudflare.sh" + (f" ({r.stderr.strip()})" if r.returncode else ""))
    linhas = [x for x in script.read_text(encoding="utf-8").splitlines()
              if re.match(r"\[ -f _(redirects|headers) \] && tr -d ", x)]
    ok(len(linhas) == 2, "o deploy copia _redirects e _headers com tr -d")
    for nome in ("_redirects", "_headers"):
        orig = (RAIZ / nome).read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / nome).write_bytes(orig.replace("\n", "\r\n").encode("utf-8"))  # como num checkout Windows
            (Path(t) / "stage").mkdir()
            cmd = "\n".join(linhas)
            subprocess.run(["bash", "-c", cmd], cwd=t, env={"STAGE": "stage", "PATH": "/usr/bin:/bin"}, check=False)
            f = Path(t) / "stage" / nome
            saida = f.read_text(encoding="utf-8") if f.exists() else ""
        ok(saida == orig, f"{nome}: cópia igual ao original, sem \\r ({len(saida.splitlines())} linhas)")
        ativas = [x for x in saida.splitlines() if x.strip() and not x.lstrip().startswith("#")]
        ok(len(ativas) >= 2, f"{nome}: {len(ativas)} regras ativas depois da cópia")
    red = (RAIZ / "_redirects").read_text(encoding="utf-8")
    ok("/viagens  /  301" in red and "/verificar/*  /verificar/  200" in red, "_redirects mantém /viagens e /verificar")


if __name__ == "__main__":
    teste_exemplo()
    teste_reais()
    teste_links()
    teste_http()
    teste_fiscal()
    teste_morada()
    teste_deploy()
    print()
    if FALHAS:
        print("%d FALHA(S)" % len(FALHAS))
        sys.exit(1)
    print("TUDO VERDE")
