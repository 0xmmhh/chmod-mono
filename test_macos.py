"""Run from the repository root after build.py. Pass a directory for comparison PNGs."""
from pathlib import Path
from subprocess import check_output, run
import sys
import tempfile

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, ImageChops

out = Path(sys.argv[1] if len(sys.argv) > 1 else 'comparisons')
out.mkdir(exist_ok=True)
versions = {'1.100': '961452a', '1.101': '9af6ff9', 'Local': None}


starts = [6, 6, 6, 7, 7, 7, 7, 10, 5, 0]


def verify(im, size, loose, monochrome=False):
    # At 2x, each cell spans 1.2 * size pixels. Check each label separately.
    for row, start in enumerate(starts):
        baseline = (2.5 + 3.2 * row) * size
        for role in range(3):
            x = (1 + 1.2 * (start + role)) * size
            region = im.crop((round(x), round(baseline + 1),
                              round(x + 1.2 * size), round(baseline + .65 * size)))
            colored = any(max(rgb) - min(rgb) > 24 for _, rgb in region.getcolors(region.width * region.height))
            expected = row < 8 or loose
            if monochrome:
                ink = region.convert('L').getextrema()[1] > 45
                assert ink == expected, (row, role, size, loose)
            assert colored == (expected and not monochrome), (row, role, size, loose)


def compare_transforms(render, path, tmp, title, panel, column):
    # Diagnose the 18 pt Retina case separately. A future CoreText fix for
    # scaling color glyphs via the text matrix should not fail the font tests.
    png = Path(tmp) / 'matrix.png'
    run([render, path, '18', png, 'matrix'], check=True)
    pixels = Image.open(png).convert('RGBA')
    raw = pixels.crop((0, 0, 420, 48))
    masked = Image.new('RGBA', raw.size, '#dddddd')
    masked.putalpha(raw.getchannel('A'))
    control = pixels.crop((0, 48, 420, 96))
    flipped = pixels.crop((0, 96, 420, 144))
    x = 170 + column * 420
    draw = ImageDraw.Draw(panel)
    draw.text((x+10, 12), title, fill='#b9c5dc', font=ImageFont.load_default(size=17))
    for row, sample in enumerate([raw, masked, control, flipped]):
        panel.paste(sample, (x, 40 + row * 48), sample)
    for name, sample in [('text matrix', raw), ('context', control), ('flipped', flipped)]:
        alpha = sample.getchannel('A').point(lambda a: 255 if a > 64 else 0)
        heights = []
        for i in [0, 4]:
            cell = alpha.crop((10 + 22*i, 0, 32 + 22*i, 34))
            _, top, _, bottom = cell.getbbox()
            heights.append(bottom - top)
        print(title, name, '8 and 7 heights (px):', heights)
        if name != 'text matrix':
            assert abs(heights[0] - heights[1]) <= 2


probe = Image.new('RGB', (170 + 420 * len(versions), 242), '#14191f')
for row, label in enumerate(['Text matrix 2x', 'Same, alpha only', 'Context 2x', 'Flipped context 2x']):
    ImageDraw.Draw(probe).text((12, 55 + 48*row), label, fill='#b9c5dc', font=ImageFont.load_default(size=16))


with tempfile.TemporaryDirectory() as tmp:
    render = Path(tmp) / 'render'
    run(['swiftc', 'test_macos.swift', '-o', render], check=True)
    for variant in ('ChmodMono', 'ChmodMonoLoose'):
        filename = variant + '.ttf'
        with TTFont(filename) as face:
            version = face['name'].getDebugName(5).removeprefix('Version ')
        for size in (12, 18, 24, 36):
            images = []
            for title, rev in versions.items():
                path = Path(filename)
                if rev:
                    path = Path(tmp) / (rev + filename)
                    path.write_bytes(check_output(['git', 'show', f'{rev}:{filename}']))
                if variant.endswith('Loose') and size == 18:
                    compare_transforms(render, path, tmp, title if rev else version, probe, len(images))
                png = Path(tmp) / 'render.png'
                command = [render, path, str(size), png]
                run(command + ['direct'], check=True)
                verify(Image.open(png).convert('RGB'), size, variant.endswith('Loose'))
                run(command, check=True)
                im = Image.open(png).convert('RGB')
                verify(im, size, variant.endswith('Loose'))
                images.append(im)
            if variant.endswith('Loose'):
                for flags in (['direct'], []):
                    run([render, 'ChmodMonoTerminal.ttf', str(size), png, *flags], check=True)
                    mono = Image.open(png).convert('RGB')
                    verify(mono, size, True, monochrome=True)
                mono.save(out / f'ChmodMonoTerminal-{size}.png')

            # Ignore the annotation area when comparing digit ink with 1.100.
            for row in range(10):
                y = round((2.5 + 3.2 * row) * size)
                box = (0, y - round(1.55 * size), im.width, y)
                if variant.endswith('Loose'):
                    # CoreText antialiases monochrome outlines differently.
                    start = starts[row]
                    for i in range(start, start + 3):
                        x = round((1 + i * 1.2) * size)
                        cell = (x, box[1], x + round(size * 1.2), y)
                        bounds = [img.crop(cell).convert('L').point(
                            lambda a: 255 if a > 80 else 0).getbbox() for img in (images[-1], mono)]
                        assert all(bounds) and all(abs(a-b) <= tol for (a,b),tol in zip(zip(*bounds), (2,1,2,1))), (size, row, bounds)
                for other in images[1:]:
                    assert not ImageChops.difference(images[0], other).crop(box).getbbox(), (variant, size, row)
            print(variant, size, '1.101 matches working tree:', images[1] == images[2])
            panel = Image.new('RGB', (3*im.width, im.height+60), '#16181f')
            draw = ImageDraw.Draw(panel)
            for i, (title, im) in enumerate(zip(versions, images)):
                x = i * im.width
                panel.paste(im, (x, 60))
                if title == "Local":
                    title = version
                draw.text((x+size, 17), f'{variant}  /  {title}  /  {size} pt',
                          font=ImageFont.load_default(size=17), fill='#b9c5dc')
                if i:
                    draw.line((x, 0, x, panel.height), fill='#414656')
            panel.save(out / f'{variant}-{size}.png')
probe.save(out / 'retina-transforms.png')
