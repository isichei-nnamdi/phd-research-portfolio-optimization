NGX CHARACTERISATION POSTER  (gemini LaTeX template)
====================================================
Original: IndabaX Nigeria 2026 HTML/CSS poster by Nnamdi A. Isichei.
Converted to the gemini beamer-poster template for the Deep Learning Indaba.

COMPILE
-------
Engine: XeLaTeX (or LuaLaTeX).  On Overleaf: Menu -> Compiler -> XeLaTeX.
    xelatex poster
(No bibliography pass needed.)

WHY IT COMPILES ANYWHERE
------------------------
Fonts Lato + Raleway are bundled in ./fonts/ and loaded by the patched
beamerthemegemini.sty (Path=fonts/). No system font install required.

FILES
-----
poster.tex                  the poster source
beamerthemegemini.sty       gemini theme, patched for local fonts
beamercolorthememiva.sty    custom colour theme matching your Miva palette
fonts/                      Lato + Raleway (.ttf)
charts/chart1..5.pdf        your five SVG charts, converted to vector PDF
assets/                     PLACEHOLDER logos + QR -> replace with your own

REPLACE BEFORE PRINTING
-----------------------
- assets/miva_logo.png, assets/indabax-logo.png   (currently placeholders)
- assets/dataset_qrcode.png                        (currently a placeholder)

NOTES
-----
- Venue labels: footer reads "Proceedings of IndabaX Nigeria 2026"
  (publication) and "Presented at the Deep Learning Indaba, Lagos".
  Adjust in the \footercontent line if you prefer different wording.
- Charts are vector PDFs converted from your exact SVGs. To edit a chart,
  edit the SVG and re-run:  python3 -c "import cairosvg;
  cairosvg.svg2pdf(url='charts/chartN.svg', write_to='charts/chartN.pdf')"
- Typography follows the gemini template (Raleway/Lato), not the original
  Cormorant/Barlow. Say the word if you want Cormorant restored for the title.

ENRICHMENT (from PMLR Vol. 319 paper)
-------------------------------------
- "Methodology & Key Equations" zone: the five analytical layers formalised
  (log returns; Jarque-Bera; GARCH(1,1) + half-life; volume CV + episodicity;
  Pearson rho; ADF + lag-1 autocorrelation). Colour-coded to the finding cards.
  This also surfaces the weak-form EFFICIENCY dimension (mean rho1 = +0.032;
  8 stocks |rho1| > 0.10, 7 momentum / WAPCO reversal).
- "Selected References" band: 12 key citations from the paper.
- Block-body font set to \small so all content fits one A0 page.
