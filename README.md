# Chmod Mono

Type `chmod 754 run.sh`. The digits stay in place, with **rwx**, **r-x** and **r--** underneath. Green marks the owner, purple the group and orange everyone else. Copying gives you the original text.

[Watch the five-second demo](ChmodMono.mp4) · [Download the font](ChmodMono.ttf)

## Try it

Download and open demo.html locally in Chrome or Firefox. It embeds the font and works offline. Edit the text and toggle the checkbox. For other apps install ChmodMono.ttf, select Chmod Mono and enable contextual alternates (calt). Try 32 px or larger. Use a single text style for the whole number. Some editors split the text or disable shaping, and monochrome renderers may omit the colors.

This prototype recognizes three ASCII octal digits with no adjoining ASCII digit in the same shaping run. It also labels unrelated numbers such as 404. Four-digit modes and symbolic syntax are outside its scope. The labels show the three permission bit triplets only.

## Build and test

Use Python 3.11+, Pillow with RAQM and FreeType color support, and FFmpeg with libx264 for video.

```sh
python -m pip install -r requirements.txt
python build.py
python test.py
python render.py
```

The build adds OpenType contextual substitutions and COLR/CPAL layers to DM Mono. The HarfBuzz tests check glyph selection and advances for 512 modes. The film uses the actual TTF and an original synthesized keystroke track.

Chmod Mono is derived from DM Mono under SIL OFL 1.1 (OFL.txt). Montserrat is used for film titles (Montserrat-OFL.txt).
