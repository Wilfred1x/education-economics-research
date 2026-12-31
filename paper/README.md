# Manuscripts & Publications (Platform v5.2.5)

**Author:** Wilfred Assolloh  
**Affiliation:** Bunker Hill Community College  
**Contact:** wilfred.assolloh@bhcc.edu  
**Status:** Unpublished Working Paper (v4.0 empirical model, v5.2 disclosures)

## Current publications

The current academic series consists of three complementary documents. Each document is available as a PDF and as an editable DOCX file in `paper/output/`.

| Document | PDF | Editable DOCX | Purpose |
|---|---|---|---|
| Executive Research Brief | `paper/output/executive_research_brief.pdf` | `paper/output/executive_research_brief.docx` | Two-page overview for readers who need the question, sample, and principal findings quickly |
| Main Academic Working Paper | `paper/output/main_working_paper.pdf` | `paper/output/main_working_paper.docx` | Full manuscript with the required 12-section academic structure |
| Technical and Statistical Appendix | `paper/output/technical_appendix.pdf` | `paper/output/technical_appendix.docx` | Complete tables, robustness evidence, and reproducibility notes |

Rebuild all six files from verified repository outputs:

```bash
python3 scripts/14_build_academic_publications.py
```

Maintainable sources:

- `paper/publications/academic.css` — academic PDF stylesheet
- `paper/publications/html_docs.py` — HTML sources for the three documents
- `paper/publications/html_to_docx.py` — editable DOCX conversion from the same HTML sources
- `paper/publications/figures.py` — print-oriented figures
- `scripts/14_build_academic_publications.py` — reproducible build entry point

The build reads committed statistical outputs. It does not re-estimate models or alter the website.

- **Corresponding statistical release:** platform **v5.2.5** (unchanged v5.2.4 estimates), manuscript **v4.0.0**, datasets `data/processed/v4/platform_data_v4.json` and `web-react/src/data/platform_data_v4.json`
- **Interactive Web Platform:** https://wilfred1x.github.io/education-economics-research/
- **GitHub repository:** https://github.com/Wilfred1x/education-economics-research

The current working paper reports the primary `+9.94%` associate-versus-some-college association, the `+9.79%` weeks-worked companion, the `+9.81%` hourly association, and the `+7.44%` full-time/full-year association, with verified confidence intervals.

## Archive

Superseded publication files are retained for provenance and are not the current series:

- `paper/archive/manuscript_v1.0.md`: superseded v1.0 Markdown draft
- `paper/archive/manuscript_v4.html`: superseded v4 HTML manuscript source
- `paper/archive/ma_education_earnings_manuscript_v4.pdf`: superseded working-paper PDF
- `paper/archive/MA_Research_Brief_1_AA_vs_Some_College.pdf`: superseded research-brief PDF

Public Google Drive copies of the current publications:

- Executive Research Brief: https://drive.google.com/file/d/1aV80WAGuzXUkZu5jM47PF6diA7qKhAuK/view?usp=drivesdk
- Main Working Paper: https://drive.google.com/file/d/1I3bmBHKlpW4YteNvFhGIuHJFM00oS4Pt/view?usp=drivesdk
- Technical Appendix: https://drive.google.com/file/d/1-jSSy4VcnY1_rRp_crkiHti8hOOSu7iY/view?usp=drivesdk
