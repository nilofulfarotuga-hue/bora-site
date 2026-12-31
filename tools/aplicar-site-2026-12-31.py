#!/usr/bin/env python3
"""Site do Bora, 31/12/2026: página inicial nova, lojas e parceiros com logótipos, e sem valores de taxas.
Uso: python aplicar-site-2026-12-31.py <pasta do site>   (pode correr mais de uma vez)
Copiar antes assets/p26/ para <pasta>/assets/p26/."""
import re,sys,json,pathlib,hashlib
R=pathlib.Path(sys.argv[1]);V='20261231b';erros=[];mudou=[]
def le(p):return (R/p).read_bytes().decode('utf8').replace('\r\n','\n')
def grava(p,t):
    if le(p)!=t:(R/p).write_bytes(t.encode('utf8'));mudou.append(p)
APP='https://app.boraguarda.com';L=APP+'/#/loja/'
P='assets/p26/'
PARC=[('boom','boom-burger-guarda','Boom! Burger','Hambúrgueres artesanais','#2B2A29'),
('mileu','churrasqueira-do-mileu-guarda','Churrasqueira do Mileu','Frango na brasa, a carvão','#FFFFFF'),
('jyosmi','jyosmi-sushi-guarda','Jyosmi Sushi','Sushi e cozinha japonesa','#0B0B0B'),
('ovos','ovos-frescos-guarda','Ovos Fulfaro','Ovos grandes, classe L','#FFFFFF'),
('goola','goola-acai-guarda','Goola Açaí','Açaí biológico, no La Vie','#F3E6F2'),
('se','farmacia-se-guarda','Farmácia da Sé','Farmácia e bem-estar','#FFFFFF'),
('sabores','sabores-brasil-guarda','Sabores do Brasil','Salgados e doces para festas','#E1D0B6'),
('teixeira','farmacia-teixeira-guarda','Farmácia Teixeira','Farmácia e bem-estar','#FFFFFF')]
OUTRAS=[('Supermercados','supermercados',[('continente','Continente'),('auchan','Auchan'),('pingodoce','Pingo Doce'),('intermarche','Intermarché'),('mercadona','Mercadona')]),
('Restaurantes','restaurantes',[('mcdonalds',"McDonald's"),('burgerking','Burger King'),('kfc','KFC'),('fuku-sushi','Fuku Sushi'),('donerkebab','Doner Kebab &amp; Pizza'),('pordosol','Pôr do Sol'),('pizzaria-central','Pizzaria Central'),('tiagos-pizza',"Tiago's Pizza"),('leonidas','Leonidas Chocolates')]),
('Lojas','lojas',[('worten','Worten'),('leroy-merlin','Leroy Merlin'),('zippy','Zippy'),('kiwoko','Kiwoko'),('naturhouse','Natur House')]),
('Farmácia e bem-estar','farmacia',[('wells','Wells')])]
def rua():
    return '<div class="rua">'+''.join(f'<a class="montra" style="--b:{c}" href="{L}{i}"><span class="placa"><img src="{P}l-{k}.webp" alt="Logótipo {n}" loading="lazy"></span><span class="foto"><img src="{P}f-{k}.webp" alt="" width="720" height="540" loading="lazy"><b>{n}<small>{d}</small></b></span></a>' for k,i,n,d,c in PARC)+'</div>'
def lista():
    return '<div class="lista-caixa"><div class="lista"><div class="t"><img src="assets/novo/bora-logo.webp" alt="Bora" width="520" height="290"><p>Lista de compras</p></div>'+''.join(f'<h3>{g}</h3><p>'+' '.join(f'<a href="{L}{i}-guarda">{n}</a>' for i,n in ls)+'</p>' for g,_,ls in OUTRAS)+'</div></div>'
NAO='Estas lojas não são parceiras do Bora. Somos um serviço independente: compramos por ti e entregamos. O preço que pagas é o que vês na app do Bora, e pode ser diferente do da prateleira.'
def vamos(h='h2'):
    return f'''<section class="band granito" id="outras-lojas" aria-labelledby="t-outras"><div class="wrap vamos"><div>
<h2 id="t-outras">Queres de outra loja? Vamos lá por ti.</h2>
<p class="lead">Escolhes na app o que queres do supermercado, do restaurante ou da loja. Um estafeta do Bora faz a compra e leva-ta a casa.</p>
<ol><li><b>Escolhes na app</b><span>Vês os produtos e enches o carrinho.</span></li><li><b>O estafeta vai à loja</b><span>Compra por ti. Se faltar alguma coisa, ficas a saber.</span></li><li><b>Recebes à porta</b><span>Acompanhas o caminho no mapa.</span></li></ol>
<p class="nota">{NAO}</p></div>{lista()}</div></section>'''
DL='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v11m0 0 4.5-4.5M12 15l-4.5-4.5M5 20h14"/></svg>'
def portas(de):
    return f'<div class="portas"><div class="porta"><a class="btn btn-laranja" href="https://boraguarda.com/baixar?de={de}">Descarregar a app</a><small>iPhone e Android</small></div><div class="porta"><a class="btn btn-claro" href="{APP}">Pedir pelo site</a><small>Sem instalar nada</small></div></div>'
def css(t,js=False):
    t=re.sub(r'<link rel="stylesheet" href="(?:\.\./)?assets/p26/p26\.css[^>]*>\n?','',t)
    t=re.sub(r'(<link rel="stylesheet" href="(?:\.\./|/)?)assets/novo/bora\.css[^"]*">',lambda m:m[0]+'\n'+m[1]+f'assets/p26/p26.css?v={V}">',t,count=1)
    if js and 'p26.js' not in t:t=t.replace('</body>',f'<script src="assets/p26/p26.js?v={V}"></script>\n</body>')
    return t
def um(t,pat,novo,onde,f=re.S):
    r,n=re.subn(pat,lambda m:novo,t,count=1,flags=f)
    if n!=1:erros.append(f'{onde}: não achei {pat[:60]}')
    return r

# ---------- página inicial ----------
t=le('index.html')
if 'class="noite"' not in t:
    demo=re.search(r'<div class="demo e-demo".*?</div>\n    </div>\n  </div>\n</section>',t,re.S)
    if not demo: demo=re.search(r'<div class="demo e-demo".*?(?=\n  </div>\n</section>)',t,re.S);d=demo[0]
    else: d=demo[0][:-len('\n  </div>\n</section>')]
    amigo=re.search(r'<section class="band amigo-banda".*?</section>',t,re.S)[0]
    amigo=re.sub(r'<p class="nota">Exemplo de conversa.*?</p>','<p class="nota">Exemplo de conversa. Na app, o Amigo responde com o que está aberto na hora.</p>',amigo)
    baixar=re.search(r'<section class="band" id="download".*?</section>',t,re.S)[0]
    baixar=re.sub(r'<div class="lojas-app">.*?</div>',f'<div class="selos"><a href="https://apps.apple.com/pt/app/bora-entregas-e-servicos/id6809954739"><img src="{P}app-store.svg" alt="Descarregar na App Store" height="48"></a><a href="https://play.google.com/store/apps/details?id=pt.boraapp.bora"><img src="{P}google-play.png" alt="Disponível no Google Play" width="430" height="128"></a></div>',baixar,flags=re.S)
    trab=re.search(r'<section class="band" aria-labelledby="t-trab".*?</section>',t,re.S)[0]
    main=f'''<main id="inicio">
<section class="noite" aria-labelledby="titulo">
  <div class="filme"><video id="vd" data-g="{P}filme-g.mp4" data-p="{P}filme-p.mp4" muted loop playsinline preload="none" aria-label="Filme do Bora: uma noite fria na Guarda e o jantar que chega a casa"></video><img class="plano" id="pl" data-src="{P}filme.webp" alt=""></div>
  <div class="wrap"><div class="texto">
    <h1 id="titulo"><span>Tu ficas.</span><span class="vai">O Bora vai.</span></h1>
    <p class="sub">Jantar, compras e farmácia à tua porta, e a casa tratada por gente da Guarda. Tudo numa app só.</p>
    <div data-marco-topo data-portas-topo>{portas('site-heroi')}</div>
    <p class="bemvindo">Primeiro pedido? O código <b>BEMVINDO</b> <span class="j">dá-te 5 €</span> em tokens.</p>
  </div></div>
  <div class="comandos"><button class="cmd" id="verFilme">Ver o filme com som</button><button class="cmd pausa" id="vp" aria-label="Pôr o filme a andar"><svg class="i-toca" viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.5v15l12.5-7.5z"/></svg><svg class="i-pausa" viewBox="0 0 24 24" fill="currentColor"><path d="M6 4.5h4v15H6zM14 4.5h4v15h-4z"/></svg></button></div>
</section>
<dialog class="cinema" id="cinema" aria-label="Filme do Bora"><button class="cmd">Fechar</button><video data-src="{P}hoje-nao-saio.mp4" controls playsinline preload="none"></video></dialog>

<section class="band" id="lojas" aria-labelledby="t-lojas" style="padding-bottom:0">
  <div class="wrap cab rua-cab" style="margin-bottom:0"><div><h2 id="t-lojas">As casas da Guarda no Bora.</h2><p class="lead">Os nossos parceiros. A casa prepara, o estafeta leva. Toca na montra e entras na loja.</p></div><a class="btn btn-linha" href="entregas.html">Ver todas as lojas</a></div>
  {rua()}
</section>

{vamos()}

<section class="band prova" aria-labelledby="t-app"><img src="assets/novo/guarda.webp" alt="" loading="lazy"><div class="wrap"><div>
  <h2 id="t-app">Experimenta aqui mesmo.</h2>
  <p class="lead">Toca num pedido e vê como corre, da loja até à tua porta.</p>
  <dl><dt>Pagas como quiseres</dt><dd>Cartão, MB Way ou dinheiro à porta.</dd><dt>Vês o estafeta no mapa</dt><dd>Sabes onde vai o pedido, sem ligar a ninguém.</dd><dt>Ganhas a cada pedido</dt><dd>Os tokens descontam nos pedidos seguintes.</dd></dl>
</div>
{d.replace('demo e-demo','demo')}
</div></section>

<section class="band" aria-labelledby="t-coz"><div class="wrap">
  <h2 id="t-coz" style="margin-bottom:clamp(24px,3.4vw,40px)">Da cozinha deles para a tua mesa.</h2>
  <div class="cozinhas">
    <a class="coz" href="{L}boom-burger-guarda"><video data-src="assets/novo/boom-na-chapa.mp4" poster="assets/novo/boom-na-chapa-poster.jpg" muted loop playsinline preload="none"></video><div><h3>Hambúrgueres da Boom.</h3><p>Feitos na hora, com batata frita artesanal.</p><em>Pedir à Boom</em></div></a>
    <a class="coz" href="{L}churrasqueira-do-mileu-guarda"><video data-src="{P}v-mileu.mp4" poster="{P}v-mileu.jpg" muted loop playsinline preload="none"></video><div><h3>Frango na brasa do Mileu.</h3><p>A carvão, na Póvoa do Mileu.</p><em>Pedir ao Mileu</em></div></a>
  </div>
</div></section>

<section class="band granito" id="servicos" aria-labelledby="t-serv"><div class="wrap">
  <div class="cab"><div><h2 id="t-serv">A casa e o carro também.</h2><p class="lead">Profissionais da Guarda, marcados na app. Vês o preço antes de confirmar.</p></div><a class="btn btn-linha" href="mais.html">Ver todos os serviços</a></div>
  <div class="fazer">
    <a class="faz" style="--b:#D9EFFB" href="mais.html#limpeza"><img src="assets/novo/cat-limpeza.webp" alt="" width="200" height="200" loading="lazy"><h3>Limpeza da casa</h3><p>Escolhes o dia e a hora. Voltas e está tudo no sítio.</p><em>Marcar limpeza</em></a>
    <a class="faz" style="--b:#FBE3D0" href="mais.html#casa"><img src="assets/novo/cat-casa.webp" alt="" width="200" height="200" loading="lazy"><h3>Casa e manutenção</h3><p>Montar o móvel, pendurar a TV, trocar a torneira.</p><em>Pedir ajuda</em></a>
    <a class="faz" style="--b:#D5DEF6" href="mais.html#lavagem"><img src="assets/novo/cat-lavagem_auto.webp" alt="" width="200" height="200" loading="lazy"><h3>Lavagem do carro</h3><p>Vamos buscá-lo, lavamos e devolvemos-to limpo.</p><em>Marcar lavagem</em></a>
  </div>
  <div class="mais-coisas"><a href="mais.html#favores"><img src="assets/novo/cat-favores.webp" alt="" width="200" height="200" loading="lazy">Favores e recados</a><a href="festas.html"><img src="assets/novo/cat-festas.webp" alt="" width="200" height="200" loading="lazy">Festas por encomenda</a><a href="mais.html"><img src="assets/novo/cat-encomenda.webp" alt="" width="200" height="200" loading="lazy">Enviar encomenda</a><a href="mais.html"><img src="assets/novo/cat-reservar_mesa.webp" alt="" width="200" height="200" loading="lazy">Reservar mesa</a></div>
</div></section>

{amigo}

{baixar}

{trab}
<div class="wrap" style="padding-bottom:40px"><p class="nota" id="procuras">Procuras <a href="entrega-comida-guarda.html">entrega de comida na Guarda</a>, <a href="supermercado-ao-domicilio-guarda.html">supermercado ao domicílio</a>, <a href="farmacia-ao-domicilio-guarda.html">farmácia ao domicílio</a>, <a href="limpeza-casa-guarda.html">limpeza da casa</a> ou <a href="reparacoes-casa-guarda.html">reparações em casa</a>?</p></div>
</main>'''
    t=um(t,r'<main id="inicio">.*?</main>',main,'index')
    t=re.sub(r'<link rel="preload" as="image" href="assets/novo/guarda.webp">\n?','',t)
    # dados do telemóvel e do Amigo: sem preços nem taxas
    m=re.search(r'(<script[^>]*id="dados-demo"[^>]*>)(.*?)(</script>)',t,re.S);D=json.loads(m[2])
    for k,c in D['cenarios'].items():
        c['itens']=[[n,0] for n,_ in c['itens']]
        if 'ntrega' in c['linha']:c['linha']=''
    F=D['fichas'];F['i-lojas'].update(txt='Worten, Zippy, Leroy Merlin, Kiwoko e Natur House. Um estafeta vai lá e compra por ti.',preco='Vês o preço na app antes de confirmar')
    F['i-favores']['preco']=F['i-festas']['preco']=F['i-lavagem']['preco']='Vês o preço na app antes de confirmar'
    A=D['amigo'];A['hamburguer']['r']=['Na Boom! Burger, aqui na Guarda, há o Clássico, o Bombástico e o Serra da Estrela.','Queres que ponha um no carrinho?']
    A['receita']['r'][1]='Abro-te o pedido? Vês o preço antes de confirmar.'
    A['limpeza']['r'][1]='Dizes-me o tamanho da casa e vês logo o preço. Ajudo-te a marcar?'
    t=t[:m.start()]+m[1]+json.dumps(D,ensure_ascii=False).replace('</','<\\/')+m[3]+t[m.end():]
    t=re.sub(r'inicio\.js\?v=\d+\w*',f'inicio.js?v={V}',t)
t=t.replace('numa app só. 28 lojas, mais de 60 mil produtos e entrega desde 2,50 €.','numa app só. Os parceiros da cidade e mais 20 lojas onde vamos por ti.')
grava('index.html',css(t,True))
# telemóvel de exemplo sem preços
j=le('assets/novo/inicio.js')
j=j.replace('s.textContent = euro(p);',"s.textContent = p ? euro(p) : '';").replace("`${k + 1} ${k ? 'artigos' : 'artigo'} · ${euro(soma)}`","`${k + 1} ${k ? 'artigos' : 'artigo'}${soma ? ' · ' + euro(soma) : ''}`")
if "p ? euro(p)" not in j or "soma ?" not in j:erros.append('inicio.js')
grava('assets/novo/inicio.js',j)

# ---------- lojas ----------
t=le('entregas.html')
if 'class="rua"' not in t:
    g=''.join(f'<section id="{a}"><h3><img src="assets/novo/cat-{ic}.webp" alt="" width="200" height="200">{n}</h3>'+''.join(f'<a href="{L}{i}-guarda">{x}<em>Pedir</em></a>' for i,x in ls)+'</section>' for (n,a,ls),ic in zip(OUTRAS,('supermercados','restaurantes','lojas','farmacia')))
    novo=f'''<section class="band" style="padding-bottom:0" aria-labelledby="t-parc"><div class="wrap rua-cab"><h2 id="t-parc">Parceiros do Bora.</h2><p class="lead" style="margin-top:12px">A casa prepara o teu pedido e um estafeta leva-o.</p></div>{rua()}</section>
<section class="band" aria-labelledby="t-outras"><div class="wrap"><div class="cab"><div><h2 id="t-outras">Lojas onde vamos por ti.</h2><p class="lead">Escolhes na app, o estafeta vai à loja, compra e leva-te a casa.</p></div></div><div class="outras">{g}</div><p class="nota" style="margin-top:28px;max-width:70ch;font-size:15px">{NAO}</p></div></section>
<section class="band granito"><div class="wrap"><h2 style="margin-bottom:18px">Quanto custa a entrega?</h2><p class="lead">Depende da loja e da distância, e há lojas com entrega grátis. A app mostra-te a conta toda antes de confirmares. Entregamos na Guarda, até 15 km do centro.</p></div></section>
'''
    t=um(t,r'<section class="band"><div class="wrap"><div class="grupo" id="restaurantes">.*?(?=<section class="band"><div class="wrap"><p class="nota" id="procuras">)',novo,'entregas')
    t=t.replace('28 lojas e mais de 60 mil produtos com o preço à vista. Tocas numa loja e abre-se na app, pronta para pedir.','Os parceiros da cidade e as lojas onde vamos por ti. Tocas numa e abre-se na app, pronta para pedir.')
grava('entregas.html',css(t))

# ---------- parceiros ----------
t=le('parceiros.html')
if 'class="rua"' not in t:
    t=um(t,r'<section class="band"><div class="wrap"><div class="lojas">.*?(?=<div class="contacto-acoes")',f'<section style="line-height:inherit">{rua()}</section>\n<section class="band"><div class="wrap">','parceiros')
grava('parceiros.html',css(t))

# ---------- taxas fora de todas as páginas ----------
CUSTA='Depende da loja e da distância, e há lojas com entrega grátis. A app mostra-te a conta toda antes de confirmares.'
ENC='It depends on the store and the distance, and some stores deliver free. The app shows you the full price before you confirm.'
SUB=[
(r'2,50 € até 4 km\. Dos 4 aos 7 km, mais 0,50 € por cada km acima dos 4\. Acima de 7 km, mais 1 € por cada km acima dos 4 \(8 km ficam em 6,50 €\)\.(?: O valor exato aparece na app antes de confirmares o pedido\.| Vês sempre o valor exato antes de confirmares\.| A taxa de serviço e os sacos aparecem na conta antes de confirmares\.)?',CUSTA),
(r'<li>2,50 € até 4 km\.</li><li>Dos 4 aos 7 km, mais 0,50 € por cada km acima dos 4\.</li><li>Acima de 7 km, mais 1 € por cada km acima dos 4 \(8 km ficam em 6,50 €\)\.</li><li>A taxa de serviço e o saco aparecem na conta antes de confirmares\.</li>','<li>Depende da loja e da distância.</li><li>Há lojas com entrega grátis.</li><li>A app mostra-te a conta toda antes de confirmares.</li>'),
(r'Sim, aparecem na conta antes de confirmares: 0,30 € por pedido de restaurante e 0,10 € por saco nos mercados\.','Depende da loja. Quando se paga saco, aparece na conta antes de confirmares.'),
(r'<li>Cada saco custa 0,10 €\.</li>',''),
(r' A entrega começa nos 2,50 €\.',''),
(r': entrega desde 2,50 €\.','.'),(r' Entrega desde 2,50 €\.',''),(r'; a entrega é à parte \(2,50 € até 4 km\)\.','.'),
(r'A conta mostra a entrega e as taxas antes de pagares\.','Vês a conta toda antes de pagares.'),
(r'€2\.50 up to 4 km\. From 4 to 7 km, €0\.50 per km beyond 4\. Above 7 km, €1 per km beyond 4 \(8 km is €6\.50\)\.(?: You always see the exact price before confirming\.)?',ENC),
(r'<li>€2\.50 up to 4 km\.</li><li>From 4 to 7 km, €0\.50 per km beyond 4\.</li><li>Above 7 km, €1 per km beyond 4 \(8 km is €6\.50\)\.</li>','<li>It depends on the store and the distance.</li><li>Some stores deliver free.</li>'),
(r' Delivery from €2\.50\.',''),(r'<li><b>€2\.50</b><span>delivery up to 4 km</span></li>','<li><b>15 km</b><span>delivery area around the city centre</span></li>'),
# favores: o valor muda com a distância e a pressa
(r'Normal 6 €; Expresso 10 €; Passar em tua casa primeiro \+2 €\.','Vês o preço na app antes de confirmares.'),
(r'Normal 6 € · Expresso 10 € · Passar em tua casa primeiro \+2 €','Vês o preço na app antes de confirmar'),
(r'Custa 6 € \(expresso 10 €\), e passar primeiro em tua casa custa mais 2 €\.','Vês o preço na app antes de confirmares.'),
(r'Normal €6 · Express €10 · Stop at your home first \+€2','See the price in the app before confirming'),
# lojas não parceiras, sempre com a mesma verdade curta
(r'(um estafeta do Bora )(?:compra|faz as compras) por ti e mostra-te o talão na app\. O Bora é um serviço de entrega independente (?:dessas marcas|das marcas que não são parceiras)\.','um estafeta do Bora vai lá, compra por ti e leva-te a casa. Somos um serviço independente dessas marcas, e o preço que pagas é o que vês na app do Bora.'),
]
pags=sorted(p.relative_to(R).as_posix() for p in R.rglob('*.html') if not any(x in p.parts for x in('sites-parceiros','backup-2026-07-19','provas','node_modules','components-premio','docs','tools','referencias','propostas','marketing','.git')))
for p in pags:
    t=le(p)
    for a,b in SUB:t=re.sub(a,b,t)
    # farmácia: receita por Favor, sem valores
    t=re.sub(r'(Pedes um Favor na app): (?:<b>)?6 €(?:</b>)? normal ou (?:<b>)?10 €(?:</b>)? expresso\.',r'\1 e vês o preço antes de confirmares.',t)
    t=t.replace('um estafeta trata do recado por 6 €.','um estafeta trata do recado.')
    t=re.sub(r'(?:<li>)?Se o estafeta tiver de passar primeiro em tua casa, são mais 2 €\.(?:</li>)?','',t)
    t=re.sub(r'Custa 6 €, ou 10 € em expresso, mais o valor dos medicamentos\.','Vês o preço na app antes de confirmares, e os medicamentos pagam-se à parte.',t)
    # ícone oficial do Livro de Reclamações no rodapé
    pre='../' if '/' in p else ''
    if 'class="lre"' not in t and '</footer>' in t:
        t=re.sub(r'<li><a href="https://www\.livroreclamacoes\.pt[^"]*"[^>]*>Livro de Reclamações</a></li>',f'<li><a class="lre" href="https://www.livroreclamacoes.pt/inicio" target="_blank" rel="noopener"><img src="{pre}assets/img/livro-reclamacoes.png" alt="Livro de Reclamações Eletrónico" width="140" height="58" loading="lazy"></a></li>',t)
        t=css(t)
    grava(p,t)
if (R/'llms.txt').exists():
    t=le('llms.txt')
    t=re.sub(r'- Entrega: 2,50 €.*?antes de confirmar o pedido\n','- Entrega: depende da loja e da distância, e há lojas com entrega grátis\n- A app mostra a conta toda antes de confirmar o pedido\n',t,flags=re.S)
    t=re.sub(r'- Favores \(recados\): normal 6 €, expresso 10 €\n','- Favores (recados): o preço aparece na app antes de confirmar\n',t)
    t=t.replace('lista de lojas e custo da entrega','lista de lojas parceiras e das outras lojas')
    t=t.replace('Nas restantes, um estafeta do Bora compra pelo cliente.','As restantes não são parceiras: o cliente escolhe na app e um estafeta do Bora vai à loja, compra e entrega.')
    grava('llms.txt',t)

# ---------- prova ----------
mau=re.compile(r'2,50 €|6,50 €\)|0,50 €|0,30 € por|€2\.50 (?:up|deliv)|€0\.50|desde 2,50|[Tt]axa de serviço|mais 2 €|[Cc]usta 6 €|[Nn]ormal 6 €|por 6 €')
for p in pags+['llms.txt']:
    if not(R/p).exists() or p.startswith(('loja/','termos','regras-checkin','ajuda/cancelamentos','provas')) :continue
    for m in mau.finditer(le(p)):
        s=le(p)[max(0,m.start()-60):m.end()+40]
        if '52,50' in s and m[0]=='2,50 €':continue
        erros.append(f'{p}: {s!r}')
print('mudados',len(mudou),mudou);print('ERROS:',erros or 'nenhum');sys.exit(bool(erros))
