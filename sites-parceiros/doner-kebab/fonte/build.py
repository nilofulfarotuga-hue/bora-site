# -*- coding: utf-8 -*-
import json,re,html,shutil
from PIL import Image
M=json.load(open('src/menu.json'))
for x in M:
    if x['id'].startswith('dk-menu-'):
        x['d']='Com batatas fritas e refrigerante 33 cl.' if 'batatas' in x['d'] else 'Com refrigerante 33 cl.'
EN={ # nome, descricao
'agua':('Water 0.5 L','0.5 L bottle.'),'coca-cola':('Coca-Cola 33 cl','33 cl can.'),'pepsi':('Pepsi 33 cl','33 cl can.'),'sprite':('Sprite 33 cl','33 cl can.'),
'doner-box-grande':('Large Doner Box','Extra kebab meat with fries.'),'doner-box-media':('Medium Doner Box','Kebab meat with fries, medium size.'),'doner-box-pequena':('Small Doner Box','Kebab meat with fries, small size.'),'doner-kebab-box':('Doner Kebab Box','The classic box: sliced kebab meat and fries.'),'falafel-box':('Falafel Box','Falafel with fries. Vegetarian.'),'nuggets-box':('Nuggets Box','Chicken nuggets with fries.'),
'batatas':('French Fries','A portion of fries.'),'extra-carne':('Extra Meat','Extra portion of kebab meat.'),'extra-falafel':('Extra Falafel','One extra falafel.'),'extra-queijo':('Extra Cheese','Extra portion of cheese.'),'pao':('Bread','Pita or lavash.'),
'crispy-burger':('Crispy Burger','Crispy breaded chicken burger with salad.'),'hamb-frango':('Chicken Burger','Chicken burger with lettuce, tomato and sauce.'),'hamb-vaca':('Beef Burger','Beef burger with salad and sauce.'),'hamb-prato':('Burger on a Plate','Burger without bun, with fries and salad.'),
'kapsalon-kejo':('Kapsalon Kejo','Kapsalon with plenty of melted cheese.'),'kapsalon-mada':('Kapsalon Mada','Fries, kebab meat, sauce and melted cheese, oven baked.'),'kapsalon-maxi':('Kapsalon Maxi','Kapsalon with extra cheese and meat, oven baked.'),'kapsalon-media':('Medium Maxi Kapsalon','Kapsalon, medium size.'),
'crispy-durum':('Crispy Chicken Durum','Crispy chicken strips wrapped with salad and sauce.'),'doner-kebab':('Doner Kebab','Pita bread filled with kebab meat, fresh salad and sauce.'),'durum-falafel':('Falafel Durum','Crispy chickpea falafel and vegetables in a wrap. Vegetarian.'),'durum-kebab':('Durum Kebab','Lavash wrap with kebab meat, fresh vegetables and sauce.'),'seekh-durum':('Seekh Kebab Durum','Wrap with well-spiced minced meat kebab and salad.'),
'menu-crispy-burger':('Crispy Burger Menu','With fries and a 33 cl soft drink.'),'menu-hamb-frango':('Chicken Burger Menu','With fries and a 33 cl soft drink.'),'menu-hamb-vaca':('Beef Burger Menu','With fries and a 33 cl soft drink.'),'menu-hamb-prato':('Burger on a Plate Menu','With a 33 cl soft drink.'),
'menu-crispy-durum':('Crispy Chicken Durum Menu','With fries and a 33 cl soft drink.'),'menu-doner-kebab':('Doner Kebab Menu','With fries and a 33 cl soft drink.'),'menu-durum-falafel':('Falafel Durum Menu','With fries and a 33 cl soft drink.'),'menu-durum-kebab':('Durum Kebab Menu','With fries and a 33 cl soft drink.'),'menu-seekh-durum':('Seekh Kebab Durum Menu','With fries and a 33 cl soft drink.'),
'menu-prato-asas':('Chicken Wings Plate Menu','With a 33 cl soft drink.'),'menu-prato-falafel':('Falafel Plate Menu','With a 33 cl soft drink.'),'menu-prato-karpsi':('Karpsi Plate Menu','With a 33 cl soft drink.'),'menu-prato-kebab':('Kebab Plate Menu','With a 33 cl soft drink.'),'menu-prato-nuggets':('Nuggets Plate Menu','With a 33 cl soft drink.'),'menu-salada-frango':('Chicken Salad Menu','With a 33 cl soft drink.'),
'molho-bbq':('Barbecue Sauce',''),'molho-alho':('Garlic Sauce',''),'molho-iogurte':('Yogurt Sauce','Mild, with herbs.'),'molho-picante':('Spicy Sauce','House sauce, slightly spicy.'),
'pizza-arbje':('Arbje Pizza','Tomato, mozzarella, kebab meat, onion, lettuce and yogurt sauce.'),'pizza-atum':('Tuna Pizza','Tomato, mozzarella, tuna, onion and basil.'),'pizza-bacon':('Bacon Pizza','Tomato, mozzarella and bacon.'),'pizza-cogumelos':('Mushroom Pizza','Tomato, mozzarella and mushrooms.'),'pizza-fiambre':('Ham Pizza','Tomato, mozzarella, ham, peppers and olives.'),'pizza-frango':('Chicken Pizza','Tomato, mozzarella, chicken, olives and onion.'),'pizza-kebab':('Kebab Pizza','Tomato, mozzarella, onion, lettuce, kebab meat and yogurt sauce.'),'pizza-pepperoni':('Pepperoni Pizza','Tomato, mozzarella and pepperoni.'),'pizza-salame':('Salami Pizza','Tomato, mozzarella and salami.'),'pizza-margherita':('Margherita Pizza','Tomato, mozzarella and oregano.'),'pizza-turca':('Turkish Pizza','Thin lahmacun-style dough with spiced minced meat.'),'pizza-vegetariana':('Vegetarian Pizza','Tomato, mozzarella, onion, peppers, aubergine and courgette.'),
'prato-asas':('Chicken Wings Plate','Golden chicken wings with fries and salad.'),'prato-falafel':('Falafel Plate','Falafel with fries and salad. Vegetarian.'),'prato-karpsi':('Karpsi Plate','House plate with fries and salad.'),'prato-kebab':('Kebab Plate','Kebab meat with fries and salad.'),'prato-nuggets':('Nuggets Plate','Chicken nuggets with fries and salad.'),'salada-frango':('Chicken Salad','Lettuce, tomato, sweetcorn and chicken.')}
SEC=[('kebabs','Kebabs e durum','Kebabs & durum',['Kebabs e Durum']),('menus','Menus com bebida','Menus with drink',['Menus Kebab e Durum','Menus Hambúrguer','Menus Pratos']),('pizzas','Pizzas','Pizzas',['Pizzas']),('kapsalon','Kapsalon','Kapsalon',['Kapsalon']),('boxes','Boxes','Boxes',['Boxes']),('hamburgueres','Hambúrgueres','Burgers',['Hambúrgueres']),('pratos','Pratos','Plates',['Pratos']),('extras','Bebidas, molhos e extras','Drinks, sauces & extras',['Bebidas','Molhos','Extras'])]
NOPIC={'prato-karpsi','menu-prato-karpsi','extra-carne','molho-picante','pao','extra-queijo','menu-prato-kebab','prato-kebab','agua','coca-cola','pepsi','sprite','molho-bbq','molho-alho','molho-iogurte','extra-falafel'}
e=html.escape
def T(pt,en,tag='span',cls=''):
    c=f' class="{cls}"' if cls else ''
    return f'<{tag}{c} data-en="{e(en,True)}">{e(pt)}</{tag}>'
def pr(v): return f'{float(v):.2f}'.replace('.',',')+'\u00a0€'
by={x['id'][3:]:x for x in M}
assert set(by)==set(EN),set(by)^set(EN)
def item(k):
    x=by[k];n,d=EN[k]
    pz=k.startswith('pizza-')
    price=pr(x['p'])
    if pz: price=f"{pr(x['p'])}<small>{pr(float(x['p'])+4)} <i data-en='32 cm'>32 cm</i></small>"
    im='' if k in NOPIC else f'<img src="assets/p/{k}.webp" alt="" width="96" height="96" loading="lazy">'
    dd=T(x['d'],d,'p') if d else ''
    return f'<li>{im}<div>{T(x["n"],n,"h4")}{dd}</div><b>{price}</b></li>'
menu='';tabs=''
for sid,pt,en,cats in SEC:
    ks=[x['id'][3:] for c in cats for x in M if x['c']==c]
    if sid in('kebabs','menus'):
        k0='doner-kebab' if sid=='kebabs' else 'menu-doner-kebab'; ks.remove(k0); ks.insert(0,k0)
    note=''
    if sid=='pizzas': note=T('O primeiro preço é o da pizza pequena, o segundo o da média (32 cm).','First price is the small pizza, second is the medium (32 cm).','p','note')
    if sid=='menus': note=T('Escolhes o refrigerante: Coca-Cola, Pepsi ou Sprite.','You choose the soft drink: Coca-Cola, Pepsi or Sprite.','p','note')
    tabs+=f'<a href="#{sid}" data-en="{e(en)}">{e(pt)}</a>'
    menu+=f'<section class="sec" id="{sid}">{T(pt,en,"h3")}{note}<ul>{"".join(map(item,ks))}</ul></section>'
fav=['doner-kebab','durum-kebab','kapsalon-maxi','pizza-kebab','doner-kebab-box','crispy-burger','seekh-durum']
APP='https://app.boraguarda.com/#/loja/donerkebab-guarda'
favs=''.join(f'<a class="fv" href="{APP}"><img src="assets/p/{k}.webp" alt="{e(by[k]["n"])}" width="560" height="560" loading="lazy"><span class="r">{T(by[k]["n"],EN[k][0],"strong")}<b>{pr(by[k]["p"])}</b></span></a>' for k in fav)
tot=len(M)
ld={"@context":"https://schema.org","@type":"Restaurant","name":"Doner Kebab & Pizza","servesCuisine":["Kebab","Pizza","Burgers"],"telephone":"+351920177542","address":{"@type":"PostalAddress","streetAddress":"Rua D. Miguel de Alarcão 43","postalCode":"6300-684","addressLocality":"Guarda","addressCountry":"PT"},"geo":{"@type":"GeoCoordinates","latitude":40.53744,"longitude":-7.26948},"openingHoursSpecification":{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],"opens":"11:15","closes":"23:00"}}
t=open('tpl.html').read().replace('{{FILME}}',open('filme.js').read())
for k,v in dict(MENU=menu,TABS=tabs,FAVS=favs,APP=APP,TOT=str(tot),LD=json.dumps(ld,ensure_ascii=False)).items(): t=t.replace('{{'+k+'}}',v)
t=re.sub(r'\[\[(\w+)(?:\.([\w-]+))?\|(.*?)\|\|(.*?)\]\]',lambda m:T(m[3],m[4],m[1],m[2] or ''),t)
assert '{{' not in t and '[[' not in t
open('site/index.html','w').write(t)
b=Image.open('/home/claude/bora-site/assets/img/bora_logo.png').convert('RGB').crop((60,100,1320,690)); b.thumbnail((420,420),Image.LANCZOS); b.save('site/assets/bora.png')
shutil.copy('src/lre.png','site/assets/livro-reclamacoes.png')
c=Image.open('src/capa.png').convert('RGB')
c.crop((0,38,2048,1113)).resize((1200,630),Image.LANCZOS).save('site/assets/og.jpg',quality=84)
i=Image.open('src/p/dk-doner-kebab.jpg').convert('RGB').crop((60,60,964,964))
i.resize((180,180),Image.LANCZOS).save('site/apple-touch-icon.png'); i.resize((48,48),Image.LANCZOS).save('site/favicon.png')
open('site/robots.txt','w').write('User-agent: *\nAllow: /\n')
open('site/_headers','w').write('/*\n  X-Robots-Tag: noindex\n  X-Content-Type-Options: nosniff\n/assets/*\n  Cache-Control: public, max-age=86400\n')
open('site/404.html','w').write('<!DOCTYPE html><html lang="pt-PT"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Página não encontrada</title><body style="margin:0;min-height:100vh;display:grid;place-content:center;text-align:center;background:#ffc53d;color:#35100c;font:18px/1.5 system-ui"><h1>Esta página não existe</h1><p>This page does not exist.</p><p><a style="color:#a3160f;font-weight:700" href="/">Doner Kebab &amp; Pizza</a></p></body></html>')
print(tot,len(t))
