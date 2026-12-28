# -*- coding: utf-8 -*-
import json,re,html,shutil,subprocess,sys
from PIL import Image
import cv2,numpy as np
M={x['id']:x for x in json.load(open('src/menu.json'))}
e=html.escape
# Precos de balcao pelos taloes reais (nov-dez/2026): caixa 8,50, T2 10,00, Coca-Cola 2,30. T1 = T2 (mesmo escalao).
for k in M:
    if re.fullmatch(r'fuku-t\d+',k): M[k]['b']=10.0 if k in('fuku-t01','fuku-t02') else 8.5
for k in('fuku-b02','fuku-b03'): M[k]['b']=2.3
MIX='4e25988d-4c43-42e6-8c59-75a8c2174b0a'
# id: (pt, en, zh, desc_en, desc_zh)
T_={
't01':('Sashimi de salmão','Salmon sashimi','三文鱼刺身','25 pieces of salmon sashimi.','三文鱼刺身 25 片。'),
't02':('Sashimi de salmão, atum e peixe-branco','Salmon, tuna and white fish sashimi','三文鱼、金枪鱼、白鱼刺身','20 pieces of mixed sashimi.','混合刺身 20 片。'),
't03':('Nigiri de salmão','Salmon nigiri','三文鱼握寿司','6 salmon nigiri and 6 grilled salmon nigiri.','三文鱼握寿司 6 个，炙烤三文鱼握寿司 6 个。'),
't04':('Nigiri misto','Mixed nigiri','什锦握寿司','4 salmon, 2 grilled salmon, 4 tuna and 2 sea bass nigiri.','三文鱼 4 个，炙烤三文鱼 2 个，金枪鱼 4 个，鲈鱼 2 个。'),
't33':('Gunkan','Gunkan','军舰寿司','6 salmon gunkan and 6 grilled salmon gunkan.','三文鱼军舰 6 个，炙烤三文鱼军舰 6 个。'),
't05':('Hossomaki de salmão','Salmon hosomaki','三文鱼细卷','24 pieces of salmon hosomaki.','三文鱼细卷 24 个。'),
't06':('Califórnia, morango e nigiri','California, strawberry and nigiri','加州卷、草莓卷和握寿司','8 California uramaki, 8 strawberry uramaki and 2 salmon nigiri.','加州反卷 8 个，草莓反卷 8 个，三文鱼握寿司 2 个。'),
't07':('Hossomaki e nigiri','Hosomaki and nigiri','细卷和握寿司','8 salmon hosomaki, 8 strawberry hosomaki and 2 salmon nigiri.','三文鱼细卷 8 个，草莓细卷 8 个，三文鱼握寿司 2 个。'),
't08':('Papel de ovo, gunkan e rolos','Egg wrap, gunkan and rolls','蛋皮卷、军舰和细卷','4 egg-wrap rolls, 2 salmon gunkan, 4 California, 4 salmon hosomaki and 4 prawn hosomaki.','蛋皮卷 4 个，三文鱼军舰 2 个，加州卷 4 个，三文鱼细卷 4 个，虾细卷 4 个。'),
't09':('Futomaki, gunkan e rolos','Futomaki, gunkan and rolls','太卷、军舰和细卷','4 futomaki, 4 California, 3 salmon gunkan and 8 salmon hosomaki.','太卷 4 个，加州卷 4 个，三文鱼军舰 3 个，三文鱼细卷 8 个。'),
't10':('Morango, manga e abacate','Strawberry, mango and avocado','草莓、芒果和牛油果','4 rice-paper rolls, 8 strawberry uramaki, 4 mango hosomaki and 4 avocado hosomaki.','米纸卷 4 个，草莓反卷 8 个，芒果细卷 4 个，牛油果细卷 4 个。'),
't11':('Futomaki e rainbow','Futomaki and rainbow','太卷和彩虹卷','5 futomaki, 4 egg-wrap rolls, 4 California, 1 salmon gunkan and 4 rainbow with fried onion.','太卷 5 个，蛋皮卷 4 个，加州卷 4 个，三文鱼军舰 1 个，炸洋葱彩虹卷 4 个。'),
't12':('Rainbow, camarão e nigiri','Rainbow, prawn and nigiri','彩虹卷、虾卷和握寿司','4 rainbow with fried onion, 4 prawn uramaki, 4 strawberry uramaki and 4 nigiri.','炸洋葱彩虹卷 4 个，虾反卷 4 个，草莓反卷 4 个，握寿司 4 个（三文鱼、金枪鱼、虾、鲈鱼）。'),
't13':('Califórnia, morango e futomaki','California, strawberry and futomaki','加州卷、草莓卷和太卷','4 California, 4 strawberry uramaki, 4 egg-wrap rolls, 4 futomaki and 1 salmon gunkan.','加州卷 4 个，草莓反卷 4 个，蛋皮卷 4 个，太卷 4 个，三文鱼军舰 1 个。'),
't14':('Nigiri, rainbow e Califórnia','Nigiri, rainbow and California','握寿司、彩虹卷和加州卷','2 salmon nigiri, 2 sea bass nigiri, 4 egg-wrap rolls, 4 rainbow with fried onion, 4 California and 1 salmon gunkan.','三文鱼握寿司 2 个，鲈鱼握寿司 2 个，蛋皮卷 4 个，炸洋葱彩虹卷 4 个，加州卷 4 个，三文鱼军舰 1 个。'),
't15':('Sashimi, gunkan e rolos','Sashimi, gunkan and rolls','刺身、军舰和卷寿司','5 salmon sashimi, 4 egg-wrap rolls, 3 salmon gunkan, 4 California with fish roe and 4 salmon hosomaki.','三文鱼刺身 5 片，蛋皮卷 4 个，三文鱼军舰 3 个，鱼籽加州卷 4 个，三文鱼细卷 4 个。'),
't16':('Rainbow, gunkan e papel de ovo','Rainbow, gunkan and egg wrap','彩虹卷、军舰和蛋皮卷','5 rainbow, 5 salmon gunkan and egg-wrap rolls.','彩虹卷 5 个，三文鱼军舰 5 个，另有蛋皮卷。'),
't17':('Hossomaki, Califórnia e temaki','Hosomaki, California and temaki','细卷、加州卷和手卷','8 salmon hosomaki, 4 California and 2 salmon temaki.','三文鱼细卷 8 个，加州卷 4 个，三文鱼手卷 2 个。'),
't18':('Temaki de salmão','Salmon temaki','三文鱼手卷','4 salmon temaki.','三文鱼手卷 4 个。'),
't22':('Frio e quente','Cold and hot','冷热拼盘','2 salmon nigiri, 3 salmon gunkan, 4 rainbow with fried onion, 4 California and 4 fried salmon uramaki.','三文鱼握寿司 2 个，三文鱼军舰 3 个，炸洋葱彩虹卷 4 个，加州卷 4 个，炸三文鱼反卷 4 个。'),
't23':('Maki e nigiri','Maki and nigiri','卷寿司和握寿司','2 salmon nigiri, 2 grilled salmon nigiri, 8 salmon hosomaki and 8 prawn hosomaki.','三文鱼握寿司 2 个，炙烤三文鱼握寿司 2 个，三文鱼细卷 8 个，虾细卷 8 个。'),
't19':('Uramaki e futomaki fritos','Fried uramaki and futomaki','炸反卷和炸太卷','8 fried uramaki and 10 fried futomaki.','炸反卷 8 个，炸太卷 10 个。'),
't20':('Hossomaki e futomaki fritos','Fried hosomaki and futomaki','炸细卷和炸太卷','8 fried salmon hosomaki and 10 fried futomaki.','炸三文鱼细卷 8 个，炸太卷 10 个。'),
't21':('Futomaki frito','Fried futomaki','炸太卷','20 pieces of fried futomaki.','炸太卷 20 个。'),
't24':('Gyozas e gambas','Gyoza and prawns','煎饺和虾','6 gyoza and breaded prawns.','煎饺 6 个，另有炸虾。'),
't25':('Crepes de legumes','Vegetable spring rolls','蔬菜春卷','12 vegetable spring rolls.','蔬菜春卷 12 个。'),
't26':('Crepes mistos','Mixed spring rolls','什锦春卷','4 prawn spring rolls, 4 breaded prawns and 4 vegetable spring rolls.','虾春卷 4 个，炸虾 4 个，蔬菜春卷 4 个。'),
't27':('Camarão, bacon e frango','Prawn, bacon and chicken','炸虾、培根虾和炸鸡','4 breaded prawns, 5 bacon-wrapped prawns and fried chicken.','炸虾 4 个，培根虾 5 个，另有炸鸡。'),
't28':('Crepes, frango e espetadas','Spring rolls, chicken and skewers','春卷、炸鸡和虾串','5 prawn spring rolls, fried chicken and 2 prawn skewers.','虾春卷 5 个，炸鸡，虾串 2 串。'),
't29':('Bacon, crepes e frango','Bacon prawns, spring rolls and chicken','培根虾、春卷和炸鸡','5 bacon-wrapped prawns, 5 prawn spring rolls and fried chicken.','培根虾 5 个，虾春卷 5 个，另有炸鸡。'),
't30':('Camarão e crepes de legumes','Prawns and vegetable rolls','炸虾和蔬菜春卷','6 breaded prawns and 6 vegetable spring rolls.','炸虾 6 个，蔬菜春卷 6 个。'),
't31':('Frango frito e massa','Fried chicken and noodles','炸鸡和炒面','Fried chicken and noodles.','炸鸡配炒面。'),
't32':('Camarão, sésamo e espetadas','Prawns, sesame balls and skewers','炸虾、芝麻球和鸡肉串','6 breaded prawns, 3 sesame balls and 3 chicken skewers.','炸虾 6 个，芝麻球 3 个，鸡肉串 3 串。'),
't34':('Massa com camarão','Noodles with prawns','虾仁炒面','Noodles with prawns.','虾仁炒面。'),
't35':('Massa com vitela','Noodles with veal','牛肉炒面','Noodles with veal.','小牛肉炒面。'),
't36':('Teppan de camarão','Prawn teppan','铁板虾','Prawn teppan.','铁板虾。'),
}
SEC=[('salmao','Sashimi e nigiri','Sashimi & nigiri','刺身和握寿司',['t01','t02','t04','t33','t03']),
('mistas','Caixas mistas','Mixed boxes','什锦寿司盒',['t22','t15','t12','t10','t16','t11','t14','t13','t06','t07','t08','t09','t17','t18','t23','t05']),
('fritos','Sushi frito','Fried sushi','炸寿司',['t19','t20','t21']),
('quentes','Pratos quentes','Hot dishes','热食',['t36','t34','t35','t31','t26','t27','t24','t28','t29','t30','t32','t25'])]
assert sorted(sum((s[4] for s in SEC),[]))==sorted(T_)
NOPIC={'t03','t25'}
def A(en,zh): return f'data-en="{e(en,True)}" data-zh="{e(zh,True)}"'
def T(pt,en,zh,tag='span',cls=''):
    return f'<{tag}{" class="+chr(34)+cls+chr(34) if cls else ""} {A(en,zh)}>{e(pt)}</{tag}>'
def pr(v): return f'{float(v):.2f}'.replace('.',',')+'\u00a0€'
def box(k):
    x=M['fuku-'+k];n,en,zh,de,dz=T_[k];num='T'+str(int(k[1:]))
    im=f'<img src="assets/p/{k}.webp" alt="{e(n)}" width="400" height="400" loading="lazy">' if k not in NOPIC else ''
    return f'<li class="{"" if im else "np"}">{im}<div><b class="n">{num}</b><b class="pr">{pr(x["b"])}</b>{T(n,en,zh,"h4")}{T(x["d"],de,dz,"p") if k not in ("t34","t35","t36","t31") else ""}</div></li>'
tabs=menu=''
for sid,pt,en,zh,ks in SEC:
    tabs+=f'<a href="#{sid}" {A(en,zh)}>{pt}</a>'
    menu+=f'<section class="sec" id="{sid}">{T(pt,en,zh,"h3")}<ul>{"".join(map(box,ks))}</ul></section>'
tabs+=f'<a href="#bebidas" {A("Drinks","饮料")}>Bebidas</a>'
DR=[('Água Luso 500 ml','Luso water 500 ml','Luso 矿泉水 500 毫升','fuku-b10'),('Água das Pedras Limão 250 ml','Pedras sparkling lemon 250 ml','Pedras 柠檬气泡水 250 毫升','fuku-b01'),('Coca-Cola 330 ml','Coca-Cola 330 ml','可口可乐 330 毫升','fuku-b02'),('Coca-Cola Sem Açúcar 330 ml','Coca-Cola Zero 330 ml','无糖可口可乐 330 毫升','fuku-b03'),('7Up 330 ml','7Up 330 ml','七喜 330 毫升','fuku-b04'),('Fanta Laranja 330 ml','Fanta Orange 330 ml','芬达橙味 330 毫升','fuku-b12'),('Guaraná Antarctica 330 ml','Guaraná Antarctica 330 ml','瓜拉纳汽水 330 毫升','fuku-b11'),('Ice Tea Limão 330 ml','Lemon Ice Tea 330 ml','柠檬冰茶 330 毫升','fuku-b07'),('Ice Tea Manga 330 ml','Mango Ice Tea 330 ml','芒果冰茶 330 毫升','fuku-b05'),('Ice Tea Pêssego 330 ml','Peach Ice Tea 330 ml','桃子冰茶 330 毫升','fuku-b06'),('Sumol Ananás 330 ml','Sumol Pineapple 330 ml','Sumol 菠萝汽水 330 毫升','fuku-b09'),('Sumol Laranja 330 ml','Sumol Orange 330 ml','Sumol 橙味汽水 330 毫升','fuku-b08')]
menu+='<section class="sec" id="bebidas">'+T('Bebidas','Drinks','饮料','h3')+'<ul class="dk">'+''.join(f'<li>{T(a,b,c)}<b>{pr(M[i]["b"])}</b></li>' for a,b,c,i in DR)+'</ul></section>'
n990=sum(1 for k in T_ if float(M['fuku-'+k]['b'])==8.5)
APP='https://app.boraguarda.com/#/loja/fuku-sushi-guarda'
ld={"@context":"https://schema.org","@type":"Restaurant","name":"Fuku Sushi","servesCuisine":["Sushi","Japanese"],"telephone":"+351271033276","address":{"@type":"PostalAddress","streetAddress":"Rua da Corredoura 90","postalCode":"6300-825","addressLocality":"Guarda","addressCountry":"PT"},"geo":{"@type":"GeoCoordinates","latitude":40.5510104,"longitude":-7.2446285}}
t=open('tpl.html').read().replace('{{FILME}}',open('filme.js').read())
for k,v in dict(MENU=menu,TABS=tabs,APP=APP,N990=str(n990),MIX=pr(M[MIX]['p']),LD=json.dumps(ld,ensure_ascii=False)).items(): t=t.replace('{{'+k+'}}',v)
t=re.sub(r'\[\[(\w+)(?:\.([\w-]+))?\|(.*?)\|\|(.*?)\|\|(.*?)\]\]',lambda m:T(m[3],m[4],m[5],m[1],m[2] or ''),t)
t=re.sub(r'@@(.*?)\|\|(.*?)@@',lambda m:A(m[1],m[2]),t)
assert '{{' not in t and '[[' not in t and '@@' not in t
open('site/index.html','w').write(t)
print('9.90:',n990,'boxes',len(T_),len(t))
if 'img' in sys.argv:
    for k in T_:
        if k in NOPIC: continue
        i=Image.open(f'src/p/fuku-{k}.jpg').convert('RGB');s=min(i.size);l=(i.width-s)//2;u=(i.height-s)//2
        i.crop((l,u,l+s,u+s)).resize((400,400),Image.LANCZOS).save(f'site/assets/p/{k}.webp',quality=74)
    L=Image.open('src/logo.jpg').convert('RGB')
    L.save('/tmp/l.png');g=cv2.imread('/tmp/l.png')
    L.crop((640,100,1660,1590)).resize((900,1315),Image.LANCZOS).save('site/assets/caixa.jpg',quality=84)
    W,H,T0,fps=720,900,15,25;KS=[(1145,850,1290),(1130,340,640),(1130,650,640),(1120,900,660),(1120,1130,700),(1120,1330,760)]
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-an','-c:v','libx264','-crf','30','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart','site/assets/caixa.mp4'],stdin=subprocess.PIPE)
    n=T0*fps
    for f in range(n):
        u=f/n*len(KS);i=int(u);q=u-i;q=q*q*(3-2*q);a,b=KS[i],KS[(i+1)%len(KS)];cx,cy,w=[a[j]+(b[j]-a[j])*q for j in range(3)];h=w*H/W
        cy=min(max(cy,h/2),1703-h/2);s=W/w
        fr=cv2.warpAffine(g,np.float32([[s,0,-(cx-w/2)*s],[0,s,-(cy-h/2)*s]]),(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        if f==0: cv2.imwrite('site/assets/caixa-p.jpg',fr,[1,85])
        p.stdin.write(fr.tobytes())
    p.stdin.close();p.wait()
    o=Image.new('RGB',(1200,630),(243,112,56));m=L.crop((640,100,1660,1590));m=m.resize((431,630),Image.LANCZOS);L.resize((1200,900)).crop((0,135,1200,765)).save('site/assets/og.jpg',quality=85)
    ic=L.crop((880,1230,1330,1500)).resize((180,180));ic=L.crop((1100,1240,1560,1540));ic=L.crop((640,1240,1100,1520)).resize((296,180)).crop((58,0,238,180));ic.save('site/apple-touch-icon.png');ic.resize((48,48)).save('site/favicon.png')
    for a in('bora.png','livro-reclamacoes.png'): shutil.copy('/home/claude/doner/site/assets/'+a,'site/assets/'+a)
    shutil.copy('/home/claude/doner/site/robots.txt','site/');shutil.copy('/home/claude/doner/site/_headers','site/')
    open('site/404.html','w').write(open('/home/claude/doner/site/404.html').read().replace('Doner Kebab &amp; Pizza','Fuku Sushi').replace('#ffc53d','#f37038').replace('#35100c','#12211c').replace('#a3160f','#12211c').replace('This page does not exist.','This page does not exist. 找不到这个页面。'))
