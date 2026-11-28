# Genera la geometría del emblema (un cordón abierto anudado en flor: tres lazos y un tallo) y los archivos de marca.
import numpy as np, json, os
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
OUT='/home/user/visor-quipus-emms/plataforma/assets/marca'
SW,GAP=9.5,1.6

# puntos de control en px de un lienzo de trabajo: empieza con el extremo libre dentro del lazo de arriba,
# baja por el centro, hace el pétalo izquierdo, el derecho y termina en el tallo (la cuerda colgante).
PTS = [
    (372, 530), (344, 486), (324, 430), (330, 382), (362, 348), (404, 346),
    (434, 380), (442, 440), (432, 515), (422, 588), (408, 640), (380, 662),
    (340, 666), (288, 650), (232, 608), (176, 564), (132, 550), (108, 584),
    (124, 648), (186, 712), (262, 746), (340, 752), (412, 748), (488, 730),
    (556, 690), (604, 630), (612, 570), (580, 538), (528, 544), (470, 562),
    (414, 578), (368, 598), (348, 636), (342, 700), (340, 770), (338, 834),
]

def catmull(P, n_per=400, alpha=0.5):
    P = np.array(P, float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        t0 = 0
        t1 = t0 + np.linalg.norm(p1 - p0) ** alpha
        t2 = t1 + np.linalg.norm(p2 - p1) ** alpha
        t3 = t2 + np.linalg.norm(p3 - p2) ** alpha
        t = np.linspace(t1, t2, n_per, endpoint=False)[:, None]
        A1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
        A2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
        A3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
        B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2
        B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3
        out.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    out.append(P[-2][None])
    return np.vstack(out)

def curva(margen):
    C = catmull(PTS)
    x, y = C[:, 0], C[:, 1]
    s = (100 - 2 * margen) / max(x.max() - x.min(), y.max() - y.min())
    x = (x - (x.max() + x.min()) / 2) * s + 50
    y = (y - (y.max() + y.min()) / 2) * s + 50
    return np.stack([x, y], 1)


P=curva(SW/2+1.5); N=len(P)
seg=P[1:]-P[:-1]; ds=np.hypot(*seg.T)
S=np.concatenate([[0],np.cumsum(ds)]); L=S[-1]
cr=[]
for i in range(N-1):
    p=P[i]; r=seg[i]
    q=P[i+2:N-1]; sg=seg[i+2:N-1]; den=r[0]*sg[:,1]-r[1]*sg[:,0]; qp=q-p
    with np.errstate(divide='ignore',invalid='ignore'):
        tt=(qp[:,0]*sg[:,1]-qp[:,1]*sg[:,0])/den; uu=(qp[:,0]*r[1]-qp[:,1]*r[0])/den
    for k in np.where((tt>=0)&(tt<1)&(uu>=0)&(uu<1))[0]:
        j=i+2+k; cr.append([S[i]+tt[k]*ds[i], S[j]+uu[k]*ds[j], p+tt[k]*r])
print('cruces',len(cr)); assert len(cr)>=2
enc=sorted([(c[0],ci) for ci,c in enumerate(cr)]+[(c[1],ci) for ci,c in enumerate(cr)])
first={}
for k,(sv,ci) in enumerate(enc):
    first.setdefault(ci,[]).append((k,sv))
def interp(sv):
    sv=min(max(sv,0),L); i=min(max(np.searchsorted(S,sv,side='right')-1,0),N-2); f=(sv-S[i])/ds[i]; return P[i]+f*seg[i]
def tangent(sv):
    v=interp(sv+0.25)-interp(sv-0.25); return v/np.hypot(*v)
X=[]
for ci,c in enumerate(cr):
    (k1,s1),(k2,s2)=first[ci]
    so,su=(s1,s2) if k1%2==1 else (s2,s1)  # abajo, arriba, abajo…: el tallo queda encima del último cruce
    ta,tb=tangent(so),tangent(su); sn=abs(ta[0]*tb[1]-ta[1]*tb[0])
    half=(SW/2+GAP)/max(sn,0.35)  # corte recto (butt): el hueco es el ancho de la cuerda de arriba más GAP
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
wins=[(max(a,0),min(b,L),c) for a,b,c in wins]
assert all(wins[k][1]<wins[k+1][0] for k in range(len(wins)-1)), 'ventanas encimadas'
cuts=[0]+[v for w in wins for v in w[:2]]+[L]
pieces=[(cuts[k],cuts[k+1]) for k in range(0,len(cuts),2) if cuts[k+1]-cuts[k]>0.5]
static_paths=[pathd(a,b) for a,b in pieces]
els=[dict(k='p',a=round(a,3),b=round(b,3),d=pathd(a,b)) for a,b in pieces]
E=SW+GAP+1.5
for a,b,c in wins:
    els.append(dict(k='w',a=round(a,3),b=round(b,3),d=pathd(a,b,1.5),
      ba=round(max(c['over']-E,0),3),bb=round(min(c['over']+E,L),3),bd=pathd(max(c['over']-E,0),min(c['over']+E,L),1.5)))
geom=dict(ini=[round(float(P[0][0]),2),round(float(P[0][1]),2)],sw=SW,gap=GAP,L=round(float(L),3),bw=round(3*SW+2*GAP+3,2),els=els)
json.dump(geom,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'geom_final.json'),'w'))
print('L',L,'crossings',[(round(c['sin'],2),round(c['half'],1)) for c in X])

def g(color,sw=SW,extra=''):
    return f'<g fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="butt" stroke-linejoin="round"{extra}>'+''.join(f'<path d="{d}"/>' for d in static_paths)+f'<circle cx="{P[0][0]:.2f}" cy="{P[0][1]:.2f}" r="{sw/2:.2f}" fill="{color}" stroke="none"/></g>'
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
