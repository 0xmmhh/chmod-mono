"""Generate Chmod Mono and its standalone preview from DM Mono."""
import base64
import pathops
from pathlib import Path
from string import ascii_letters, digits

from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

FONT = 'ChmodMono.ttf'
VERSION = '1.103'
f = TTFont('DMMono_400Regular.ttf', recalcTimestamp=False)
cm = f.getBestCmap()
src = f.getGlyphSet()
layers = {}


def names(chars):
    return ' '.join(cm[ord(c)] for c in chars)


def put(name, pen):
    glyph = pen.glyph()
    f['glyf'][name] = glyph
    glyph.recalcBounds(f['glyf'])
    f['hmtx'][name] = (600, glyph.xMin)


def permissions(value, suffix):
    letters = ['r' if value & 4 else '-', 'w' if value & 2 else '-']
    return ''.join(letters) + (suffix if value & 1 else suffix.upper() if suffix != 'x' else '-')


def heavier_letter(c):
    # Expand only the permission outlines. Digit contours and advances stay intact.
    sy = .32 if c.isupper() or c == 't' else .421
    path = pathops.Path()
    src[cm[ord(c)]].draw(TransformPen(path.getPen(), (.322, 0, 0, sy, 0, 0)))
    edge = pathops.Path(path)
    edge.stroke(6, pathops.LineCap.BUTT_CAP, pathops.LineJoin.BEVEL_JOIN, 2)
    return pathops.op(path, edge, pathops.PathOp.UNION, clockwise=True)


letters = {c: heavier_letter(c) for c in 'rwxstST'}


def draw_label(pen, label):
    for k, c in enumerate(label):
        if c == '-':
            x = 41 + k * 194
            pen.moveTo((x, -186))
            pen.lineTo((x, -144))
            pen.lineTo((x+130, -144))
            pen.lineTo((x+130, -186))
            pen.closePath()
        else:
            letters[c].draw(TransformPen(pen, (1, 0, 0, 1, 9+194*k, -274)))


rules = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;',
         '@oct = [' + names('01234567') + '];',
         '@word = [' + names(ascii_letters + digits + '_.-') + '];',
         '@tail = [' + names(ascii_letters + digits + '_./-') + '];']
for role in range(3):
    for suffix in ('x', 't' if role == 2 else 's'):
        group = f'R{role}{suffix}'
        variants = []
        for i in range(8):
            digit = cm[ord(str(i))]
            label = permissions(i, suffix)
            bits = f'bits{suffix}{i}'
            if bits not in f['glyf']:
                p = TTGlyphPen(None)
                draw_label(p, label)
                put(bits, p)
            mode = f'mode{role}{suffix}{i}'
            p = TTGlyphPen(None)
            src[digit].draw(p)
            draw_label(p, label)
            put(mode, p)
            layers[mode] = [(digit, 65535), (bits, role)]
            variants.append(mode)
        rules.append(f'lookup {group} {{ sub @oct by [{" ".join(variants)}]; }} {group};')

f['COLR'] = buildCOLR(layers, version=0)
def palette(*colors):
    return [tuple(channel / 255 for channel in bytes.fromhex(rgb)) + (1.0,) for rgb in colors]


# Keep the single CPAL v0 palette layout used by 1.100.
f['CPAL'] = buildCPAL([palette('007550', '6435CC', 'B43C09')])


def feature(tag, prefixes):
    rules.append(f'feature {tag} {{')
    for prefix in prefixes:
        # The leading special digit stays unchanged. Only the last three digits
        # are replaced. Reject extra digits and partial command names.
        for flags in [*range(8), None]:
            lookbehind = prefix + ('' if flags is None else names(str(flags)) + ' ')
            target = lookbehind + "@oct' @oct @oct"
            rules.append(f'ignore sub @word {target}, {target} @tail;')
            ops = []
            for j, spec in enumerate('sst'):
                suffix = spec if (flags or 0) & (4 >> j) else 'x'
                ops.append(f"@oct' lookup R{j}{suffix}")
            rules.append('sub ' + lookbehind + ' '.join(ops) + ';')
    rules.append(f'}} {tag};')


prefixes = [names('chmod' + ' '*n + option + ' '*m) + ' '
            for n in range(1, 5)
            for option, m in [('', 0), ('-R', 1), ('-v', 1), ('-c', 1), ('--', 1)]]
base_rules = rules.copy()
feature('calt', prefixes)
feature('ss01', [''])
addOpenTypeFeaturesFromString(f, '\n'.join(rules), tables=['GSUB'])
for rec in f['name'].names:
    v = {1:'Chmod Mono', 2:'Regular', 3:'Chmod Mono '+VERSION, 5:'Version '+VERSION,
         4:'Chmod Mono Regular', 6:'ChmodMono-Regular', 16:'Chmod Mono', 17:'Regular'}.get(rec.nameID)
    if v:
        rec.string = v.encode(rec.getEncoding())
f['head'].fontRevision = float(VERSION)
f.save(FONT)
data = base64.b64encode(Path(FONT).read_bytes()).decode()
Path('demo.html').write_text(Path('demo.template.html').read_text().replace('FONT_DATA', data))

# Fallback for terminals that isolate arguments and expose no stylistic sets.
f['CPAL'] = buildCPAL([palette('54E4AF', 'BEA5FF', 'FF9B64')])
rules = base_rules
feature('calt', [''])
addOpenTypeFeaturesFromString(f, '\n'.join(rules), tables=['GSUB'])
for rec in f['name'].names:
    if rec.nameID in (1, 3, 4, 6, 16):
        rec.string = rec.toUnicode().replace('Chmod Mono','Chmod Mono Loose').replace(
            'ChmodMono-Regular','ChmodMonoLoose-Regular').encode(rec.getEncoding())
f.save('ChmodMonoLoose.ttf')

# Some renderers treat every character in a COLR font as a color image.
# Use the complete fallback outlines and let the terminal choose the ink.
del f['COLR'], f['CPAL']
for rec in f['name'].names:
    if rec.nameID in (1, 3, 4, 6, 16):
        rec.string = rec.toUnicode().replace('Loose', 'Terminal').encode(rec.getEncoding())
f.save('ChmodMonoTerminal.ttf')
