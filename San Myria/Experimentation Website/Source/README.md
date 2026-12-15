# San Myria Pro

Open ../index.html to explore the original SF Pro Display and Myriad Pro blend. Keep outlines.js beside index.html and `San Myria Pro.ttc` in the parent San Myria folder. The outlines.js file contains corresponding outline points and advance widths for all three weights. If the browser blocks local file access, choose the collection when prompted. The 50/50 mix shows the starting point before manual refinements.

Run `python3 mixer.py` in this folder to regenerate just the site from panel.html. The site uses the finished fonts for its interface. The midpoint fonts and Comparison.png are optional.

## Rebuilding on macOS

Keep the original outline data in `../outlines.js`. It contains the outline pairs for the three weights. The build also reads the Apple logo from `/Library/Fonts/SF-Pro.ttf`. The comparison PNG uses Helvetica Neue from macOS for its labels.

To regenerate the fonts, preview and comparison, run these commands from this Source folder. Rebuilding replaces those outputs. The original mixer and its PNG are left untouched.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python rebuild.py
```

The build was tested with Python 3.12. Edit adjust.py to tune the stroke endings in units of 1/2000 of capital height. Each width tuple lists Regular, Semibold and Bold in order. The Q uses the diagonal from the SF Pro Display outline joined to the blended O. The 5 has a single angled cut flowing into a new lower curve.

The fonts cover printable ASCII, a nonbreaking space, smart quotes, two dashes, an ellipsis and the Apple logo. They use the mixer's interpolated advance widths without a separate kerning table. The family name is San Myria Pro.
