from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.colorLib.builder import buildCOLR,buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from pathlib import Path
import base64

f=TTFont('DMMono_400Regular.ttf',recalcTimestamp=False)
cm=f.getBestCmap()
digits=[cm[ord(c)] for c in '0123456789']
src=f.getGlyphSet()
def put(name,pen):
    glyph=pen.glyph()
    f['glyf'][name]=glyph
    glyph.recalcBounds(f['glyf'])
    f['hmtx'][name]=(600,glyph.xMin)
def label(p,i):
    for k,c in enumerate('rwx'):
        if i & (4>>k):
            src[c].draw(TransformPen(p,(.322,0,0,.421,9+194*k,-274)))
        else:
            x=41+k*194
            p.moveTo((x,-183));p.lineTo((x,-147));p.lineTo((x+130,-147));p.lineTo((x+130,-183));p.closePath()
layers={}
for i,d in enumerate(digits[:8]):
    p=TTGlyphPen(None)
    label(p,i)
    put('bits'+str(i),p)
    for j in range(3):
        name=f'mode{j}{i}'
        p=TTGlyphPen(None)
        src[d].draw(p)
        label(p,i)
        put(name,p)
        layers[name]=[(d,65535),('bits'+str(i),j)]
f['COLR']=buildCOLR(layers,version=0)
f['CPAL']=buildCPAL([[(.02,.58,.40,1.),(.45,.32,.94,1.),(.89,.30,.08,1.)]])
rules=['languagesystem DFLT dflt;','languagesystem latn dflt;','@oct=['+' '.join(digits[:8])+'];','@num=['+' '.join(digits)+'];']
for j in range(3):
    rules+=['@m%d=['%j+' '.join(f'mode{j}{i}' for i in range(8))+'];',f'lookup L{j} {{ sub @oct by @m{j}; }} L{j};']
rules+=["feature calt {","ignore sub @num @oct' @oct' @oct', @oct' @oct' @oct' @num;","sub @oct' lookup L0 @oct' lookup L1 @oct' lookup L2;","} calt;"]
addOpenTypeFeaturesFromString(f,'\n'.join(rules),tables=['GSUB'])
for rec in f['name'].names:
    v={1:'Chmod Mono',2:'Regular',3:'Chmod Mono 1.001',5:'Version 1.001',4:'Chmod Mono Regular',6:'ChmodMono-Regular',16:'Chmod Mono',17:'Regular'}.get(rec.nameID)
    if v:rec.string=v.encode(rec.getEncoding())
f['head'].fontRevision=1.001
f.save('ChmodMono.ttf')
data=base64.b64encode(Path('ChmodMono.ttf').read_bytes()).decode()
Path('demo.html').write_text("""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Chmod Mono</title>
<style>@font-face{font-family:Chmod;src:url(data:font/ttf;base64,"""+data+""")}body{max-width:900px;margin:12vh auto;padding:5vw;background:#f4f5f2;color:#1b2223;font:18px system-ui}textarea{display:block;color:inherit;width:100%;margin:1em 0;background:none;border:0;font:clamp(20px,5.1vw,64px)/1.65 Chmod;font-feature-settings:"calt" 1}input:not(:checked)~textarea{font-feature-settings:"calt" 0}</style>
<h1>Chmod Mono</h1><input checked type=checkbox id=on><label for=on> Show permissions</label>
<textarea spellcheck=false rows=5>chmod 754 run.sh
chmod 644 notes
chmod 600 key</textarea>
Edit the numbers. Green = owner, purple = group, orange = others.<br>Any three octal digits can trigger the labels, even outside chmod.""")
