from fontTools.ttLib import TTFont
from adjust import *
from fontTools.fontBuilder import FontBuilder
from fontTools.agl import UV2AGL
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables._g_a_s_p import table__g_a_s_p
import math
dest=root

scale=2824/2000
family='San Myria Pro'
def box(x,y,w,h):
    return np.array([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],float)
def extra(w,c):
    if c=='$':
        a,gs=refine(w,'S')
        stem=[138,178,210][names.index(w)]
        outline=path([gs[0]*[.965,.855]+[a*.0175,145]])
        bars=path([box(a*.5-stem/2,y,stem,390) for y in (-85,1695)])
        return a,unpack(pathops.op(outline,bars,pathops.PathOp.UNION,clockwise=True))
    if c==' ':return refine(w,' ')
    if c in '‘’“”':
        a,p=original(w,',')
        q=p[0]+[40,1650]
        a+=34
        if c in '‘“':q=[a,3310]-q
        if c in '‘’':return a,[q]
        return a*1.88,[q,q+[a*.88,0]]
    if c in '–—':
        a,p=original(w,'-')
        b=2048 if c=='–' else 4096/scale
        q=p[0].copy()
        q[q[:,0]>a*.5,0]+=b-a
        return b,[q]
    if c=='…':
        a,p=original(w,'.')
        return a*3,[p[0]+[j*a,0] for j in range(3)]
def clean(p):
    p=p[np.linalg.norm(p-np.roll(p,1,axis=0),axis=1)>1.6]
    return p
def quad(pen,v):
    a,b=v[0],v[-1]
    if len(v)==2:
        pen.lineTo(tuple(b));return
    h=b-a
    if np.max(np.abs(h[1]*(v-a)[:,0]-h[0]*(v-a)[:,1]))<=1.05*np.linalg.norm(h):
        pen.lineTo(tuple(b));return
    lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))]
    t=(lengths/lengths[-1])[:,None]
    for i in range(5):
        m=2*t*(1-t)
        z=(v-(1-t)**2*a-t*t*b)
        u=np.sum(z*m,axis=0)/np.sum(m*m)
        error=m*u-z
        deriv=2*((u-a)*(1-t)+(b-u)*t)
        t=np.clip(t-np.sum(deriv*error,axis=1,keepdims=True)/np.maximum(.1,np.sum(deriv**2,axis=1,keepdims=True)),0,1)
    if np.max(np.linalg.norm(error,axis=1))<1.4 and np.all(np.diff(t[:,0])>0) and np.all(u>=v.min(axis=0)-5) and np.all(u<=v.max(axis=0)+5):
        pen.qCurveTo(tuple(u),tuple(b))
    else:
        j=np.argmin(abs(lengths-lengths[-1]/2))
        j=min(max(j,1),len(v)-2)
        quad(pen,v[:j+1]);quad(pen,v[j:])
def draw(gs):
    pen=TTGlyphPen(None)
    for p in unpack(path(gs)):
        q=clean(p)*scale
        points=np.unique(np.r_[corners(q,17),q.argmin(axis=0),q.argmax(axis=0)])
        pen.moveTo(tuple(q[points[0]]))
        for i,j in zip(points,np.r_[points[1:],points[0]+len(q)]):
            v=q[np.arange(i,j+1)%len(q)]
            quad(pen,v)
        pen.closePath()
    gl=pen.glyph()
    gl.recalcBounds(None)
    return gl
def add_apple_logo(font):
    # Preserve SF Pro's relative size and baseline at the destination cap height.
    from copy import deepcopy
    from fontTools.misc.roundTools import otRound
    with TTFont('/Library/Fonts/SF-Pro.ttf') as sf:
        code = 0xF8FF
        name = sf.getBestCmap()[code]
        scale = font['OS/2'].sCapHeight / sf['OS/2'].sCapHeight
        glyph = deepcopy(sf['glyf'][name])
        advance = otRound(sf['hmtx'][name][0] * scale)
    glyph.removeHinting()
    glyph.coordinates.scale((scale, scale))
    glyph.coordinates.toInt(round=otRound)
    glyph.recalcBounds(None)
    font['glyf'][name] = glyph
    font['hmtx'][name] = (advance, glyph.xMin)
    for table in font['cmap'].tables:
        if table.isUnicode():
            table.cmap[code] = name
    font['OS/2'].recalcUnicodeRanges(font)
    font['head'].fontRevision = 1.001
    for record in font['name'].names:
        if record.nameID in (3, 5):
            record.string = record.toUnicode().replace('1.000', '1.001').encode(record.getEncoding())

def make(w,proof=False):
    weight={'Regular':400,'Semibold':600,'Bold':700}[w]
    chars=sorted(list(fonts[w])+list('$ ‘’“”–—…'))
    cmap={ord(c):UV2AGL.get(ord(c),'uni%04X'%ord(c)) for c in chars}
    fb=FontBuilder(4096,isTTF=True)
    order=['.notdef']+list(cmap.values())
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    gl={};met={}
    for key in order:
        if key=='.notdef':
            a,gs=1500,[box(160,0,1180,2000),box(276,116,948,1768)]
        else:
            c=chr(next(i for i in cmap if cmap[i]==key))
            a,gs=((original if proof else refine)(w,c) if c in fonts[w] else extra(w,c))
        g=draw(gs)
        gl[key]=g;met[key]=(round(a*scale),g.xMin)
    fb.setupGlyf(gl)
    fb.setupHorizontalMetrics(met)
    fb.setupHorizontalHeader(ascent=3600,descent=-1024,lineGap=0)
    fb.setupNameTable(dict(familyName=family+(' Semibold' if weight==600 else ''),styleName='Bold' if weight==700 else 'Regular',typographicFamily=family,typographicSubfamily=w,uniqueFontIdentifier='Local:SanMyriaPro-'+w+':1.000',fullName=family+' '+w,psName='SanMyriaPro-'+w,version='Version 1.000',description='Private study of SF Pro Display and Myriad Pro. Equal cap heights, 50/50 blend with redrawn terminals and SF diagonal Q.',copyright='Local study. Source designs belong to their respective owners.'))
    asc=max(3600,max(g.yMax for g in gl.values()))
    desc=max(1024,-min(g.yMin for g in gl.values()))
    fb.setupOS2(version=4,usWeightClass=weight,usWidthClass=5,fsSelection={400:192,600:128,700:160}[weight],fsType=2,sTypoAscender=3600,sTypoDescender=-1024,sTypoLineGap=0,usWinAscent=asc,usWinDescent=desc,sxHeight=gl['x'].yMax,sCapHeight=2824,yStrikeoutPosition=1100,yStrikeoutSize=200,ySubscriptXSize=2662,ySubscriptYSize=2867,ySubscriptYOffset=572,ySuperscriptXSize=2662,ySuperscriptYSize=2867,ySuperscriptYOffset=1966,usMaxContext=1)
    fb.font['head'].macStyle=int(weight==700)
    fb.setupPost(underlinePosition=-390,underlineThickness=200)
    fb.setupMaxp()
    gasp=table__g_a_s_p('gasp');gasp.gaspRange={65535:10};fb.font['gasp']=gasp
    out=Path(w+'.ttf') if proof else Path('SanMyriaPro-'+w+'.ttf')
    if not proof:
        add_apple_logo(fb.font)
    fb.save(out)
    f=TTFont(out,checkChecksums=2);f.ensureDecompiled()
    print(out,len(f.getBestCmap()),asc,desc)
def save_collection(paths, output):
    from fontTools.ttLib import TTCollection
    collection = TTCollection()
    collection.fonts = [TTFont(path, recalcTimestamp=False) for path in paths]
    assert [f['OS/2'].usWeightClass for f in collection.fonts] == [400, 600, 700]
    collection.save(output)
    collection.close()

if __name__=='__main__':
    for w in names:
        make(w)
        make(w,True)
    save_collection([Path('SanMyriaPro-'+w+'.ttf') for w in names],dest.parent/'San Myria Pro.ttc')
