# Genera la geometría del emblema (cuerda de cuatro lazos) y los archivos de marca.
import numpy as np, json, os
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
OUT='/home/user/visor-quipus-emms/plataforma/assets/marca'
A,B,SW,GAP,ROT=1.75,-0.12,10.5,1.5,45
N=8000
t=np.linspace(0,2*np.pi,N,endpoint=False)
z=(np.exp(-1j*t)+A*np.exp(3j*t)+B*np.exp(-5j*t))*np.exp(1j*np.radians(ROT))
m=SW/2+1.2
x,y=z.real,-z.imag
s=(100-2*m)/max(x.max()-x.min(),y.max()-y.min())
x=(x-(x.max()+x.min())/2)*s+50; y=(y-(y.max()+y.min())/2)*s+50
P=np.stack([x,y],1); seg=np.roll(P,-1,0)-P; ds=np.hypot(*seg.T)
S=np.concatenate([[0],np.cumsum(ds)]); L=S[-1]
cr=[]
for i in range(N):
    p=P[i]; r=seg[i]; end=N-(1 if i==0 else 0)
    q=P[i+2:end]; sg=seg[i+2:end]; den=r[0]*sg[:,1]-r[1]*sg[:,0]; qp=q-p
    with np.errstate(divide='ignore',invalid='ignore'):
        tt=(qp[:,0]*sg[:,1]-qp[:,1]*sg[:,0])/den; uu=(qp[:,0]*r[1]-qp[:,1]*r[0])/den
    for k in np.where((tt>=0)&(tt<1)&(uu>=0)&(uu<1))[0]:
        j=i+2+k; cr.append([S[i]+tt[k]*ds[i], S[j]+uu[k]*ds[j], p+tt[k]*r])
assert len(cr)==8, len(cr)
enc=sorted([(c[0],ci) for ci,c in enumerate(cr)]+[(c[1],ci) for ci,c in enumerate(cr)])
first={}
for k,(sv,ci) in enumerate(enc):
    first.setdefault(ci,[]).append((k,sv))
def interp(sv):
    sv%=L; i=min(max(np.searchsorted(S,sv,side='right')-1,0),N-1); f=(sv-S[i])/ds[i]; return P[i]+f*seg[i]
def tangent(sv):
    v=interp(sv+0.25)-interp(sv-0.25); return v/np.hypot(*v)
X=[]
for ci,c in enumerate(cr):
    (k1,s1),(k2,s2)=first[ci]
    so,su=(s1,s2) if k1%2==0 else (s2,s1)
    ta,tb=tangent(so),tangent(su); sn=abs(ta[0]*tb[1]-ta[1]*tb[0])
    half=(SW/2+GAP)/max(sn,0.35)+SW/2
    X.append(dict(over=so,under=su,half=half,sin=sn,pt=c[2]))
X.sort(key=lambda c:c['under'])
def pathd(s0,s1,step=2.2):
    n=max(3,int(np.ceil((s1-s0)/step))); h=(s1-s0)/n
    pts=[interp(s0+k*h) for k in range(-1,n+2)]
    d=f'M{pts[1][0]:.2f} {pts[1][1]:.2f}'
    for k in range(1,n+1):
        p0,p1,p2,p3=pts[k-1],pts[k],pts[k+1],pts[k+2]
        c1=p1+(p2-p0)/6; c2=p2-(p3-p1)/6
        d+=f'C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}'
    return d
def closedd(step=2.2):
    n=int(np.ceil(L/step)); h=L/n; pts=[interp(k*h) for k in range(n)]
    d=f'M{pts[0][0]:.2f} {pts[0][1]:.2f}'
    for k in range(n):
        p0,p1,p2,p3=pts[k-1],pts[k],pts[(k+1)%n],pts[(k+2)%n]
        c1=p1+(p2-p0)/6; c2=p2-(p3-p1)/6
        d+=f'C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}'
    return d+'Z'
# piezas visibles (entre huecos) y ventanas (tramos que pasan por debajo)
wins=[(c['under']-c['half'],c['under']+c['half'],c) for c in X]
assert all(w[0]>0 and w[1]<L for w in wins), 'una ventana cruza el inicio'
pieces=[]
for k in range(len(wins)):
    a=wins[k-1][1] if k>0 else wins[-1][1]-L
    b=wins[k][0]
    pieces.append((a,b))
static_paths=[pathd(a,b) for a,b in pieces]
els=[]
for a,b in pieces:
    if a<0:
        els.append(dict(k='p',a=round(a+L,3),b=round(L,3),d=pathd(a+L,L)))
        els.append(dict(k='p',a=0,b=round(b,3),d=pathd(0,b)))
    else: els.append(dict(k='p',a=round(a,3),b=round(b,3),d=pathd(a,b)))
E=SW+GAP+1.5
for a,b,c in wins:
    els.append(dict(k='w',a=round(a,3),b=round(b,3),d=pathd(a,b,1.5),
      ba=round(c['over']-E,3),bb=round(c['over']+E,3),bd=pathd(c['over']-E,c['over']+E,1.5)))
geom=dict(sw=SW,gap=GAP,L=round(float(L),3),bw=round(3*SW+2*GAP+3,2),els=els)
json.dump(geom,open('geom_final.json','w'))
print('L',L,'crossings',[(round(c['sin'],2),round(c['half'],1)) for c in X])

def g(color,sw=SW,extra=''):
    return f'<g fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{extra}>'+''.join(f'<path d="{d}"/>' for d in static_paths)+'</g>'
HEAD='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"'
open(f'{OUT}/emblema.svg','w').write(f'{HEAD} role="img" aria-label="Emblema del Buscador de Huánuco"><title>Buscador de Huánuco</title>{g("currentColor")}</svg>\n')
open(f'{OUT}/emblema-blanco.svg','w').write(f'{HEAD} role="img" aria-label="Emblema del Buscador de Huánuco"><title>Buscador de Huánuco</title>{g("#ffffff")}</svg>\n')
sq='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" role="img" aria-label="Emblema del Buscador de Huánuco"><title>Buscador de Huánuco</title><rect width="120" height="120" rx="22" fill="#a3163b"/><g transform="translate(20 20) scale(.8)">'+g("#ffffff")+'</g></svg>\n'
open(f'{OUT}/emblema-color.svg','w').write(sq)
# favicon: más grueso y con más aire para 16 px
fav='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="20" fill="#a3163b"/><g transform="translate(11 11) scale(.78)">'+g("#ffffff",SW*1.12)+'</g></svg>\n'
open(f'{OUT}/favicon.svg','w').write(fav)
# wordmark con contornos de Archivo 800 (no depende de la fuente instalada)
FONT='/tmp/claude-0/-home-user/b5234765-46f2-5943-8594-f66c7a18e998/scratchpad/marca/font/archivo800.ttf'
blob=hb.Blob.from_file_path(FONT); face=hb.Face(blob); font=hb.Font(face)
tt=TTFont(FONT); gs=tt.getGlyphSet(); upm=tt['head'].unitsPerEm; order=tt.getGlyphOrder()
def text_path(txt,size,x0,y0,track=0.0):
    buf=hb.Buffer(); buf.add_str(txt); buf.guess_segment_properties(); hb.shape(font,buf,{"kern":True,"liga":True})
    sc=size/upm; x=0; out=[]
    for info,pos in zip(buf.glyph_infos,buf.glyph_positions):
        pen=SVGPathPen(gs, lambda v: f'{v:.2f}'.rstrip('0').rstrip('.'))
        tp=TransformPen(pen,(sc,0,0,-sc,x0+(x+pos.x_offset)*sc,y0-pos.y_offset*sc))
        gs[order[info.codepoint]].draw(tp); c=pen.getCommands()
        if c: out.append(c)
        x+=pos.x_advance+track*upm
    return ''.join(out), x*sc
fs=40
l1,w1=text_path('Buscador de',fs,124,44,0.0)
l2,w2=text_path('Huánuco',fs,124,90,0.0)
W=124+max(w1,w2)+4
marca=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} 100" role="img" aria-label="Buscador de Huánuco"><title>Buscador de Huánuco</title>{g("#a3163b")}<path fill="#111111" d="{l1}"/><path fill="#a3163b" d="{l2}"/></svg>\n'
open(f'{OUT}/marca.svg','w').write(marca)
marca_b=marca.replace('#111111','#ffffff').replace('#a3163b','#ffffff')
open(f'{OUT}/marca-blanco.svg','w').write(marca_b)
for f in os.listdir(OUT): print(f, os.path.getsize(f'{OUT}/{f}'))
