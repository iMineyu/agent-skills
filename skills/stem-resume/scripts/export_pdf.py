#!/usr/bin/env python3
"""Export a standalone HTML resume to PDF via local headless Chromium and verify output.

No third-party Python packages required (Python 3 stdlib only); requires a local
Chrome, Chromium, Edge, or Brave executable.

Exit codes:
  0 - Export succeeded and all requested checks passed
  1 - Missing input, invalid path/browser, or export failure
  2 - Invalid CLI arguments (argparse default)
  3 - Page count exceeds --max-pages
  4 - PDF produced, but page count or structure could not be reliably verified
  5 - One or more PDF pages do not match --paper
"""

from __future__ import annotations

import argparse
import ctypes
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple


BROWSER_CANDIDATES = [
    # macOS
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    # Linux / PATH
    "google-chrome",
    "google-chrome-stable",
    "chromium",
    "chromium-browser",
    "microsoft-edge",
    "brave-browser",
    # Windows common paths
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
]


@dataclass
class PdfInspection:
    pages: Optional[int]
    page_boxes: List[Tuple[float, float]]  # width, height in points (1 pt = 1/72 in)
    verifier: str
    reliable: bool
    warnings: List[str]


def positive_int(value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"invalid integer value: {value!r}") from exc
    if parsed <= 0:
        raise argparse.ArgumentTypeError("--max-pages must be a positive integer (>= 1)")
    return parsed


def _is_executable_file(path_str: str) -> bool:
    return os.path.isfile(path_str) and os.access(path_str, os.X_OK)


def find_browser(explicit: Optional[str] = None) -> Tuple[Optional[str], Optional[str]]:
    """Locate a browser executable. Fail fast when explicit --chrome is invalid."""
    if explicit:
        if os.path.isabs(explicit) or os.sep in explicit:
            if _is_executable_file(explicit):
                return explicit, None
            return None, f"Explicit --chrome binary not found or not executable: {explicit}"
        resolved = shutil.which(explicit)
        if resolved:
            return resolved, None
        return None, f"Explicit --chrome binary not found on PATH: {explicit}"

    candidates: List[str] = []
    env_bin = os.environ.get("CHROME_BIN")
    if env_bin:
        candidates.append(env_bin)
    candidates.extend(BROWSER_CANDIDATES)

    # Also check Windows user-local Chrome/Edge installs if LOCALAPPDATA is set
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        candidates.extend([
            os.path.join(local_app_data, r"Google\Chrome\Application\chrome.exe"),
            os.path.join(local_app_data, r"Microsoft\Edge\Application\msedge.exe"),
        ])

    for item in candidates:
        if os.path.isabs(item):
            if _is_executable_file(item):
                return item, None
        else:
            found = shutil.which(item)
            if found:
                return found, None
    return None, (
        "No headless Chrome/Chromium/Edge/Brave binary found. "
        "Pass --chrome <path>, set CHROME_BIN, or print resume.html from a browser "
        "(Target A4/Letter, Scale 100%, Margins: Default, Headers/Footers: Off)."
    )


def _is_same_target(src: Path, dst: Path) -> bool:
    try:
        if src.resolve() == dst.resolve():
            return True
    except OSError:
        pass
    try:
        if dst.exists() and os.path.samefile(src, dst):
            return True
    except OSError:
        pass
    return False


def _is_valid_pdf_header(path: Path) -> bool:
    try:
        with path.open("rb") as fh:
            return fh.read(5) == b"%PDF-"
    except OSError:
        return False


def export_to_temp_pdf(browser: str, html_path: Path, target_dir: Path, timeout_s: int = 60) -> Path:
    """Export HTML into a fresh temporary PDF inside target_dir for atomic replacement."""
    file_url = html_path.resolve().as_uri()
    errors: List[str] = []

    for headless_flag in ("--headless=new", "--headless"):
        fd, tmp_name = tempfile.mkstemp(prefix=".stem-resume-", suffix=".pdf", dir=str(target_dir))
        os.close(fd)
        tmp_pdf = Path(tmp_name)
        # Remove empty placeholder before invoking Chrome so a no-op exit cannot masquerade as output.
        try:
            tmp_pdf.unlink()
        except OSError:
            pass

        with tempfile.TemporaryDirectory(prefix="stem-resume-chrome-") as tmp_profile:
            cmd = [
                browser,
                headless_flag,
                f"--user-data-dir={tmp_profile}",
                "--no-first-run",
                "--no-default-browser-check",
                "--no-pdf-header-footer",
                "--disable-extensions",
                f"--print-to-pdf={str(tmp_pdf.resolve())}",
                file_url,
            ]
            try:
                proc = subprocess.run(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    encoding="utf-8",
                    errors="replace",
                    timeout=timeout_s,
                )
            except subprocess.TimeoutExpired:
                errors.append(f"{headless_flag}: timed out after {timeout_s}s")
                _safe_unlink(tmp_pdf)
                continue
            except OSError as exc:
                errors.append(f"{headless_flag}: failed to launch browser ({exc})")
                _safe_unlink(tmp_pdf)
                continue

            if (
                proc.returncode == 0
                and tmp_pdf.is_file()
                and tmp_pdf.stat().st_size > 0
                and _is_valid_pdf_header(tmp_pdf)
            ):
                return tmp_pdf

            detail = (proc.stderr or proc.stdout or "").strip()
            if proc.returncode == 0 and not tmp_pdf.exists():
                detail = f"browser exited 0 without producing a PDF file. {detail}".strip()
            elif proc.returncode == 0 and not _is_valid_pdf_header(tmp_pdf):
                detail = f"browser output is not a valid PDF file. {detail}".strip()
            errors.append(f"{headless_flag} (rc={proc.returncode}): {detail}")
            _safe_unlink(tmp_pdf)

    raise RuntimeError("Browser PDF export failed:\n  - " + "\n  - ".join(errors))


def _safe_unlink(path: Optional[Path]) -> None:
    if path is None:
        return
    try:
        if path.exists():
            path.unlink()
    except OSError:
        pass


# ---------------------------------------------------------------------------
# PDF Verification Backends (ordered from most authoritative to fallback)
# ---------------------------------------------------------------------------

def _inspect_with_pdfinfo(pdf_path: Path) -> Optional[PdfInspection]:
    pdfinfo = shutil.which("pdfinfo")
    if not pdfinfo:
        return None
    try:
        proc = subprocess.run(
            [pdfinfo, str(pdf_path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
    except (subprocess.TimeoutExpired, OSError):
        return None
    if proc.returncode != 0:
        return None

    m_pages = re.search(r"^Pages:\s*(\d+)", proc.stdout, re.MULTILINE)
    if not m_pages:
        return None
    pages = int(m_pages.group(1))
    boxes: List[Tuple[float, float]] = []

    if pages > 0:
        try:
            detail = subprocess.run(
                [pdfinfo, "-f", "1", "-l", str(pages), str(pdf_path)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                encoding="utf-8",
                errors="replace",
                timeout=15,
            )
            if detail.returncode == 0:
                for m in re.finditer(
                    r"^Page\s+\d+\s+size:\s*([0-9.]+)\s*x\s*([0-9.]+)\s*pts",
                    detail.stdout,
                    re.MULTILINE,
                ):
                    boxes.append((float(m.group(1)), float(m.group(2))))
        except (subprocess.TimeoutExpired, OSError):
            pass

    if not boxes:
        m_size = re.search(
            r"^Page size:\s*([0-9.]+)\s*x\s*([0-9.]+)\s*pts",
            proc.stdout,
            re.MULTILINE,
        )
        if m_size:
            boxes = [(float(m_size.group(1)), float(m_size.group(2)))] * max(pages, 1)

    return PdfInspection(
        pages=pages,
        page_boxes=boxes,
        verifier="pdfinfo",
        reliable=True,
        warnings=[],
    )


def _inspect_with_python_pdf_lib(pdf_path: Path) -> Optional[PdfInspection]:
    # Try pypdf / PyPDF2 / PyMuPDF (fitz) if installed in user's Python env
    for mod_name in ("pypdf", "PyPDF2"):
        try:
            mod = __import__(mod_name)
            reader = mod.PdfReader(str(pdf_path))
            pages = len(reader.pages)
            boxes = [
                (float(p.mediabox.width), float(p.mediabox.height))
                for p in reader.pages
            ]
            return PdfInspection(
                pages=pages,
                page_boxes=boxes,
                verifier=mod_name,
                reliable=True,
                warnings=[],
            )
        except ImportError:
            continue
        except Exception:
            return None

    try:
        import fitz  # type: ignore

        with fitz.open(str(pdf_path)) as doc:
            pages = len(doc)
            boxes = [(float(p.rect.width), float(p.rect.height)) for p in doc]
            return PdfInspection(
                pages=pages,
                page_boxes=boxes,
                verifier="pymupdf",
                reliable=True,
                warnings=[],
            )
    except ImportError:
        pass
    except Exception:
        return None
    return None


def _inspect_with_macos_coregraphics(pdf_path: Path) -> Optional[PdfInspection]:
    """Use macOS native CoreGraphics via stdlib ctypes (zero pip dependencies)."""
    if sys.platform != "darwin":
        return None
    try:
        cf = ctypes.CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
        cg = ctypes.CDLL("/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics")

        class CGPoint(ctypes.Structure):
            _fields_ = [("x", ctypes.c_double), ("y", ctypes.c_double)]

        class CGSize(ctypes.Structure):
            _fields_ = [("width", ctypes.c_double), ("height", ctypes.c_double)]

        class CGRect(ctypes.Structure):
            _fields_ = [("origin", CGPoint), ("size", CGSize)]

        cf.CFURLCreateFromFileSystemRepresentation.argtypes = [
            ctypes.c_void_p,
            ctypes.c_char_p,
            ctypes.c_long,
            ctypes.c_bool,
        ]
        cf.CFURLCreateFromFileSystemRepresentation.restype = ctypes.c_void_p
        cf.CFRelease.argtypes = [ctypes.c_void_p]
        cf.CFRelease.restype = None

        cg.CGPDFDocumentCreateWithURL.argtypes = [ctypes.c_void_p]
        cg.CGPDFDocumentCreateWithURL.restype = ctypes.c_void_p
        cg.CGPDFDocumentGetNumberOfPages.argtypes = [ctypes.c_void_p]
        cg.CGPDFDocumentGetNumberOfPages.restype = ctypes.c_size_t
        cg.CGPDFDocumentGetPage.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
        cg.CGPDFDocumentGetPage.restype = ctypes.c_void_p
        cg.CGPDFPageGetBoxRect.argtypes = [ctypes.c_void_p, ctypes.c_int]
        cg.CGPDFPageGetBoxRect.restype = CGRect
        cg.CGPDFDocumentRelease.argtypes = [ctypes.c_void_p]
        cg.CGPDFDocumentRelease.restype = None

        path_bytes = os.fsencode(str(pdf_path.resolve()))
        url = cf.CFURLCreateFromFileSystemRepresentation(None, path_bytes, len(path_bytes), False)
        if not url:
            return None
        doc = None
        try:
            doc = cg.CGPDFDocumentCreateWithURL(url)
            if not doc:
                return None
            pages = int(cg.CGPDFDocumentGetNumberOfPages(doc))
            boxes: List[Tuple[float, float]] = []
            kCGPDFMediaBox = 0
            for idx in range(1, pages + 1):
                page_ref = cg.CGPDFDocumentGetPage(doc, idx)
                if page_ref:
                    rect = cg.CGPDFPageGetBoxRect(page_ref, kCGPDFMediaBox)
                    boxes.append((abs(float(rect.size.width)), abs(float(rect.size.height))))
            return PdfInspection(
                pages=pages,
                page_boxes=boxes,
                verifier="macos-coregraphics",
                reliable=True,
                warnings=[],
            )
        finally:
            if doc:
                cg.CGPDFDocumentRelease(doc)
            cf.CFRelease(url)
    except Exception:
        return None


def _extract_balanced_dicts(blob: bytes) -> List[bytes]:
    """Extract top-level balanced PDF dictionaries << ... >> without truncating on nested dicts."""
    dicts: List[bytes] = []
    n = len(blob)
    i = 0
    while i < n - 1:
        if blob[i : i + 2] == b"<<":
            start = i
            depth = 1
            i += 2
            while i < n - 1 and depth > 0:
                if blob[i : i + 2] == b"<<":
                    depth += 1
                    i += 2
                elif blob[i : i + 2] == b">>":
                    depth -= 1
                    i += 2
                else:
                    i += 1
            if depth == 0:
                dicts.append(blob[start:i])
        else:
            i += 1
    return dicts


def _extract_objstm_blobs(raw: bytes) -> List[bytes]:
    """Only decompress streams explicitly declared as /Type /ObjStm with /FlateDecode."""
    blobs: List[bytes] = []
    obj_re = re.compile(rb"(\d+)\s+\d+\s+obj\b(.*?)endobj", re.DOTALL)
    for m in obj_re.finditer(raw):
        body = m.group(2)
        sm = re.search(rb"stream\r?\n(.*?)\r?\nendstream", body, re.DOTALL)
        if not sm:
            continue
        header = body[: sm.start()]
        if re.search(rb"/Type\s*/ObjStm\b", header) and re.search(rb"/FlateDecode\b", header):
            try:
                blobs.append(zlib.decompress(sm.group(1)))
            except zlib.error:
                pass
    return blobs


def _inspect_with_pure_python_heuristic(pdf_path: Path) -> PdfInspection:
    """Balanced-dictionary stdlib fallback. Marks result as heuristic and rejects conflicts."""
    raw = pdf_path.read_bytes()
    warnings: List[str] = [
        "Using pure-Python heuristic PDF parser (install pdfinfo or pypdf for authoritative verification)."
    ]
    if not raw.startswith(b"%PDF-"):
        return PdfInspection(pages=None, page_boxes=[], verifier="pure-python-heuristic", reliable=False, warnings=["Missing %PDF- header"])

    # Collect raw object bodies (excluding page content streams!) + verified ObjStm payloads
    obj_map: Dict[int, bytes] = {}
    obj_re = re.compile(rb"(\d+)\s+\d+\s+obj\b(.*?)endobj", re.DOTALL)
    for m in obj_re.finditer(raw):
        obj_id = int(m.group(1))
        body = m.group(2)
        stream_idx = body.find(b"stream")
        # Keep only dictionary/value portion (strip binary/content streams to avoid comment false hits)
        obj_map[obj_id] = body[:stream_idx] if stream_idx != -1 else body

    dict_blobs: List[bytes] = list(obj_map.values())
    dict_blobs.extend(_extract_objstm_blobs(raw))

    pages_tree_counts: List[int] = []
    leaf_page_dicts: List[bytes] = []
    all_dicts: List[bytes] = []

    for blob in dict_blobs:
        for d in _extract_balanced_dicts(blob):
            all_dicts.append(d)
            if re.search(rb"/Type\s*/Pages\b", d):
                # Read /Count outside nested sub-dictionaries by stripping nested <<...>> first
                outer = _strip_nested_dicts(d)
                cm = re.search(rb"/Count\s+(\d+)", outer)
                if cm:
                    pages_tree_counts.append(int(cm.group(1)))
            elif re.search(rb"/Type\s*/Page(?![A-Za-z])", d):
                leaf_page_dicts.append(d)

    tree_count = max(pages_tree_counts) if pages_tree_counts else None
    leaf_count = len(leaf_page_dicts) if leaf_page_dicts else None

    pages: Optional[int] = None
    if tree_count is not None and leaf_count is not None:
        if tree_count != leaf_count:
            warnings.append(
                f"Page count conflict: /Pages /Count={tree_count} vs /Type /Page count={leaf_count}"
            )
            return PdfInspection(
                pages=None,
                page_boxes=[],
                verifier="pure-python-heuristic",
                reliable=False,
                warnings=warnings,
            )
        pages = tree_count
    elif tree_count is not None:
        pages = tree_count
    elif leaf_count is not None:
        pages = leaf_count

    # Extract MediaBox from leaf pages first, falling back to /Pages inherited MediaBox
    box_re = re.compile(
        rb"/MediaBox\s*\[\s*([0-9.+-]+)\s+([0-9.+-]+)\s+([0-9.+-]+)\s+([0-9.+-]+)\s*\]"
    )
    indirect_box_re = re.compile(rb"/MediaBox\s+(\d+)\s+\d+\s+R\b")
    array_re = re.compile(rb"\[\s*([0-9.+-]+)\s+([0-9.+-]+)\s+([0-9.+-]+)\s+([0-9.+-]+)\s*\]")

    def extract_box(d: bytes) -> Optional[Tuple[float, float]]:
        bm = box_re.search(d)
        if bm:
            x0, y0, x1, y1 = (float(bm.group(i)) for i in range(1, 5))
            return (abs(x1 - x0), abs(y1 - y0))
        im = indirect_box_re.search(d)
        if im:
            ref_body = obj_map.get(int(im.group(1)), b"")
            am = array_re.search(ref_body)
            if am:
                x0, y0, x1, y1 = (float(am.group(i)) for i in range(1, 5))
                return (abs(x1 - x0), abs(y1 - y0))
        return None

    inherited_box: Optional[Tuple[float, float]] = None
    for d in all_dicts:
        if re.search(rb"/Type\s*/Pages\b", d):
            b = extract_box(d)
            if b:
                inherited_box = b
                break

    page_boxes: List[Tuple[float, float]] = []
    for d in leaf_page_dicts:
        b = extract_box(d) or inherited_box
        if b:
            page_boxes.append(b)
    if not page_boxes and inherited_box and pages:
        page_boxes = [inherited_box] * pages

    return PdfInspection(
        pages=pages,
        page_boxes=page_boxes,
        verifier="pure-python-heuristic",
        reliable=False,
        warnings=warnings,
    )


def _strip_nested_dicts(pdf_dict: bytes) -> bytes:
    """Keep only the outermost << ... >> content by blanking nested << ... >>."""
    if not (pdf_dict.startswith(b"<<") and pdf_dict.endswith(b">>")):
        return pdf_dict
    inner = pdf_dict[2:-2]
    out = bytearray()
    depth = 0
    i = 0
    n = len(inner)
    while i < n:
        if i < n - 1 and inner[i : i + 2] == b"<<":
            depth += 1
            i += 2
        elif i < n - 1 and inner[i : i + 2] == b">>":
            depth = max(0, depth - 1)
            i += 2
        else:
            if depth == 0:
                out.append(inner[i])
            i += 1
    return bytes(out)


def inspect_pdf(pdf_path: Path) -> PdfInspection:
    for backend in (
        _inspect_with_pdfinfo,
        _inspect_with_python_pdf_lib,
        _inspect_with_macos_coregraphics,
    ):
        result = backend(pdf_path)
        if result is not None:
            return result
    return _inspect_with_pure_python_heuristic(pdf_path)


# ---------------------------------------------------------------------------
# Paper & Optional Text Checking
# ---------------------------------------------------------------------------

def classify_box(box: Tuple[float, float]) -> Tuple[str, str]:
    w_pt, h_pt = box
    w_mm = w_pt * 25.4 / 72.0
    h_mm = h_pt * 25.4 / 72.0
    if abs(w_mm - 210.0) < 2.5 and abs(h_mm - 297.0) < 2.5:
        return "a4", f"A4 ({w_mm:.1f}x{h_mm:.1f}mm)"
    if abs(w_mm - 215.9) < 2.5 and abs(h_mm - 279.4) < 2.5:
        return "letter", f"US Letter ({w_mm:.1f}x{h_mm:.1f}mm)"
    return "custom", f"Custom ({w_mm:.1f}x{h_mm:.1f}mm)"


def check_text_extraction(pdf_path: Path) -> Tuple[bool, str]:
    pdftotext = shutil.which("pdftotext")
    if not pdftotext:
        return True, "pdftotext not installed; skipped text extraction check."
    try:
        proc = subprocess.run(
            [pdftotext, "-layout", str(pdf_path), "-"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
    except (subprocess.TimeoutExpired, OSError) as exc:
        return False, f"pdftotext failed: {exc}"
    if proc.returncode != 0:
        return False, f"pdftotext exited {proc.returncode}: {proc.stderr.strip()}"
    text = proc.stdout.strip()
    if not text:
        return False, "Extracted PDF text is empty (possible broken font rendering or blank page)."
    leftovers = re.findall(r"\{\{[^{}]+\}\}", text)
    if leftovers:
        sample = ", ".join(leftovers[:5])
        return False, f"Unreplaced template placeholders found in PDF text: {sample}"
    return True, f"pdftotext ok ({len(text)} chars extracted, zero template placeholders)."


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Export HTML resume to PDF via local headless Chromium and verify output."
    )
    parser.add_argument("html", type=Path, help="Path to standalone resume HTML file")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output PDF path (default: same stem as input with .pdf)",
    )
    parser.add_argument(
        "--max-pages",
        type=positive_int,
        default=None,
        help="Optional maximum allowed page count; exits 3 on overflow when set",
    )
    parser.add_argument(
        "--paper",
        choices=("any", "a4", "letter"),
        default="any",
        help="Optional expected paper size for all pages; exits 5 on mismatch (default: any)",
    )
    parser.add_argument(
        "--chrome",
        type=str,
        default=None,
        help="Explicit path to Chrome/Chromium/Edge executable (fails fast if invalid)",
    )
    parser.add_argument(
        "--check-text",
        action="store_true",
        help="Run pdftotext -layout (when available) to verify non-empty text and zero {{...}} leftovers",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    html_path: Path = args.html
    if not html_path.is_file():
        print(f"[ERROR] Input HTML not found: {html_path}", file=sys.stderr)
        return 1

    pdf_path: Path = args.output or html_path.with_suffix(".pdf")

    if _is_same_target(html_path, pdf_path):
        print(
            f"[ERROR] Refusing to overwrite input HTML file: {pdf_path}",
            file=sys.stderr,
        )
        return 1

    try:
        pdf_path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print(f"[ERROR] Could not create output directory {pdf_path.parent}: {exc}", file=sys.stderr)
        return 1

    browser, browser_err = find_browser(args.chrome)
    if not browser:
        print(f"[ERROR] {browser_err}", file=sys.stderr)
        return 1

    tmp_pdf: Optional[Path] = None
    try:
        tmp_pdf = export_to_temp_pdf(browser, html_path, pdf_path.parent)
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    try:
        inspection = inspect_pdf(tmp_pdf)
        size_kb = tmp_pdf.stat().st_size / 1024.0

        for w in inspection.warnings:
            print(f"[WARN] {w}", file=sys.stderr)

        # Reject missing, zero, or conflicting page counts (never exit 0!)
        if inspection.pages is None or inspection.pages <= 0:
            print(
                f"[UNVERIFIED] Exported PDF ({size_kb:.1f} KB) could not be reliably verified "
                f"(verifier={inspection.verifier}, pages={inspection.pages}). Existing target preserved.",
                file=sys.stderr,
            )
            _safe_unlink(tmp_pdf)
            return 4

        # Check paper size across all detected pages when --paper is requested
        paper_labels: List[str] = []
        paper_mismatch = False
        if inspection.page_boxes:
            for idx, box in enumerate(inspection.page_boxes, start=1):
                code, label = classify_box(box)
                paper_labels.append(f"p{idx}:{label}")
                if args.paper != "any" and code != args.paper:
                    paper_mismatch = True
        elif args.paper != "any":
            print(
                f"[UNVERIFIED] Paper size check (--paper {args.paper}) requested, "
                "but MediaBox could not be determined. Existing target preserved.",
                file=sys.stderr,
            )
            _safe_unlink(tmp_pdf)
            return 4

        budget_str = f"<= {args.max_pages}" if args.max_pages is not None else "unlimited"
        paper_summary = ", ".join(dict.fromkeys(label.split(":", 1)[1] for label in paper_labels)) or "unknown"

        print(f"Verifier     : {inspection.verifier} ({'authoritative' if inspection.reliable else 'heuristic'})")
        print(f"Paper size   : {paper_summary}")
        print(f"Page count   : {inspection.pages} (budget: {budget_str})")

        if paper_mismatch:
            print(
                f"[PAPER MISMATCH] Expected --paper {args.paper}, got: {', '.join(paper_labels)}. "
                "Sync @page size and --page-width/--page-height in HTML. Existing target preserved.",
                file=sys.stderr,
            )
            _safe_unlink(tmp_pdf)
            return 5

        if args.max_pages is not None and inspection.pages > args.max_pages:
            print(
                f"[OVERFLOW] PDF rendered {inspection.pages} pages, exceeding budget of {args.max_pages}. "
                "Tighten :root CSS variables within safe floor (>=8.2pt font, >=9mm/11mm margins) "
                "or trim prose in resume_draft.md without removing factual qualifiers. Existing target preserved.",
                file=sys.stderr,
            )
            _safe_unlink(tmp_pdf)
            return 3

        if args.check_text:
            ok_text, text_msg = check_text_extraction(tmp_pdf)
            print(f"Text check   : {text_msg}")
            if not ok_text:
                _safe_unlink(tmp_pdf)
                return 4

        # Atomic replacement only after all checks pass
        os.replace(str(tmp_pdf), str(pdf_path))
        tmp_pdf = None
        print(f"PDF exported : {pdf_path.resolve()} ({size_kb:.1f} KB)")
        print("[OK] Export and verification passed.")
        return 0
    except Exception as exc:
        _safe_unlink(tmp_pdf)
        print(f"[ERROR] Verification or finalize failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
