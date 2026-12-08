import math
def bezier(p0,p1,p2,t):
    return ((1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0],(1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1])
def burst(cx,cy,r,n,cols):
    import math as m
    out=[]
    for i in range(n):
        a=2*m.pi*i/n
        x1,y1=cx+m.cos(a)*r*.35,cy+m.sin(a)*r*.35
        x2,y2=cx+m.cos(a)*r,cy+m.sin(a)*r
        c=cols[i%len(cols)]
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="1.3" stroke-linecap="round" opacity=".8"/>')
        out.append(f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="1.6" fill="{c}"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="2" fill="#fff4d6"/>')
    return '<g>'+''.join(out)+'</g>'
def scene(uid=''):
    u=lambda s:s+uid
    o=[]
    o.append(f'''<defs>
<clipPath id="{u('win')}"><path d="M48 530V250Q48 140 200 52Q352 140 352 250V530Z"/></clipPath>
<linearGradient id="{u('sky')}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a2b35"/><stop offset=".55" stop-color="#16505a"/><stop offset=".85" stop-color="#5d5a4a"/><stop offset="1" stop-color="#8a6a3e"/></linearGradient>
<radialGradient id="{u('glow')}" cx=".5" cy=".85" r=".55"><stop offset="0" stop-color="#ffcf70" stop-opacity=".45"/><stop offset="1" stop-color="#ffcf70" stop-opacity="0"/></radialGradient>
<mask id="{u('cres')}"><rect width="400" height="540" fill="#fff"/><circle cx="262" cy="150" r="24" fill="#000"/></mask>
</defs>
<g clip-path="url(#{u('win')})">
<rect width="400" height="540" fill="url(#{u('sky')})"/>
<rect width="400" height="540" fill="url(#{u('glow')})"/>
<g fill="#f4f1ea" opacity=".85"><circle cx="110" cy="200" r="1.4"/><circle cx="300" cy="215" r="1.2"/><circle cx="200" cy="120" r="1"/><circle cx="150" cy="160" r="1"/><circle cx="320" cy="180" r="1.3"/><circle cx="95" cy="250" r="1"/></g>
<g class="moon"><circle cx="250" cy="158" r="27" fill="#f6e7c1" mask="url(#{u('cres')})"/></g>''')
    o.append(burst(122,150,24,14,['#f7c531','#f08a1c','#f6e7c1']))
    o.append(burst(178,96,14,10,['#e3a72f','#ffd77d']))
    o.append(burst(318,226,12,9,['#f6e7c1','#f08a1c']))
    # trees
    o.append('<g fill="#0a2329"><ellipse cx="62" cy="420" rx="48" ry="60"/><ellipse cx="96" cy="452" rx="34" ry="42"/><ellipse cx="340" cy="418" rx="46" ry="62"/><ellipse cx="306" cy="455" rx="32" ry="40"/></g>')
    # house
    o.append('<g fill="#081c21"><rect x="104" y="398" width="192" height="140"/><rect x="98" y="390" width="204" height="10"/><rect x="160" y="366" width="80" height="34"/><rect x="155" y="360" width="90" height="8"/>')
    for x in [102,140,180,220,260,298]: o.append(f'<rect x="{x-2}" y="382" width="4" height="9"/>')
    for x in [158,200,242]: o.append(f'<rect x="{x-2}" y="352" width="4" height="9"/>')
    o.append('</g>')
    win='<path d="M{x} {y}v-14a8 8 0 0 1 16 0v14z" fill="#f3c26b"/>'
    ws=[]
    for x in [120,152,232,264]:
        for y in [440,488]: ws.append(win.format(x=x,y=y))
    for x in [184]: ws.append(win.format(x=x+8,y=392).replace('v-14','v-12'))
    o.append('<g opacity=".92">'+''.join(ws)+'<path d="M188 538v-26a12 12 0 0 1 24 0v26z" fill="#f6cf7f"/></g>')
    # string lights: strands hanging from parapet
    L=[]
    import random; random.seed(7)
    for i,x in enumerate(range(106,300,10)):
        top=400; ln=random.choice([34,46,58,70,40,52])
        for k,y in enumerate(range(top+4,top+ln,7)):
            c='#ffd77d' if (i+k)%3 else '#ffefb8'
            L.append(f'<circle cx="{x}" cy="{y}" r="1.5" fill="{c}"/>')
    for i,x in enumerate(range(166,240,10)):
        for k,y in enumerate(range(372,398,7)):
            L.append(f'<circle cx="{x}" cy="{y}" r="1.4" fill="#ffe39a"/>')
    # scallop along roof
    for i in range(0,41):
        t=i/40; x=98+204*t; y=392+3*math.sin(t*math.pi*12)
        L.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.6" fill="#fff1c4"/>')
    o.append('<g>'+''.join(L)+'</g>')
    # marigold garland swag + strands
    G=[]
    p0,p1,p2=(52,236),(200,330),(348,236)
    n=34
    for i in range(n+1):
        x,y=bezier(p0,p1,p2,i/n)
        c='#f08a1c' if i%2 else '#f7c531'
        G.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.6" fill="{c}"/>')
    for t in [0.18,0.34,0.5,0.66,0.82]:
        x,y=bezier(p0,p1,p2,t)
        for k in range(1,5 if t!=0.5 else 6):
            c='#f7c531' if k%2 else '#f08a1c'
            G.append(f'<circle cx="{x:.1f}" cy="{y+k*8.5:.1f}" r="{4.2 if k<4 else 3.4}" fill="{c}"/>')
        G.append(f'<path d="M{x-3:.1f} {y+k*8.5+4:.1f}l3 7 3-7z" fill="#3f8a4a"/>')
    o.append('<g>'+''.join(G)+'</g>')
    o.append('</g>')
    # frame
    o.append('''<path d="M48 530V250Q48 140 200 52Q352 140 352 250V530" fill="none" stroke="#e3a72f" stroke-width="2.2"/>
<path d="M30 538V246Q30 126 200 30Q370 126 370 246V538" fill="none" stroke="#e3a72f" stroke-width="1" opacity=".55"/>
<path d="M200 30V22" stroke="#e3a72f" stroke-width="1.6"/><circle cx="200" cy="18" r="4.2" fill="#e3a72f"/><circle cx="200" cy="10" r="2.6" fill="#e3a72f"/><path d="M200 7V1" stroke="#e3a72f" stroke-width="1.4"/>''')
    return ''.join(o)
if __name__=='__main__':
    s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 540" width="400" height="540" style="background:#0d4650">{scene()}</svg>'
    open('/home/claude/build/scene_test.svg','w').write(s)
