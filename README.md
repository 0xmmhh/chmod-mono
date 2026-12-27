# Chmod Mono

An OpenType monospace font that annotates numeric Unix permissions. Type `chmod 754 run.sh` to see **rwx**, **r-x** and **r--** under the digits. The underlying text and cell widths stay unchanged.

[Main font](ChmodMono.ttf) · [Terminal fallback](ChmodMonoLoose.ttf) · [Offline demo](demo.html) · [Original five-second clip](ChmodMono.mp4)

## 1.101 · Dark terminal contrast

Only the annotation strokes are heavier. Digit outlines and 600-unit advances are unchanged. Both fonts default to a brighter green, violet and orange for dark backgrounds. Palette 1 supports light backgrounds in apps with palette selection. The offline demo has a light-background switch.

**iTerm2 + Nushell** — use Chmod Mono Loose first. A user test of 1.100 showed labels with Loose, including the ANSI example. The main variant did not show labels in that setup. The exact cause and native behavior of 1.101 are unverified. If a terminal shapes the number separately, a font cannot see the earlier command. Loose can therefore label unrelated numbers too.

In Nushell, print test strings with:

```nu
print 'chmod 754 run.sh'
print 'chmod 4755 tool'
print 'chmod 1777 tmp'
print $"(ansi blue)chmod(ansi reset) 755 script.sh"
print 'HTTP 404'
```

## Try it safely

Open the downloaded demo.html locally or install ChmodMono.ttf, replace any older copy, restart your editor and select **Chmod Mono**. Enable contextual alternates (calt). Try 32–40 px first. Small labels need more space than ordinary terminal text.

Print sample strings in a POSIX shell without touching files.

```sh
printf '%s\n' 'chmod 754 run.sh' 'chmod 0755 bin' 'chmod 4755 tool' 'chmod 2755 dir' 'chmod 1777 tmp' 'chmod 4600 key' 'HTTP 404' '755'
```

| Mode | Owner (green) | Group (purple) | Others (orange) |
| --- | --- | --- | --- |
| 754 | rwx | r-x | r-- |
| 0755 | rwx | r-x | r-x |
| 4755 | rws | r-x | r-x |
| 2755 | rwx | r-s | r-x |
| 1777 | rwx | rwx | rwt |
| 4600 | rwS | --- | --- |

The first digit stays plain in four-digit modes. Its bits are reflected in the last position of each permission triplet, following ls -l notation. Lowercase s/t means the execute bit is set. Uppercase S/T means it is clear. The font describes the written mode only. It never inspects the filesystem.

## Matching and limits

- **Chmod Mono** uses calt to recognize lowercase chmod, one to four ASCII spaces, optionally one of -R, -v, -c or -- followed by one space, and three or four octal digits. Bare 755 and HTTP 404 remain plain. Basic ASCII boundary checks reject partial numbers. This is a glyph pattern, so comments or quoted commands can still match. Tabs, combined flags and symbolic modes are outside this version.
- **Chmod Mono Loose** recognizes standalone octal modes even when styling separates the command from its argument. HTTP 404 will also receive labels. In the main font, use ss01 with calt off for the same behavior.
- Both variants need a renderer that shapes several characters together. Separate cells, missing contextual substitutions or disabled ligatures can prevent labels. COLR v0 and CPAL provide color. Outlines include a single-color fallback.

## Verification

The build was checked with HarfBuzz against Python stat.filemode for 512 three-digit and 4096 four-digit spellings, including leading zeroes. The two sets overlap. Tests also cover glyph widths, invalid inputs and disabled calt.

Observed in headless Chromium at 40 px using the webfont, without terminal ligature extensions:

| Renderer | Result |
| --- | --- |
| CodeMirror 5.65.21, plain text and shell mode | Labels appeared, HTTP 404 stayed plain |
| xterm.js 6.0.0, single style | Labels appeared, HTTP 404 stayed plain |
| xterm.js 6.0.0, ANSI-colored command | Main font lost context. Loose restored labels and also marked HTTP 404 |

These checks do not establish native terminal, VS Code or macOS compatibility.

## Build

Use Python 3.11+ and run from the project root.

```sh
python -m pip install -r requirements.txt
python build.py
python test.py
```

build.py generates both fonts and embeds the main font into demo.template.html to create demo.html. For the original promo, render.py needs FFmpeg with libx264 and Pillow with RAQM and FreeType color support. The historical clip shows the original three-digit subset.

Chmod Mono and Chmod Mono Loose derive from DM Mono under SIL OFL 1.1 (OFL.txt). The title font Montserrat has its own license (Montserrat-OFL.txt).
