import uharfbuzz as hb
from fontTools.ttLib import TTFont
f=TTFont('ChmodMono.ttf')
font=hb.Font(hb.Face(open('ChmodMono.ttf','rb').read()))
def shape(s):
    buf=hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(font,buf)
    assert all(p.x_advance==600 for p in buf.glyph_positions)
    return [f.getGlyphName(g.codepoint) for g in buf.glyph_infos if f.getGlyphName(g.codepoint).startswith('mode')]
for i in range(512):
    s=f'{i:03o}'
    assert shape('chmod '+s+' file')==shape(s)==[f'mode{j}{n}' for j,n in enumerate(s)],s
for s in ('47','1755','0755','985','12345','8576'):
    assert not shape(s)
print('512 modes OK')
