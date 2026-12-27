"""Check shaping, label contents and cell widths against Python's stat.filemode."""
from pathlib import Path
import stat

import uharfbuzz as hb
from fontTools.ttLib import TTFont

tt = TTFont('ChmodMono.ttf')
font = hb.Font(hb.Face(Path('ChmodMono.ttf').read_bytes()))
colors = tt['COLR'].ColorLayers


def shape(text, **features):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, features)
    assert len(buf.glyph_infos) == len(text), text
    assert all(p.x_advance == 600 for p in buf.glyph_positions), text
    labels = []
    for i, g in enumerate(buf.glyph_infos):
        name = tt.getGlyphName(g.codepoint)
        if name not in colors:
            continue
        base, bits = colors[name]
        assert base.name == tt.getBestCmap()[ord(text[i])]
        assert bits.colorID == len(labels) % 3
        assert bits.name[-1] == text[i]
        val = int(text[i])
        suffix = bits.name[4]
        label = ('r' if val & 4 else '-') + ('w' if val & 2 else '-')
        label += suffix if val & 1 else {'x':'-', 's':'S','t':'T'}[suffix]
        labels.append(label)
    return ''.join(labels)


for size in (3, 4):
    for i in range(8**size):
        s = f'{i:0{size}o}'
        expected = stat.filemode(stat.S_IFREG | i)[1:]
        actual = shape('chmod '+s+' file')
        assert actual == expected, (s,actual,expected)
        assert shape(s, ss01=True) == expected, s
        assert not shape(s), s

for s in ('HTTP 404','HTTP 500','2026','port 443','chmod 12345','chmod 7555.txt',
          'chmod 755a','chmod 7558','chmod 88','chmod 999','chmod 765/','mychmod 777',
          'chmod 8080','chmod +x','chmod 00000','chmod 755.0'):
    assert not shape(s), (s,shape(s))
for prefix in ('sudo chmod ', '/bin/chmod ', 'chmod -R ', 'chmod -- ', 'chmod    ','chmod -v ', 'chmod -c '):
    assert shape(prefix+'0755 foo') == 'rwxr-xr-x',prefix
assert shape('chmod 755 f && chmod 600 g') == 'rwxr-xr-xrw-------'
assert not shape('chmod 755', calt=False)
assert not shape('chmod ') and not shape('755 file')
print('512 + 4096 modes OK, including opt-in ss01, cell widths and negative controls')

tt = TTFont('ChmodMonoLoose.ttf')
font = hb.Font(hb.Face(Path('ChmodMonoLoose.ttf').read_bytes()))
colors = tt['COLR'].ColorLayers
for size in (3, 4):
    for i in range(8**size):
        assert shape(f'{i:0{size}o}') == stat.filemode(stat.S_IFREG | i)[1:]
assert shape('HTTP 404') == 'r-----r--'
for invalid in ('12345', '07558', '7555.txt', 'x755', '2777a', '47777', '47550'):
    assert not shape(invalid), invalid
print('Loose fallback OK')

for file in ('ChmodMono.ttf', 'ChmodMonoLoose.ttf'):
    face = TTFont(file)
    assert face['CPAL'].version == face['COLR'].version == 0
    assert len(face['CPAL'].palettes) == 1
    assert len(face['CPAL'].palettes[0]) == 3
    for name, (base, label) in face['COLR'].ColorLayers.items():
        assert base.colorID == 65535 and label.colorID in range(3)
        assert face['hmtx'][base.name][0] == face['hmtx'][name][0] == 600
        assert face['glyf'][base.name].yMax == face['glyf'][name].yMax
        assert face['glyf'][name].yMin == face['glyf'][label.name].yMin
    for g in face.getGlyphOrder():
        if g.startswith('bits'):
            glyph = face['glyf'][g]
            assert 0 <= glyph.xMin < glyph.xMax <= 600
            assert face['hhea'].descent <= glyph.yMin < glyph.yMax < 0
print('CPAL v0, digit heights, advances and label bounds OK')

# The colorless build must shape and draw exactly the Loose fallback outlines.
terminal = TTFont('ChmodMonoTerminal.ttf')
loose = TTFont('ChmodMonoLoose.ttf')
assert 'COLR' not in terminal and 'CPAL' not in terminal
assert terminal['name'].getDebugName(6) == 'ChmodMonoTerminal-Regular'
for table in ('glyf', 'loca', 'hmtx', 'hhea', 'cmap', 'GSUB', 'post'):
    assert terminal.reader[table] == loose.reader[table], table
print('Terminal outlines, spacing and contextual rules match Loose')


def contrast(color, background):
    def luminance(rgb):
        linear = [(v / 12.92 if v <= .04045 else ((v + .055) / 1.055)**2.4)
                  for v in (channel / 255 for channel in rgb)]
        return sum(a * b for a, b in zip(linear, (.2126, .7152, .0722)))
    a, b = luminance((color.red, color.green, color.blue)), luminance(background)
    return (max(a, b) + .05) / (min(a, b) + .05)


for filename, bg in [('ChmodMono.ttf', (255, 255, 255)), ('ChmodMonoLoose.ttf', (22, 24, 31))]:
    ratios = [contrast(c, bg) for c in TTFont(filename)['CPAL'].palettes[0]]
    assert min(ratios) >= 4.5, (filename, ratios)
    print(filename, 'contrast:', [round(v, 2) for v in ratios])
