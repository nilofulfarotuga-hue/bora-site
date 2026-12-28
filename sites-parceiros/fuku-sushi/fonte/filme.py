# Filme de abertura: o neon acende e a camara passa pela comida e pela sala. So fotos reais da casa.
import cv2,numpy as np,subprocess,glob,sys
FPS=25;rd=lambda p:cv2.imread(p)
vg=sorted(glob.glob('vg/*.jpg'));CHA,PRANCHA,ROLO,SALA,NEONSALA=[rd(p) for p in vg]
N=rd('fb/neon.png');CX=rd('fb/caixa-ouro.png');NG=rd('fb/nigiri.png')
def neon():
    b,g,r=[c.astype(np.int16) for c in cv2.split(N)]
    box=np.zeros(N.shape[:2],np.uint8);cv2.rectangle(box,(92,240),(570,345),255,-1);box=cv2.GaussianBlur(box,(0,0),7)
    let=(((r>215)&(r-b>60))*255).astype(np.uint8);let=cv2.bitwise_and(let,box)
    let=cv2.dilate(let,np.ones((3,3),np.uint8))
    off=cv2.convertScaleAbs(N,alpha=.20);off[...,0]=cv2.add(off[...,0],6)
    gray=cv2.cvtColor(cv2.cvtColor(N,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR)
    m=(cv2.GaussianBlur(box,(0,0),4).astype(np.float32)/255)[...,None]
    off=(off*(1-m)+cv2.convertScaleAbs(gray,alpha=.17)*m).astype(np.uint8)
    glow=sum(cv2.GaussianBlur(let,(0,0),s).astype(np.float32)*k for s,k in((9,.9),(40,1.5),(130,2.6)))/255
    on=cv2.convertScaleAbs(N,alpha=.50).astype(np.float32);l=(cv2.GaussianBlur(let,(0,0),1.2).astype(np.float32)/255)[...,None]
    on=on*(1-l*.9)+N.astype(np.float32)*l*1.05+glow[...,None]*np.float32([18,62,200])
    return off,np.clip(on,0,255).astype(np.uint8)
OFF,ON=[cv2.copyMakeBorder(x,330,330,0,0,cv2.BORDER_REFLECT_101) for x in neon()]
def acende(t):
    for a,b,v in((.55,.63,.75),(.63,.95,.05),(.95,1.05,.9),(1.05,1.3,.12)):
        if a<=t<b:return v
    return 0 if t<.55 else min(1,.8+(t-1.3)*.35)
E=lambda q:q*q*(3-2*q)
def cam(im,cx,cy,w,W,H):
    h=w*H/W;ih,iw=im.shape[:2];w=min(w,iw,ih*W/H);h=w*H/W;cx=min(max(cx,w/2),iw-w/2);cy=min(max(cy,h/2),ih-h/2);s=W/w
    return cv2.warpAffine(im,np.float32([[s,0,-(cx-w/2)*s],[0,s,-(cy-h/2)*s]]),(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
SH={'v':[('n',4.6,(333,810,655),(333,790,590)),(CX,3.3,(430,250,480),(640,640,430)),(NG,3.1,(300,360,421),(800,390,421)),(SALA,3.5,(1000,540,607),(520,540,607))],
    'h':[('n',4.6,(420,650,839),(395,640,740)),(CX,3.3,(540,300,1080),(600,560,900)),(NG,3.1,(560,300,1100),(660,440,960)),(SALA,3.5,(1100,560,1700),(860,540,1700))]}
F=.7
def faz(o,W,H,out,kbps):
    sh=SH[o];ini=[];t=0
    for s in sh:ini.append(t);t+=s[1]-F
    tot=t;n=int(tot*FPS)
    def fr(i,u):
        im,d,a,b=sh[i];q=E(min(1,max(0,u/d)));k=[a[j]+(b[j]-a[j])*q for j in range(3)]
        if isinstance(im,str):
            x=acende(u);A=cam(ON,*k,W,H)
            return A if x>=1 else cv2.addWeighted(A,x,cam(OFF,*k,W,H),1-x,0)
        return cv2.convertScaleAbs(cam(im,*k,W,H),alpha=.94)
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-profile:v','main','-b:v',kbps,'-maxrate','2200k','-bufsize','3000k','-preset','medium','-pix_fmt','yuv420p','-g','50','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for f in range(n):
        T=f/FPS;i=max(j for j in range(len(sh)) if ini[j]<=T);u=T-ini[i];im=fr(i,u)
        if u<F and i>0: q=E(u/F);im=cv2.addWeighted(im,q,fr(i-1,T-ini[i-1]),1-q,0)
        if T>tot-F: q=E((T-tot+F)/F);im=cv2.addWeighted(fr(0,0),q,im,1-q,0)
        p.stdin.write(cv2.cvtColor(im,cv2.COLOR_BGR2RGB).tobytes())
        if f==int(3.2*FPS): cv2.imwrite(out[:-4]+'.jpg',im,[1,72])
    p.stdin.close();p.wait();print(out,round(tot,1))
faz('v',720,1280,'site/assets/filme-v.mp4','620k');faz('h',1280,720,'site/assets/filme-h.mp4','540k')
