"""Automated imposition page-order test matrix for Quire."""

import os
import sys
import types
from pathlib import Path

import fitz  # PyMuPDF
import pytest

# Allow importing app.py on headless Linux runners without Tk/display
if "tkinter" not in sys.modules:
    try:
        import tkinter  # noqa: F401
    except ImportError:
        tk_stub = types.ModuleType("tkinter")
        tk_stub.Tk = object
        tk_stub.ttk = types.ModuleType("tkinter.ttk")
        tk_stub.scrolledtext = types.ModuleType("tkinter.scrolledtext")
        sys.modules["tkinter"] = tk_stub
        sys.modules["tkinter.ttk"] = tk_stub.ttk
        sys.modules["tkinter.scrolledtext"] = tk_stub.scrolledtext

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app import PDFProcessor


def _make_numbered_pdf(path: Path, num_pages: int, width: float = 300, height: float = 400) -> Path:
    doc = fitz.open()
    for i in range(1, num_pages + 1):
        page = doc.new_page(width=width, height=height)
        page.insert_text((width * 0.35, height * 0.5), f"P{i}", fontsize=24)
    doc.save(str(path))
    doc.close()
    return path


def _read_spreads(pdf_path: Path, single_width: float = 300) -> list[tuple[str | None, str | None]]:
    doc = fitz.open(str(pdf_path))
    spreads = []
    for page in doc:
        assert page.rect.width == pytest.approx(single_width * 2, abs=0.5)
        left_rect = fitz.Rect(0, 0, single_width, page.rect.height)
        right_rect = fitz.Rect(single_width, 0, single_width * 2, page.rect.height)
        left_txt = page.get_text("text", clip=left_rect).strip() or None
        right_txt = page.get_text("text", clip=right_rect).strip() or None
        spreads.append((left_txt, right_txt))
    doc.close()
    return spreads


def _run_imposition(tmp_path: Path, num_pages: int, parcel_sheets: int, blackout_sheets=None, manual_duplex=False):
    inp_dir = tmp_path / "Input"
    out_dir = tmp_path / "Output"
    proc_dir = tmp_path / "Processed"
    for d in (inp_dir, out_dir, proc_dir):
        d.mkdir(parents=True, exist_ok=True)
    src = _make_numbered_pdf(inp_dir / "doc.pdf", num_pages)
    logs: list[str] = []
    processor = PDFProcessor(
        parcel_sheets=parcel_sheets,
        blackout_sheets=blackout_sheets or [],
        manual_duplex=manual_duplex,
        output_dir=str(out_dir),
        processed_dir=str(proc_dir),
        log_callback=logs.append,
    )
    ok = processor.process(str(src))
    return ok, out_dir, proc_dir, logs


def test_four_page_single_sheet(tmp_path: Path):
    ok, out_dir, proc_dir, _ = _run_imposition(tmp_path, num_pages=4, parcel_sheets=1)
    assert ok is True
    assert (proc_dir / "doc.pdf").exists()
    spreads = _read_spreads(out_dir / "doc_Booklet.pdf")
    assert spreads == [("P4", "P1"), ("P2", "P3")]


def test_twelve_page_three_sheet_signature(tmp_path: Path):
    ok, out_dir, _, _ = _run_imposition(tmp_path, num_pages=12, parcel_sheets=3)
    assert ok is True
    spreads = _read_spreads(out_dir / "doc_Booklet.pdf")
    assert spreads == [
        ("P12", "P1"),
        ("P2", "P11"),
        ("P10", "P3"),
        ("P4", "P9"),
        ("P8", "P5"),
        ("P6", "P7"),
    ]


def test_padding_short_document(tmp_path: Path):
    # 5 pages into a 2-sheet parcel (8 page slots) -> trailing 3 slots padded blank
    ok, out_dir, _, _ = _run_imposition(tmp_path, num_pages=5, parcel_sheets=2)
    assert ok is True
    spreads = _read_spreads(out_dir / "doc_Booklet.pdf")
    assert spreads == [
        (None, "P1"),
        ("P2", None),
        (None, "P3"),
        ("P4", "P5"),
    ]


def test_multiple_signatures(tmp_path: Path):
    # 24 pages with 3 sheets per parcel -> 2 complete 12-page signatures (12 spreads)
    ok, out_dir, _, _ = _run_imposition(tmp_path, num_pages=24, parcel_sheets=3)
    assert ok is True
    spreads = _read_spreads(out_dir / "doc_Booklet.pdf")
    assert len(spreads) == 12
    assert spreads[:6] == [
        ("P12", "P1"),
        ("P2", "P11"),
        ("P10", "P3"),
        ("P4", "P9"),
        ("P8", "P5"),
        ("P6", "P7"),
    ]
    assert spreads[6:] == [
        ("P24", "P13"),
        ("P14", "P23"),
        ("P22", "P15"),
        ("P16", "P21"),
        ("P20", "P17"),
        ("P18", "P19"),
    ]


def test_blackout_sheets_skip_reserved_physical_sheets(tmp_path: Path):
    # 3-sheet parcel with outer sheet 1 blacked out -> 2 rendered sheets holding pages 1..8
    ok, out_dir, _, _ = _run_imposition(tmp_path, num_pages=8, parcel_sheets=3, blackout_sheets=[1])
    assert ok is True
    spreads = _read_spreads(out_dir / "doc_Booklet.pdf")
    assert spreads == [
        ("P8", "P1"),
        ("P2", "P7"),
        ("P6", "P3"),
        ("P4", "P5"),
    ]


def test_manual_duplex_splits_front_and_back(tmp_path: Path):
    ok, out_dir, _, _ = _run_imposition(tmp_path, num_pages=12, parcel_sheets=3, manual_duplex=True)
    assert ok is True
    front_spreads = _read_spreads(out_dir / "doc_Front_Sides.pdf")
    back_spreads = _read_spreads(out_dir / "doc_Back_Sides.pdf")
    assert front_spreads == [("P12", "P1"), ("P10", "P3"), ("P8", "P5")]
    assert back_spreads == [("P2", "P11"), ("P4", "P9"), ("P6", "P7")]


def test_empty_pdf_returns_false(tmp_path: Path):
    inp = tmp_path / "empty.pdf"
    doc = fitz.open()
    # Save a zero-byte invalid file to verify error path
    doc.close()
    inp.write_bytes(b"")
    logs: list[str] = []
    processor = PDFProcessor(3, [], False, str(tmp_path), str(tmp_path), logs.append)
    assert processor.process(str(inp)) is False
