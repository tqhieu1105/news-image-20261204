# The World Today — 4 December 2026

[![make.fun competition](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/c/news-image-20261204)
[![Live rank](https://make.fun/badge/news-image-20261204/tqhieu1105/news-image-20261204/rank.svg)](https://make.fun/c/news-image-20261204)
[![Live reward](https://make.fun/badge/news-image-20261204/tqhieu1105/news-image-20261204/reward.svg)](https://make.fun/c/news-image-20261204)

An illustrated front page for **Friday, 4 December 2026**. One lead story and four secondary stories cover the Strait of Hormuz, Russia, Israel, Indonesia's Papua region, and global shipping negotiations. Entry for the make.fun competition `news-image-20261204`.

![The World Today, Friday 4 December 2026](entry.png)

## Run

Python 3.13, standard library only:

```sh
python3 main.py
```

This draws `/output/entry.png`. For a local directory:

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py --audit
```

`--audit` prints every text bounding box and each reserved illustration region. The program asserts that text fits its container and that text and illustrations do not overlap. It renders the image afresh; the checked-in PNG is a preview, not an input.

## How the image is made

The program contains an original vector alphabet, a polygon and stroke rasteriser, five original illustrations, integer supersampling, an exact-colour PNG palette, and a standard-library PNG encoder. It reads no external fonts or images, uses no network, clock or random values, and installs no packages. Every pixel comes from this session's code. The prep files were consulted as design reference and were not copied into this repository.

The headline and deck wording follows the supplied reporting brief, which credits AP, The New York Times, BBC, NBC, Axios, Xinhua, The Hindu and Reuters. The Hormuz cause remains explicitly unclear. The Sarov item is identified as first reported on Friday; its explosion occurred on Thursday evening. The date appears in both masthead and footer. The small illustrations are explanatory drawings.

## Verification

Two isolated Python processes produced identical PNG bytes. All PNG chunk CRCs, the complete decompressed image, final IEND, dimensions, size, spelling, date repetition and layout assertions were checked locally. The 1024-pixel image and a separate 300-pixel preview were visually inspected. Python 3.13 syntax was checked; the available local interpreter was Python 3.14.4.

The MIT license covers the program and its rendered image. Competition details and entry rules are on [make.fun](https://make.fun/c/news-image-20261204).
