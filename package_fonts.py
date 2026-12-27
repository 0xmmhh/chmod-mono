"""Package the built fonts for desktop installation and web use."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from fontTools.ttLib import TTFont

out = Path('dist')
out.mkdir(exist_ok=True)
for stem in ('ChmodMono', 'ChmodMonoLoose', 'ChmodMonoTerminal'):
    font = Path(stem + '.ttf')
    with ZipFile(out / (stem + '.zip'), 'w', compression=ZIP_DEFLATED) as archive:
        archive.write(font, font.name.lower())
        archive.write('OFL.txt', 'ofl.txt')

web = TTFont('ChmodMono.ttf', recalcTimestamp=False)
web.flavor = 'woff2'
web.save(out / 'ChmodMono.woff2')
