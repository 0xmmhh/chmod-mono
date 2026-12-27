<h1 align="center">Chmod Mono</h1>

<p align="center">A monospace font that shows Unix permissions under each octal digit.</p>

<p align="center">
  <img src="docs/permissions.gif" width="460" alt="754 shows rwx for the owner, r-x for the group and r-- for others. Typing 644 changes the labels to rw-, r-- and r--.">
</p>

<p align="center">
  <a href="demo.html">Offline demo</a> · <a href="ChmodMono.mp4">Watch the demo (8.8s)</a> · <a href="docs/technical.md">How it works</a>
</p>

Read the labels from left to right for **owner**, **group** and **others**. Each digit stays one cell wide. Copy `chmod 754 run.sh` and you get the original command.

## Choose a font

| Download | App | Labels |
| --- | --- | --- |
| [Chmod Mono](dist/ChmodMono.zip) | Editors | Color, only after `chmod` |
| [Chmod Mono Loose](dist/ChmodMonoLoose.zip) | iTerm2 | Color, including bare modes |
| [Chmod Mono Terminal](dist/ChmodMonoTerminal.zip) | Rex | Monochrome, keeps ANSI colors |

Unzip the download, install the TTF, select it in your app and enable ligatures and contextual alternates (`calt`). In **iTerm2**, turn off **Settings → General → Magic → GPU rendering** to keep digits full-size and in color.

Loose and Terminal also annotate `HTTP 404`. All three fonts show special bits in modes like `4755` and `1777`.

[Web font](dist/ChmodMono.woff2) · [More samples](samples.nu) · [Build and tests](docs/technical.md#build) · Based on [DM Mono](OFL.txt) under SIL OFL 1.1
