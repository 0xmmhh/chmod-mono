# How Chmod Mono works

## Matching and limits

- **Chmod Mono** uses calt to recognize lowercase chmod, one to four ASCII spaces, optionally one of -R, -v, -c or -- followed by one space, and three or four octal digits. Bare 755 and HTTP 404 remain plain. Basic ASCII boundary checks reject partial numbers. This is a glyph pattern, so comments or quoted commands can still match. Tabs, combined flags and symbolic modes are outside this version.
- **Chmod Mono Loose** recognizes standalone octal modes even when styling separates the command from its argument. HTTP 404 will also receive labels. In the main font, use ss01 with calt off for the same behavior.
- **Chmod Mono Terminal** uses the same rules, outlines and spacing as Loose, including the HTTP 404 match. It omits COLR and CPAL so the terminal controls text color.
- All variants need a renderer that shapes several characters together. Separate cells, missing contextual substitutions or disabled ligatures can prevent labels. COLR v0 and CPAL provide color. Outlines include a single-color fallback.

## Terminal compatibility

- iTerm2 3.7.10 on macOS 26.6.2: Loose at 18 pt showed full-size colored labels after disabling [GPU rendering](https://iterm2.com/documentation-preferences-general.html). This setting affects the entire app.
- Rex 1.0.1: Terminal at 14.5 pt preserved punctuation, spacing and ANSI colors. Loose showed oversized punctuation and lost ANSI colors.
- Apple Terminal and Herdr: visual support remains unverified.

Use `nu --no-config-file samples.nu` from the repository root to print [test strings](../samples.nu) without changing permissions.

## Verification

The build was checked with HarfBuzz against Python stat.filemode for 512 three-digit and 4096 four-digit spellings, including leading zeroes. The two sets overlap. Tests also cover glyph widths, invalid inputs and disabled calt.

Observed in headless Chromium at 40 px using the webfont, without terminal ligature extensions:

| Renderer | Result |
| --- | --- |
| CodeMirror 5.65.21, plain text and shell mode | Labels appeared, HTTP 404 stayed plain |
| xterm.js 6.0.0, single style | Labels appeared, HTTP 404 stayed plain |
| xterm.js 6.0.0, ANSI-colored command | Main font lost context. Loose restored labels and also marked HTTP 404 |

### Native macOS rendering

On macOS 26.6.2 (arm64), both variants of 1.100, 1.101 and 1.102 rendered full-size digits with colored annotations at 12, 18, 24 and 36 pt on a dark bitmap with the graphics context scaled by 2×. CTLineDraw produced pixel-identical images for 1.101 and 1.102 at every tested size. Both CTLineDraw and CTFontDrawGlyphs preserved color.

At 18 pt on a 2× display, scaling the text matrix instead of the graphics context reproduced the small digits across all three Loose versions. The ink above the baseline measured 13 px for the annotated 7 and 26 px for the plain 8. Scaling the context gave 25 and 26 px respectively. Drawing only the alpha mask in the foreground color also reproduced the loss of color.

This matches two steps in the [iTerm2 3.7.10 Metal renderer](https://github.com/gnachman/iTerm2/blob/v3.7.10/sources/MetalRenderer/Glue/iTermCharacterSource.m#L766-L784). It applies Retina scaling through the text matrix for non-emoji glyphs and [packs alpha channels](https://github.com/gnachman/iTerm2/blob/v3.7.10/sources/MetalRenderer/Glue/iTermCharacterSource.m#L946-L975) in monochrome mode. The test generates `retina-transforms.png` to compare these operations in isolation. It does not run Metal or detect the renderer in a live session.

When CoreText shaped the argument `755` separately, Loose annotated it and the main font left it plain. This reproduces the effect of losing the command context. It does not establish how iTerm2 split the original line.

After building, run `python test_macos.py comparisons` on macOS with Swift, Pillow 10.1+ and local Git history for 961452a and 9af6ff9. The test loads each font file in a separate process without installing it. It checks substitutions, cell advances, label color and digit ink, then writes side-by-side PNGs. The final row isolates the argument.

## Build

Use Python 3.11+ and run from the project root.

```sh
python -m pip install -r requirements.txt
python build.py
python test.py
python package_fonts.py
```

`package_fonts.py` creates three desktop ZIPs and the main WOFF2 in `dist/`. The main font uses darker labels on light backgrounds as of 1.103. Loose retains its bright palette.

`build.py` generates all three fonts and embeds the main font into demo.template.html to create demo.html. For the original promo, render.py needs FFmpeg with libx264 and Pillow with RAQM and FreeType color support. The historical clip shows the original three-digit subset.

The video uses Montserrat under its [own license](../Montserrat-OFL.txt).
