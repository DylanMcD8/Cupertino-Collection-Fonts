from build import *
from PIL import Image,ImageFont,ImageDraw
from mixer import build_mixer
build_mixer()
W=2540
im=Image.new('RGB',(W,1640),'#f8f8f5');d=ImageDraw.Draw(im)
def label(x,y,t,size=34,bold=False,fill='#17171b',align='ls'):
    f=ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc',size,index=(1 if bold else 0))
    d.text((x,y),t,font=f,fill=fill,anchor=align)
label(100,135,'San Myria Pro',82,True)
label(W-100,131,'SF Pro Display × Myriad Pro',41,False,'#5c5d66','rs')
for j,w in enumerate(names):
 y=199+467*j
 d.line((102,y,W-100,y),fill='#c1c2c6',width=2)
 label(104,y+86,w,44,True)
 for i,fn in enumerate([Path(w+'.ttf'),Path('SanMyriaPro-'+w+'.ttf')]):
    baseline=y+193+i*183
    f=ImageFont.truetype(str(fn),185)
    label(103,baseline-34,['Original','Refined'][i],36,False,['#4b4b51','#304df4'][i])
    for k,c in enumerate('CceagSs369Q5'):
        d.text((435+174*k,baseline),c,font=f,anchor='ms',fill='#17171b')
im.save(dest.parent/'Assets'/'Comparison.png')
im.resize((1270,820),Image.Resampling.LANCZOS).save('compare.png')
