# DLI27 Paper Template

LaTeX template for the Deep Learning Indaba 2027 (DLI27) research track.
Accepted papers are published with IJCAI, so papers must follow the official
IJCAI--27 format. This template uses the official IJCAI--27 style files
unchanged and adds a ready-to-fill paper skeleton.

## Files

| File | Purpose | Edit it? |
|---|---|---|
| `dli27.tex` | Your paper. Fill in every `TODO`. | Yes |
| `dli27.bib` | Your references. | Yes |
| `figures/` | Put your figures here. | Yes |
| `ijcai27.sty` | Official IJCAI--27 style. | **No** |
| `named.bst` | Official IJCAI--27 bibliography style. | **No** |

## Getting Started

**Overleaf (recommended):** zip this folder, then *New Project → Upload
Project*. Make sure `dli27.tex` is set as the main document.

**Local:** run

```
pdflatex dli27
bibtex dli27
pdflatex dli27
pdflatex dli27
```

## Review Version vs. Final Version

One switch near the top of `dli27.tex` controls everything:

| | `\camerareadyfalse` (review) | `\camerareadytrue` (after acceptance) |
|---|---|---|
| Authors | Hidden ("Anonymous Submission") | Shown |
| Line numbers | On (required) | Off (required) |
| Acknowledgements and Contribution Statement | Hidden | Shown |

Fill in the author block now; it is only printed in the final version.

## Checklist Before Submitting

- [ ] Page limit respected (check the DLI27 Call for Papers for the exact limits).
- [ ] `\camerareadyfalse` is set and the PDF shows no names, affiliations,
      acknowledgements, or identifying links.
- [ ] Your own earlier work is cited in the third person.
- [ ] Title uses Title Case; abstract is one paragraph of at most 200 words.
- [ ] No changes to margins, fonts, or spacing (no negative `\vspace`, no
      `\small`/`\tiny` around equations).
- [ ] Captions are below figures and tables; figures are readable in black and white.
- [ ] No `??` in the PDF (undefined references or citations).
- [ ] The PDF file properties do not contain author names.

## Checklist for the Final Version

- [ ] `\camerareadytrue` is set (authors shown, line numbers removed).
- [ ] Author list is the same as at submission time.
- [ ] Acknowledgements added (optional).
- [ ] Follow the final page limits given in your acceptance notification.

## Common Problems

- **`Citation ... undefined`**: run `bibtex` and then `pdflatex` twice more.
  On Overleaf, use *Recompile from scratch*.
- **Wrong capitalisation in references**: protect words with braces in
  `dli27.bib`, e.g. `{BERT}` or `{African}`.
- **Strange BibTeX errors**: do not put an at-sign in comments of the
  `.bib` file.

## Help

- IJCAI formatting guidelines and author kit: https://ijcai.org/authors_kit/
- Formatting questions about the IJCAI style: publications@deeplearningindaba.com or comproceedings@ijcai.org
