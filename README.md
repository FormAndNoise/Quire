<div align="center">

<img src="brand/quire_social_preview.png" alt="Quire Social Preview Banner" width="100%" />

# Quire

### Imposes multi-page PDFs into duplexed, sequence-ordered signatures for physical bookbinding.

By **Aarik Wells · [Form & Noise](https://github.com/FormAndNoise)**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B%20%2F%20Tkinter-3776AB?style=flat-square&logo=python&logoColor=white)](requirements.txt)
[![PyMuPDF](https://img.shields.io/badge/PDF-PyMuPDF-8E2F45?style=flat-square)](requirements.txt)
[![License: MIT](https://img.shields.io/badge/License-MIT-D45500.svg?style=flat-square)](LICENSE)

</div>

---

## What It Does

Quire is a lightweight desktop utility for physical bookbinders preparing Coptic and codex bindings. Standard printers output pages sequentially (`1, 2, 3, 4...`), which does not work when sheets are folded in half and nested into multi-sheet signatures (parcels). Quire watches an `Input/` folder, reorders pages into 2-up double-width spreads (`width * 2`), inserts optional blank/blackout sheets for endpapers or paste-downs, and writes print-ready PDFs to `Output/`.

<div align="center">
  <img src="brand/quire_lockup_dark.png" alt="Quire Lockup" width="80%" />
</div>

## What Works Today

- **Configurable signature (parcel) sizes**: Set 1–20 sheets per parcel (`4 * sheets` booklet pages per signature; default is 3 sheets = 12 pages).
- **Blackout sheet support**: Reserve specific sheet positions (e.g., `1` or `2,4`) as skipped/blank sheets for endpapers or cover paste-downs.
- **Auto duplex and manual duplex outputs**:
  - **Auto Duplex**: Writes a single `<name>_Booklet.pdf` with alternating front/back 2-up spreads.
  - **Manual Single-Sided**: Writes separate `<name>_Front_Sides.pdf` and `<name>_Back_Sides.pdf` files for single-sided printers.
- **Automated hot-folder watcher**: Creates `Input/`, `Output/`, and `Processed/` folders beside `app.py`, waits for incoming PDFs to finish writing (handles Print-to-PDF locks cleanly), imposes them, and moves originals to `Processed/`.

## How It Was Tested

- **Automated imposition test matrix (CI verified)**: GitHub Actions ([CI workflow](https://github.com/FormAndNoise/Quire/actions)) runs [`tests/test_imposition.py`](tests/test_imposition.py) via `pytest`, generating numbered PDFs with PyMuPDF and asserting exact left/right half-page positions and `2W × H` sheet geometry across 7 cases: 4-page single sheets, 12-page 3-sheet signatures, trailing blank padding, multi-signature documents (24 pages), blackout sheets, manual duplex Front/Back splitting, and empty/invalid PDF handling.
- **Physical bookbinding & print runs**: Manually verified on Windows with multi-page PDFs printed double-sided and folded into 3-sheet Coptic signatures to confirm physical page reading order and orientation.

---

## System Requirements & Setup

### Supported Operating Systems

- **Windows 10/11**: Full support, including double-click launch via `start.bat`.
- **macOS & Linux**: Runs from the terminal with Python 3.10+ and Tkinter installed (`python3 app.py`).

### Dependencies

- Python 3.10+ with standard-library `tkinter`
- `PyMuPDF>=1.22.0` (`fitz`) — *third-party dependency licensed separately under AGPL-3.0 or a commercial license; see [License & Third-Party Dependencies](#license--third-party-dependencies)*
- `watchdog>=3.0.0`

### Installation & Launch

```bash
# 1. Clone the repository
git clone https://github.com/FormAndNoise/Quire.git
cd Quire

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Start the desktop UI
python app.py
```

On Windows, you can also double-click `start.bat` after installing dependencies.

---

## Sample Input & Output

Drop a standard 12-page sequential PDF (`sample.pdf`, pages `1–12`, each `W × H`) into `Input/`, keep **Sheets per Parcel = `3`**, leave **Blackout Sheets** empty, and click **Start Watching Input Folder**.

Quire generates a 6-page 2-up spread PDF (`Output/sample_Booklet.pdf`, each sheet `2W × H`) and moves `sample.pdf` to `Processed/`:

| Physical Sheet | Output PDF Page (Front) | Left Half | Right Half | Output PDF Page (Back) | Left Half | Right Half |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Sheet 1 (outer)** | Page 1 | Page 12 | Page 1 | Page 2 | Page 2 | Page 11 |
| **Sheet 2 (middle)** | Page 3 | Page 10 | Page 3 | Page 4 | Page 4 | Page 9 |
| **Sheet 3 (inner)** | Page 5 | Page 8 | Page 5 | Page 6 | Page 6 | Page 7 |

When printed double-sided (flip on short edge), stacked Sheet 1 → 2 → 3, and folded down the center spine, the booklet reads sequentially from Page 1 through Page 12. Documents that are not an exact multiple of `4 × sheets` are automatically padded with trailing blank pages to complete the final signature.

---

## Role & Development Method

**Aarik Wells · [Form & Noise](https://github.com/FormAndNoise)**

I directed the product design, imposition rules, interface workflow, and physical print verification for this project. AI systems generated the source code; I do not hand-write the implementation. I test each build against real workflows, log failures, and direct remediation—often using independent cross-model reviews as an extra check, not a guarantee.

## License & Third-Party Dependencies

- **Quire source code**: [MIT License](LICENSE) — Copyright (c) 2026 Aarik Wells (Form & Noise).
- **PyMuPDF dependency (`fitz`)**: Quire imports [PyMuPDF](https://pymupdf.io/licensing), which is dual-licensed by Artifex under **AGPL-3.0** or a commercial license. This repository distributes Python source only (users install `PyMuPDF` separately via `pip install -r requirements.txt`). If you package or redistribute bundled standalone executables containing PyMuPDF, you must comply with AGPL-3.0 or obtain a commercial license from Artifex.
