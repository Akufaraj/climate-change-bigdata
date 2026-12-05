# -*- coding: utf-8 -*-
"""Membangun luaran PDF Final Project (Tugas 4) secara deterministik.

Luaran yang dihasilkan:
1. article/ArtikelFinal_Kelompok08.pdf (dari article/artikel_final.md + figures/)
2. Presentasi_Kelompok08.pdf (slide 16:9 di root repositori; angka dari tables/)
3. docs/milestones/tugas-4/Refleksi_2410631250011.pdf & Refleksi_2410631250042.pdf
   (kerangka kosong kontribusi & refleksi pribadi per anggota)

Jalankan dari root repositori:
    python -m src.build_final_outputs
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from xml.sax.saxutils import escape

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm, inch
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    Image,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from src import config
from src.build_report import (
    BLUE,
    CONTENT_W,
    GRAY,
    GREEN,
    LIGHT_BLUE,
    LIGHT_GRAY,
    MARGIN,
    ORANGE,
    PAGE_H,
    PAGE_W,
    PALE_BLUE,
    RED,
    S,
    md_inline,
)

ARTICLE_DIR = config.ROOT / "article"
ARTICLE_MD = ARTICLE_DIR / "artikel_final.md"
ARTICLE_PDF = ARTICLE_DIR / "ArtikelFinal_Kelompok08.pdf"
PRESENTATION_PDF = config.ROOT / "Presentasi_Kelompok08.pdf"
TUGAS4_DIR = config.DOCS_DIR / "milestones" / "tugas-4"


def _clean_md_text(text: str) -> str:
    """Konversi markup inline Markdown ke XML Paragraph ReportLab secara aman."""
    text = re.sub(r"<(https?://[^>]+)>", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\1 (\2)", text)
    # Lindungi inline code agar * atau _ di dalamnya tidak dianggap italic/bold
    code_spans: list[str] = []

    def _stash_code(match: re.Match) -> str:
        idx = len(code_spans)
        code_spans.append(escape(match.group(1)))
        return f"\x00CODE{idx}\x00"

    text = re.sub(r"`([^`]+)`", _stash_code, text)
    text = escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", text)
    for idx, code in enumerate(code_spans):
        text = text.replace(f"\x00CODE{idx}\x00", f'<font name="DejaVu">{code}</font>')
    return text


def _scaled_image(img_path: Path, max_w: float, max_h: float) -> Image:
    reader = ImageReader(str(img_path))
    iw, ih = reader.getSize()
    scale = min(max_w / iw, max_h / ih)
    return Image(str(img_path), width=iw * scale, height=ih * scale)


# ---------------------------------------------------------------------------
# 1. Pembangun PDF Artikel Jurnal (dari article/artikel_final.md)
# ---------------------------------------------------------------------------
class ArticleDoc(BaseDocTemplate):
    def __init__(self, filename: Path):
        super().__init__(
            str(filename),
            pagesize=A4,
            leftMargin=MARGIN,
            rightMargin=MARGIN,
            topMargin=MARGIN,
            bottomMargin=MARGIN,
            title="Artikel Final Kelompok 8 — Pengantar Big Data",
            author="Faraj Mu'afa Dhamir & Apriansyah Maulana",
            subject="Evaluasi Empiris Regresi Ridge pada Panel Iklim 15 Negara",
            creator="src/build_final_outputs.py",
        )
        frame = Frame(
            MARGIN,
            MARGIN,
            CONTENT_W,
            PAGE_H - 2 * MARGIN,
            id="article_frame",
            leftPadding=0,
            rightPadding=0,
            topPadding=0,
            bottomPadding=0,
        )
        self.addPageTemplates(
            [PageTemplate(id="article", frames=[frame], onPage=self._draw_chrome)]
        )

    @staticmethod
    def _draw_chrome(canvas, doc):
        canvas.saveState()
        page_num = canvas.getPageNumber()
        if page_num > 1:
            canvas.setStrokeColor(LIGHT_GRAY)
            canvas.setLineWidth(0.5)
            canvas.line(MARGIN, PAGE_H - MARGIN + 0.35 * cm, PAGE_W - MARGIN, PAGE_H - MARGIN + 0.35 * cm)
            canvas.setFont("DejaVu-Oblique", 7.6)
            canvas.setFillColor(GRAY)
            canvas.drawString(
                MARGIN,
                PAGE_H - MARGIN + 0.45 * cm,
                "Kelompok 8 — Pengantar Big Data (FASILKOM UNSIKA)",
            )
            canvas.drawRightString(
                PAGE_W - MARGIN,
                PAGE_H - MARGIN + 0.45 * cm,
                "Artikel Jurnal Final (2000–2023)",
            )
        canvas.setStrokeColor(LIGHT_GRAY)
        canvas.setLineWidth(0.5)
        canvas.line(MARGIN, MARGIN - 0.35 * cm, PAGE_W - MARGIN, MARGIN - 0.35 * cm)
        canvas.setFont("DejaVu", 7.8)
        canvas.setFillColor(GRAY)
        canvas.drawString(
            MARGIN,
            MARGIN - 0.65 * cm,
            "Evaluasi Regresi Ridge & Keterbatasan Data Sintetis",
        )
        canvas.drawRightString(PAGE_W - MARGIN, MARGIN - 0.65 * cm, f"Halaman {page_num}")
        canvas.restoreState()


def _make_article_table(raw_rows: list[list[str]], alignments: list[str]) -> Table:
    n_cols = max(len(r) for r in raw_rows)
    padded = [r + [""] * (n_cols - len(r)) for r in raw_rows]
    alignments = (alignments + ["left"] * n_cols)[:n_cols]
    # Hitung lebar proporsional dengan batas minimum agar angka tidak terpotong per digit
    raw_weights = []
    for c in range(n_cols):
        lens = [len(re.sub(r"[*`\\]", "", row[c])) for row in padded]
        hdr_max_word = max((len(w) for w in re.sub(r"[*`\\]", "", padded[0][c]).split()), default=4)
        body_max = max(lens[1:], default=4)
        raw_weights.append(max(hdr_max_word + 2, min(body_max + 2, 28), 6))
    total_w = sum(raw_weights)
    col_widths = [CONTENT_W * (w / total_w) for w in raw_weights]
    # Pastikan kolom sempit minimal 1.25 cm agar angka tidak terpotong
    min_w = 1.25 * cm
    if min_w * n_cols < CONTENT_W:
        deficit = sum(max(0.0, min_w - cw) for cw in col_widths)
        if deficit > 0:
            surplus_idx = [idx for idx, cw in enumerate(col_widths) if cw > min_w + 0.3 * cm]
            surplus_tot = sum(col_widths[idx] - min_w for idx in surplus_idx) or 1.0
            for idx in range(n_cols):
                if col_widths[idx] < min_w:
                    col_widths[idx] = min_w
                elif idx in surplus_idx:
                    col_widths[idx] -= deficit * ((col_widths[idx] - min_w) / surplus_tot)

    rows = []
    for i, row in enumerate(padded):
        cells = []
        for c, val in enumerate(row):
            if i == 0:
                style = S["TableHeaderLeft"] if alignments[c] == "left" else S["TableHeader"]
            else:
                style = S["TableCellRight"] if alignments[c] == "right" else S["TableCell"]
            cells.append(Paragraph(_clean_md_text(val), style))
        rows.append(cells)

    tbl = Table(rows, colWidths=col_widths, repeatRows=1)
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("GRID", (0, 0), (-1, -1), 0.35, LIGHT_GRAY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE_BLUE]),
    ]
    for c, al in enumerate(alignments):
        if al == "center":
            cmds.append(("ALIGN", (c, 1), (c, -1), "CENTER"))
    tbl.setStyle(TableStyle(cmds))
    return tbl


def build_article_pdf() -> Path:
    ARTICLE_DIR.mkdir(parents=True, exist_ok=True)
    lines = ARTICLE_MD.read_text(encoding="utf-8").splitlines()

    title_style = ParagraphStyle(
        "ArtTitle",
        fontName="DejaVu-Bold",
        fontSize=15.5,
        leading=20.5,
        textColor=colors.HexColor("#17365D"),
        alignment=TA_CENTER,
        spaceAfter=8,
    )
    author_style = ParagraphStyle(
        "ArtAuthor",
        fontName="DejaVu",
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#222222"),
        alignment=TA_CENTER,
        spaceAfter=3,
    )
    callout_style = ParagraphStyle(
        "ArtCallout",
        fontName="DejaVu",
        fontSize=8.8,
        leading=12.8,
        textColor=colors.HexColor("#3A1A1A"),
        alignment=TA_JUSTIFY,
    )
    caption_left = ParagraphStyle(
        "ArtTableCap",
        fontName="DejaVu-Bold",
        fontSize=8.4,
        leading=11.5,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=6,
        spaceAfter=3,
    )
    ref_style = ParagraphStyle(
        "ArtRef",
        fontName="DejaVu",
        fontSize=8.8,
        leading=12.6,
        leftIndent=16,
        firstLineIndent=-16,
        alignment=TA_JUSTIFY,
        spaceAfter=4,
    )

    story: list = []
    para_buf: list[str] = []
    tbl_buf: list[str] = []
    in_references = False
    pending_caption = None
    pending_img: tuple[Path, str] | None = None

    def flush_para():
        if not para_buf:
            return
        text = " ".join(p.strip() for p in para_buf)
        para_buf.clear()
        if text.startswith("> "):
            body = _clean_md_text(text[2:])
            box = Table(
                [[Paragraph(body, callout_style)]],
                colWidths=[CONTENT_W],
            )
            box.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FDF2F2")),
                        ("BOX", (0, 0), (-1, -1), 0.7, RED),
                        ("TOPPADDING", (0, 0), (-1, -1), 6),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                        ("LEFTPADDING", (0, 0), (-1, -1), 8),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                    ]
                )
            )
            story.append(Spacer(1, 4))
            story.append(box)
            story.append(Spacer(1, 6))
        elif in_references:
            story.append(Paragraph(_clean_md_text(text), ref_style))
        else:
            story.append(Paragraph(_clean_md_text(text), S["Body"]))

    def flush_table():
        nonlocal pending_caption
        if not tbl_buf:
            return
        raw_rows = []
        alignments = []
        for idx, line in enumerate(tbl_buf):
            if re.match(r"^\|[\s:\-|]+\|$", line.strip()):
                parts = [p.strip() for p in line.strip().strip("|").split("|")]
                alignments = []
                for p in parts:
                    if p.startswith(":") and p.endswith(":"):
                        alignments.append("center")
                    elif p.endswith(":"):
                        alignments.append("right")
                    else:
                        alignments.append("left")
                continue
            safe_line = line.strip().replace("\\|", "\x00PIPE\x00")
            parts = [p.strip().replace("\x00PIPE\x00", "|") for p in safe_line.strip("|").split("|")]
            raw_rows.append(parts)
        tbl_buf.clear()
        if len(raw_rows) < 2:
            return
        if not alignments:
            alignments = ["left"] * len(raw_rows[0])
        tbl = _make_article_table(raw_rows, alignments)
        block = []
        if pending_caption is not None:
            block.append(pending_caption)
            pending_caption = None
        block.append(tbl)
        block.append(Spacer(1, 6))
        story.append(KeepTogether(block))

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("|"):
            flush_para()
            tbl_buf.append(stripped)
            i += 1
            continue
        if tbl_buf:
            flush_table()

        if stripped == "---":
            flush_para()
            story.append(HRFlowable(width="100%", thickness=0.6, color=LIGHT_GRAY, spaceBefore=4, spaceAfter=6))
            i += 1
            continue

        if stripped.startswith("# "):
            flush_para()
            story.append(Paragraph(_clean_md_text(stripped[2:]), title_style))
            # Baca blok penulis/afiliasi tepat setelah judul
            i += 1
            while i < len(lines) and lines[i].strip() != "---":
                sub = lines[i].strip()
                if sub:
                    story.append(Paragraph(_clean_md_text(sub), author_style))
                i += 1
            continue

        if stripped.startswith("## "):
            flush_para()
            heading = stripped[3:]
            in_references = heading.lower().startswith("daftar pustaka")
            story.append(Paragraph(_clean_md_text(heading), S["H1"]))
            i += 1
            continue

        if stripped.startswith("### "):
            flush_para()
            story.append(Paragraph(_clean_md_text(stripped[4:]), S["H2"]))
            i += 1
            continue

        img_match = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)", stripped)
        if img_match:
            flush_para()
            img_path = (ARTICLE_DIR / img_match.group(2)).resolve()
            if not img_path.exists():
                raise FileNotFoundError(f"Gambar artikel tidak ditemukan: {img_path}")
            cap_text = img_match.group(1)
            # Cek baris berikutnya apakah **Gambar X.** ...
            if i + 1 < len(lines) and lines[i + 1].strip().startswith("**Gambar "):
                cap_text = lines[i + 1].strip()
                i += 1
            if img_path.exists():
                img_flow = _scaled_image(img_path, CONTENT_W * 0.94, 8.6 * cm)
                img_flow.hAlign = "CENTER"
                cap_flow = Paragraph(_clean_md_text(cap_text), S["Caption"])
                story.append(KeepTogether([Spacer(1, 4), img_flow, cap_flow]))
            i += 1
            continue

        if stripped.startswith("**Tabel "):
            flush_para()
            pending_caption = Paragraph(_clean_md_text(stripped), caption_left)
            i += 1
            continue

        if stripped.startswith("- "):
            flush_para()
            story.append(Paragraph(f"• {_clean_md_text(stripped[2:])}", S["Bullet"]))
            i += 1
            continue

        if re.match(r"^\d+\.\s+", stripped):
            flush_para()
            story.append(Paragraph(_clean_md_text(stripped), S["Numbered"]))
            i += 1
            continue

        if stripped == "":
            flush_para()
            i += 1
            continue

        para_buf.append(stripped)
        i += 1

    flush_para()
    flush_table()

    doc = ArticleDoc(ARTICLE_PDF)
    doc.build(story)
    print(f"[article] PDF dibuat: {ARTICLE_PDF} ({ARTICLE_PDF.stat().st_size:,} byte)")
    return ARTICLE_PDF


# ---------------------------------------------------------------------------
# 2. Pembangun Presentasi Final (Presentasi_Kelompok08.pdf, 16:9 Landscape)
# ---------------------------------------------------------------------------
SLIDE_W, SLIDE_H = 13.333 * inch, 7.5 * inch
SLIDE_MARGIN_X = 0.65 * inch
SLIDE_MARGIN_TOP = 0.95 * inch
SLIDE_MARGIN_BOTTOM = 0.50 * inch
SLIDE_CONTENT_W = SLIDE_W - 2 * SLIDE_MARGIN_X


class PresentationDoc(BaseDocTemplate):
    def __init__(self, filename: Path):
        super().__init__(
            str(filename),
            pagesize=(SLIDE_W, SLIDE_H),
            leftMargin=SLIDE_MARGIN_X,
            rightMargin=SLIDE_MARGIN_X,
            topMargin=SLIDE_MARGIN_TOP,
            bottomMargin=SLIDE_MARGIN_BOTTOM,
            title="Presentasi Final Kelompok 8 — Pengantar Big Data",
            author="Faraj Mu'afa Dhamir & Apriansyah Maulana",
            creator="src/build_final_outputs.py",
        )
        frame = Frame(
            SLIDE_MARGIN_X,
            SLIDE_MARGIN_BOTTOM,
            SLIDE_CONTENT_W,
            SLIDE_H - SLIDE_MARGIN_TOP - SLIDE_MARGIN_BOTTOM,
            id="slide_frame",
            leftPadding=0,
            rightPadding=0,
            topPadding=0,
            bottomPadding=0,
        )
        self.addPageTemplates(
            [PageTemplate(id="slide", frames=[frame], onPage=self._draw_slide_chrome)]
        )

    @staticmethod
    def _draw_slide_chrome(canvas, doc):
        canvas.saveState()
        page_num = canvas.getPageNumber()
        if page_num == 1:
            # Latar aksen tipis untuk slide sampul
            canvas.setFillColor(colors.HexColor("#17365D"))
            canvas.rect(0, SLIDE_H - 0.35 * inch, SLIDE_W, 0.35 * inch, fill=1, stroke=0)
            canvas.setFillColor(BLUE)
            canvas.rect(0, 0, SLIDE_W, 0.30 * inch, fill=1, stroke=0)
            canvas.setFont("DejaVu", 9)
            canvas.setFillColor(colors.white)
            canvas.drawString(
                SLIDE_MARGIN_X,
                0.10 * inch,
                "Program Studi Sistem Informasi • FASILKOM • Universitas Singaperbangsa Karawang",
            )
            canvas.drawRightString(SLIDE_W - SLIDE_MARGIN_X, 0.10 * inch, "2026")
        else:
            # Header bar profesional
            canvas.setFillColor(colors.HexColor("#17365D"))
            canvas.rect(0, SLIDE_H - 0.55 * inch, SLIDE_W, 0.55 * inch, fill=1, stroke=0)
            canvas.setFont("DejaVu-Bold", 10)
            canvas.setFillColor(colors.white)
            canvas.drawString(
                SLIDE_MARGIN_X,
                SLIDE_H - 0.35 * inch,
                "Kelompok 8 — Pengantar Big Data | Proyek Final Analisis Data Iklim (2000–2023)",
            )
            # Footer bar
            canvas.setStrokeColor(LIGHT_GRAY)
            canvas.setLineWidth(0.6)
            canvas.line(SLIDE_MARGIN_X, 0.38 * inch, SLIDE_W - SLIDE_MARGIN_X, 0.38 * inch)
            canvas.setFont("DejaVu", 8.5)
            canvas.setFillColor(GRAY)
            canvas.drawString(
                SLIDE_MARGIN_X,
                0.16 * inch,
                "Catatan: Dataset diindikasikan sintetis — latihan metodologis, bukan bukti empiris/kausal.",
            )
            canvas.drawRightString(
                SLIDE_W - SLIDE_MARGIN_X,
                0.16 * inch,
                f"Slide {page_num}",
            )
        canvas.restoreState()


def build_presentation_pdf() -> Path:
    t3 = json.loads((config.TABLE_DIR / "t3_summary.json").read_text(encoding="utf-8"))
    eda = json.loads((config.TABLE_DIR / "eda_summary.json").read_text(encoding="utf-8"))
    prof = json.loads((config.TABLE_DIR / "profiling_summary.json").read_text(encoding="utf-8"))
    metrics_df = pd.read_csv(config.TABLE_DIR / "t3_metrics.csv")
    test_m = metrics_df[metrics_df["split"] == "test"].set_index("model")
    kr = t3["key_results"]

    st_cover_title = ParagraphStyle(
        "SlCoverTitle", fontName="DejaVu-Bold", fontSize=24, leading=30,
        textColor=colors.HexColor("#17365D"), alignment=TA_LEFT, spaceAfter=14,
    )
    st_cover_sub = ParagraphStyle(
        "SlCoverSub", fontName="DejaVu", fontSize=13, leading=18,
        textColor=colors.HexColor("#333333"), spaceAfter=18,
    )
    st_title = ParagraphStyle(
        "SlTitle", fontName="DejaVu-Bold", fontSize=19, leading=24,
        textColor=colors.HexColor("#17365D"), spaceAfter=10,
    )
    st_sub = ParagraphStyle(
        "SlSub", fontName="DejaVu-Bold", fontSize=12.5, leading=16,
        textColor=BLUE, spaceBefore=4, spaceAfter=5,
    )
    st_body = ParagraphStyle(
        "SlBody", fontName="DejaVu", fontSize=11, leading=16,
        textColor=colors.HexColor("#222222"), spaceAfter=5,
    )
    st_small = ParagraphStyle(
        "SlSmall", fontName="DejaVu", fontSize=9.5, leading=13.5,
        textColor=colors.HexColor("#333333"), spaceAfter=4,
    )
    st_warn = ParagraphStyle(
        "SlWarn", fontName="DejaVu-Bold", fontSize=10.5, leading=14.5,
        textColor=RED,
    )

    def slide_table(data_rows: list[list[str]], col_widths: list[float], right_cols: set[int] = set()) -> Table:
        rows = []
        for r_i, r in enumerate(data_rows):
            row_cells = []
            for c_i, val in enumerate(r):
                if r_i == 0:
                    style = ParagraphStyle("Sh", fontName="DejaVu-Bold", fontSize=9.5, leading=12, textColor=colors.white, alignment=TA_RIGHT if c_i in right_cols else TA_LEFT)
                else:
                    style = ParagraphStyle("Sc", fontName="DejaVu", fontSize=9.2, leading=12, alignment=TA_RIGHT if c_i in right_cols else TA_LEFT)
                row_cells.append(Paragraph(_clean_md_text(str(val)), style))
            rows.append(row_cells)
        t = Table(rows, colWidths=col_widths)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), BLUE),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE_BLUE]),
            ("GRID", (0, 0), (-1, -1), 0.4, LIGHT_GRAY),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        return t

    story: list = []

    # Slide 1: Sampul
    story.append(Spacer(1, 0.55 * inch))
    story.append(Paragraph("FINAL PROJECT — PENGANTAR BIG DATA (KELOMPOK 8)", st_sub))
    story.append(Paragraph(
        "Evaluasi Empiris Regresi Ridge dan Keterbatasan Data Sintetis dalam Prediksi Anomali Suhu Tahun Berikutnya (2000–2023)",
        st_cover_title,
    ))
    story.append(Paragraph(
        "Integrasi Tugas 1–4: Akuisisi Data, Audit Kualitas, EDA, Pemodelan Berbasis Waktu, Penilaian Risiko, dan Reproduksibilitas",
        st_cover_sub,
    ))
    story.append(slide_table(
        [
            ["Anggota Kelompok 8", "NIM", "Peran Utama"],
            ["Faraj Mu'afa Dhamir", "2410631250011", "Pipeline data, EDA, Ridge, evaluasi, laporan & reproduksi"],
            ["Apriansyah Maulana", "2410631250042", "Konsep & pertanyaan analitik (T1–2); reviu & uji mandiri (T3–4)*"],
        ],
        [4.2 * inch, 2.3 * inch, 5.5 * inch],
    ))
    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph(
        "Dosen Pengampu: Nono Heryana, S.Kom., M.Kom.  |  Repositori: github.com/Akufaraj/climate-change-bigdata",
        st_small,
    ))
    story.append(Paragraph(
        "*Catatan integritas: konfirmasi & pengujian mandiri Apriansyah pada Tugas 3–4 disiapkan melalui checklist reproduksibilitas.",
        st_small,
    ))
    story.append(PageBreak())

    # Slide 2: Masalah & Konteks Penelitian
    story.append(Paragraph("1. Masalah Penelitian dan Evolusi Proyek (Tugas 1 → Tugas 4)", st_title))
    story.append(Paragraph("• <b>Tujuan Terintegrasi:</b> Mengevaluasi hubungan CO₂–suhu pada tingkat panel negara-tahun (Tugas 2) serta menguji kemampuan prediksi anomali suhu tahun <i>t</i>+1 menggunakan regresi Ridge berbasis waktu (Tugas 3).", st_body))
    story.append(Paragraph("• <b>Pertanyaan Eksploratif:</b> (Q1) Tren CO₂ Indonesia, (Q2) Tren suhu Indonesia, (Q3) Korelasi CO₂–suhu Indonesia, (Q4) Perbandingan terhadap India, China, dan USA.", st_body))
    story.append(Paragraph("• <b>Pertanyaan Prediktif:</b> Apakah 8 indikator lingkungan tahun <i>t</i> dapat memprediksi <code>target_temp_anomaly_next</code> secara <i>out-of-sample</i> lebih baik daripada baseline sederhana?", st_body))
    story.append(Spacer(1, 8))
    warn_box = Table(
        [[Paragraph(
            "PERINGATAN KEJUJURAN ILMIAH: Audit data membuktikan dataset sumber diindikasikan kuat bersifat SINTETIS. "
            "Korelasi mendekati nol dan R² test negatif dilaporkan apa adanya sebagai latihan metodologis, BUKAN bukti empiris iklim.",
            st_warn,
        )]],
        colWidths=[SLIDE_CONTENT_W],
    )
    warn_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FDF2F2")),
        ("BOX", (0, 0), (-1, -1), 1.0, RED),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(warn_box)
    story.append(PageBreak())

    # Slide 3: Audit Kualitas Data & Revisi Tugas 1
    story.append(Paragraph("2. Audit Kualitas Data dan Revisi Klaim Awal Tugas 1", st_title))
    story.append(slide_table(
        [
            ["Aspek Audit", "Asumsi Awal Tugas 1", "Temuan Aktual Pipeline (Tugas 2–4)"],
            ["Rentang tahun", "2000–2024 (sesuai judul Kaggle)", "2000–2023 (24 tahun; tidak ada baris 2024)"],
            ["Struktur & grain", "Diasumsikan unik per negara-tahun", f"{prof['rows']:,}".replace(",", ".") + f" baris; hanya {prof['unique_keys']} dari {prof['expected_keys']} kunci unik (660 baris ganda)"],
            ["Kelengkapan panel", "Tidak diperiksa", f"{prof['missing_keys']} kombinasi hilang (5,56%), termasuk Indonesia 2013 & 2017"],
            ["Indikasi sintetis", "Dugaan awal", f"SD suhu dalam-kunci 7,78 °C; populasi {prof['population_max_change_country']} 2021 naik {prof['population_max_change_pct']:,.1f}%".replace(",", "X").replace(".", ",").replace("X", ".")],
            ["Korelasi CO₂–suhu", "Belum terukur", "Lemah, tidak signifikan, dan berbalik tanda menurut grain (raw −0,091 vs mean +0,176)"],
            ["Kebersihan repo", "Terdapat sisa ISPU Jakarta (Tugas 1)", "Berkas data/processed/ispu_jakarta_clean.csv dibersihkan pada integrasi final"],
        ],
        [2.6 * inch, 3.6 * inch, 5.8 * inch],
    ))
    story.append(PageBreak())

    # Slide 4: Metode & Kontrol Kebocoran
    story.append(Paragraph("3. Metodologi: Panel, Feature Engineering, dan Kontrol Kebocoran", st_title))
    col_l = [
        Paragraph("<b>Alur Data & Feature Engineering</b>", st_sub),
        Paragraph("• Agregasi negara-tahun memakai <b>mean</b> (median untuk sensitivitas), tanpa imputasi analitis.", st_body),
        Paragraph("• Target: <code>target_temp_anomaly_next</code> (anomali <i>t</i>+1 terhadap baseline negara 2000–2004).", st_body),
        Paragraph("• Hanya pasangan tahun berurutan: 340 teramati → buang 15 tahun terakhir & 19 celah → <b>306 observasi</b>.", st_body),
        Paragraph("• 8 fitur tahun <i>t</i>: anomali suhu, CO₂, energi terbarukan, luas hutan, curah hujan, muka laut, cuaca ekstrem, <code>log_population</code>.", st_body),
    ]
    col_r = [
        Paragraph("<b>Desain Model & Kontrol Kebocoran</b>", st_sub),
        Paragraph("• Split kronologis: Train 2001–2017 (<b>221</b>), Val 2018–2020 (<b>41</b>), Test 2021–2023 (<b>44</b>).", st_body),
        Paragraph("• Model: <code>StandardScaler</code> di-fit hanya di latih + <code>Ridge(alpha)</code>; grid alpha [0,01 … 1.000].", st_body),
        Paragraph("• Alpha dipilih eksklusif dari validation (<b>100</b>); refit train+val sebelum uji 1× di test.", st_body),
        Paragraph("• Uji statistik: Cluster bootstrap (1.000×), Wilcoxon berpasangan, dan Rolling-origin CV 4 fold (α=10).", st_body),
    ]
    two_col = Table([[col_l, col_r]], colWidths=[5.85 * inch, 5.85 * inch])
    two_col.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 10)]))
    story.append(two_col)
    story.append(PageBreak())

    # Slide 5: Hasil EDA
    story.append(Paragraph("4. Hasil EDA: Tren & Korelasi Indonesia Tidak Signifikan", st_title))
    ind = eda["indonesia"]
    cor = eda["correlation"]
    eda_left = [
        Paragraph(f"• <b>CO₂ Indonesia:</b> mean {ind['mean_co2']:.2f} ton/kapita (peringkat 6/15); slope +0,030/thn (p = 0,753).", st_body),
        Paragraph(f"• <b>Suhu Indonesia:</b> mean {ind['mean_temp']:.2f} °C (peringkat 13/15); slope +0,203 °C/thn (p = 0,170).", st_body),
        Paragraph(f"• <b>Korelasi CO₂–suhu:</b> Pearson <i>r</i> = {cor['r']:.3f} (p = {cor['p']:.3f}, R² = {cor['r2']:.3f}); Spearman ρ = {cor['spearman_rho']:.3f}.", st_body),
        Paragraph("• <b>Sensitivitas grain:</b> raw <i>r</i> = −0,091 vs mean <i>r</i> = +0,176 vs median <i>r</i> = +0,064.", st_body),
        Paragraph("• <b>Kelengkapan panel:</b> 340/360 teramati (94,44%); Indonesia hilang 2013 & 2017.", st_body),
    ]
    fig3 = _scaled_image(config.FIG_DIR / "fig_03_scatter_co2_suhu_indonesia.png", 5.6 * inch, 4.3 * inch)
    eda_tbl = Table([[eda_left, fig3]], colWidths=[6.0 * inch, 6.0 * inch])
    eda_tbl.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story.append(eda_tbl)
    story.append(PageBreak())

    # Slide 6: Hasil Pemodelan Ridge vs Baseline
    story.append(Paragraph("5. Hasil Pemodelan Test (2021–2023, n = 44): Tidak Ada Skill Prediktif", st_title))
    rows_m = [["Model", "MAE (°C)", "RMSE (°C)", "R²", "Bias (°C)", "Skill vs Mean"]]
    for m_key, m_name in [("mean", "Baseline Mean"), ("persistence", "Baseline Persistence"), ("country_mean", "Baseline Country Mean"), ("ols", "OLS"), ("ridge", "Ridge (alpha=100)")]:
        r = test_m.loc[m_key]
        rows_m.append([m_name, f"{r['mae']:.3f}", f"{r['rmse']:.3f}", f"{r['r2']:.3f}", f"{r['bias']:+.3f}", f"{r['skill_vs_mean']:+.3f}"])
    tbl_m = slide_table(rows_m, [2.3 * inch, 0.9 * inch, 0.95 * inch, 0.85 * inch, 0.9 * inch, 1.05 * inch], right_cols={1, 2, 3, 4, 5})
    fig_pva = _scaled_image(config.FIG_DIR / "t3_fig_04_prediksi_vs_aktual.png", 4.7 * inch, 4.1 * inch)
    left_m = [
        tbl_m,
        Spacer(1, 10),
        Paragraph(f"• <b>Rasio SD prediksi/target Ridge:</b> {kr['ridge_prediction_std_ratio']:.3f} (prediksi hampir konstan).", st_body),
        Paragraph("• <b>Autokorelasi lag-1 pooled:</b> r = 0,079 (p = 0,166); 0/15 negara signifikan.", st_body),
        Paragraph("• <b>Uji Wilcoxon vs Mean:</b> p = 0,656 (tidak berbeda signifikan).", st_body),
    ]
    mod_tbl = Table([[left_m, fig_pva]], colWidths=[7.1 * inch, 4.9 * inch])
    mod_tbl.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story.append(mod_tbl)
    story.append(PageBreak())

    # Slide 7: Error Analysis & Stabilitas Rolling CV
    story.append(Paragraph("6. Analisis Error, Segmen Fairness, dan Stabilitas Rolling-Origin CV", st_title))
    fig_rc = _scaled_image(config.FIG_DIR / "t3_fig_07_rolling_cv.png", 5.8 * inch, 4.3 * inch)
    err_right = [
        Paragraph("<b>Error per Negara & Segmen (Test)</b>", st_sub),
        Paragraph("• MAE terbesar: Mexico (7,60 °C), Russia (6,83 °C), UK (6,57 °C); Indonesia 5,53 °C (n=2–3/negara, tidak stabil).", st_body),
        Paragraph("• <b>Fairness pendapatan:</b> MAE seimbang (4,27–4,48 °C), tetapi bias Lower-middle (+3,69 °C; n=6) jauh di atas High (+0,75 °C; n=20).", st_body),
        Paragraph("<b>Stabilitas 4 Fold Rolling-Origin CV</b>", st_sub),
        Paragraph("• RMSE rata-rata: Ridge 6,31 ± 0,95 °C vs Mean 6,18 ± 0,85 °C vs Country mean 6,03 ± 0,80 °C.", st_body),
        Paragraph("• Peringkat model berubah antar-fold; koefisien negatif luas hutan (−0,494) dan CO₂ (−0,250) bukanlah efek kausal.", st_body),
    ]
    st_tbl = Table([[fig_rc, err_right]], colWidths=[6.0 * inch, 6.0 * inch])
    st_tbl.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story.append(st_tbl)
    story.append(PageBreak())

    # Slide 8: Pembahasan, Risiko & Keterbatasan
    story.append(Paragraph("7. Pembahasan, Penilaian Risiko, dan Keterbatasan", st_title))
    story.append(Paragraph("• <b>Mengapa Ridge menyusut ke rata-rata?</b> Sejalan dengan Hoerl & Kennard (1970) dan Shmueli (2010): ketika sinyal dalam data sintetis mendekati nol, regularisasi L2 menekan varians dengan menarik prediksi ke rata-rata latih.", st_body))
    story.append(Paragraph("• <b>Penilaian Risiko (Risk Matrix):</b> Privasi individu rendah (data agregat negara-tahun), tetapi risiko <b>penyalahgunaan interpretasi</b> sedang–tinggi bila hasil dikutip tanpa label sintetis.", st_body))
    story.append(Paragraph("• <b>Penggunaan yang Dilarang:</b> Dilarang untuk kebijakan iklim, peringatan dini, alokasi anggaran, perankingan negara, atau klaim kausalitas.", st_body))
    story.append(Paragraph("• <b>Keterbatasan Utama:</b> (1) Indikasi data sintetis, (2) hanya 15 negara dan 20 sel hilang, (3) test hanya 44 observasi, (4) horizon 1 tahun linear, (5) rolling CV memakai alpha=10 tetap.", st_body))
    story.append(PageBreak())

    # Slide 9: Uji Reproduksibilitas & Demo Repositori
    story.append(Paragraph("8. Uji Reproduksibilitas dan Demo Struktur Repositori", st_title))
    rep_left = [
        Paragraph("<b>Alur Eksekusi Bersih (README.md)</b>", st_sub),
        Paragraph("1. <code>python -m venv .venv</code> & aktivasi", st_body),
        Paragraph("2. <code>pip install -r requirements.txt</code> (6 paket ter-pin)", st_body),
        Paragraph("3. <code>python -m src.run_pipeline</code> (11,9 dtk)", st_body),
        Paragraph("4. <code>python -m src.run_task3</code> (17,1 dtk)", st_body),
        Paragraph("5. <code>python -m src.build_final_outputs</code>", st_body),
        Spacer(1, 6),
        Paragraph("<b>Hasil Uji Teknis (.venv Windows 11, Python 3.13.5)</b>", st_sub),
        Paragraph("• 30/47 berkas <code>tables/</code> identik 100%; 15 CSV <code>t3_*</code> selisih maks 1,78×10⁻¹⁴.", st_body),
        Paragraph("• SHA-256 <code>raw</code> & <code>panel</code> identik <i>byte-for-byte</i>; uji mandiri Apriansyah tersedia di checklist <code>docs/reproducibility_report.md</code>.", st_body),
    ]
    rep_right = [
        Paragraph("<b>Struktur Repositori Final (Demo)</b>", st_sub),
        Paragraph(
            "<code>climate-change-bigdata/<br/>"
            "├── article/ (artikel_final.md + PDF)<br/>"
            "├── data/raw/ &amp; data/processed/<br/>"
            "├── docs/ (reproducibility_report.md, milestones/)<br/>"
            "├── figures/ (fig_01..10 &amp; t3_fig_01..09)<br/>"
            "├── src/ (pipeline Tugas 2, 3, &amp; final outputs)<br/>"
            "├── tables/ (47 berkas CSV &amp; JSON terverifikasi)<br/>"
            "├── Presentasi_Kelompok08.pdf<br/>"
            "├── requirements.txt (ter-pin) | LICENSE | README.md</code>",
            st_small,
        ),
    ]
    rep_tbl = Table([[rep_left, rep_right]], colWidths=[6.2 * inch, 5.8 * inch])
    rep_tbl.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story.append(rep_tbl)
    story.append(PageBreak())

    # Slide 10: Kesimpulan & Pengumpulan
    story.append(Paragraph("9. Kesimpulan dan Kesiapan Rilis Final", st_title))
    story.append(Paragraph("• <b>Kesimpulan Ilmiah:</b> Tidak ditemukan bukti keterampilan prediktif <i>out-of-sample</i> (Ridge R² test = −0,052; skill = −0,008; p = 0,656 vs mean) maupun tren/korelasi signifikan di Indonesia. Hasil nol ini konsisten dengan bukti data sintetis.", st_body))
    story.append(Paragraph("• <b>Kontribusi Metodologis:</b> Satu proyek terintegrasi dengan pencegahan kebocoran data, perbaikan interpretasi Wilcoxon, pembersihan sisa Tugas 1, penilaian risiko transparan, dan reproduksibilitas terverifikasi.", st_body))
    story.append(Paragraph("• <b>Rencana Tindak Lanjut:</b> Replikasi riil membutuhkan data resmi (BMKG/NOAA/World Bank), validasi eksternal, dan desain identifikasi kausal.", st_body))
    story.append(Spacer(1, 8))
    story.append(slide_table(
        [
            ["Berkas Pengumpulan LMS (per Anggota)", "Status / Keterangan"],
            ["ArtikelFinal_2410631250011_Faraj Mu'afa Dhamir_Kelompok08.pdf", "Salin dari article/ArtikelFinal_Kelompok08.pdf"],
            ["ArtikelFinal_2410631250042_Apriansyah Maulana_Kelompok08.pdf", "Salin dari article/ArtikelFinal_Kelompok08.pdf"],
            ["Refleksi_2410631250011.pdf & Refleksi_2410631250042.pdf", "Template siap diisi di docs/milestones/tugas-4/"],
            ["URL Repositori & Tag GitHub bernama 'final'", "Push perubahan lalu buat annotated tag 'final' & GitHub Release"],
        ],
        [6.3 * inch, 5.7 * inch],
    ))

    doc = PresentationDoc(PRESENTATION_PDF)
    doc.build(story)
    print(f"[presentation] PDF dibuat: {PRESENTATION_PDF} ({PRESENTATION_PDF.stat().st_size:,} byte)")
    return PRESENTATION_PDF


# ---------------------------------------------------------------------------
# 3. Template Laporan Kontribusi & Refleksi Per Anggota (Refleksi_NIM.pdf)
# ---------------------------------------------------------------------------
def build_reflection_templates() -> list[Path]:
    TUGAS4_DIR.mkdir(parents=True, exist_ok=True)
    md_template = """# Template Laporan Kontribusi & Refleksi Pribadi — Tugas 4 (Final Project)

> **Petunjuk pengisian:** Salin dan lengkapi bagian bertanda `[ISIAN ANGGOTA]` dengan pengalaman kerja nyata masing-masing anggota, lalu ekspor/simpan menjadi `Refleksi_<NIM>.pdf` sebelum diunggah ke LMS.

## 1. Identitas Anggota
- **Nama Lengkap:** `[ISIAN NAMA LENGKAP]`
- **NIM:** `[ISIAN NIM]`
- **Kelompok:** Kelompok 8
- **Program Studi / Fakultas:** Sistem Informasi / FASILKOM, Universitas Singaperbangsa Karawang
- **Mata Kuliah:** Pengantar Big Data

## 2. Ringkasan Kontribusi pada Proyek Final (Tugas 1–4)
| Tahap | Peran / Pekerjaan yang Dilakukan | Bukti Artefak di Repositori | Status Konfirmasi |
|---|---|---|---|
| Tugas 1 (Perumusan & Data Card) | `[ISIAN ANGGOTA]` | `docs/milestones/tugas-1/` | `[ ] Dikonfirmasi` |
| Tugas 2 (Akuisisi, Kualitas, Cleaning, EDA) | `[ISIAN ANGGOTA]` | `src/acquire_data.py` … `src/eda.py` | `[ ] Dikonfirmasi` |
| Tugas 3 (Feature, Ridge, Evaluasi, Risiko) | `[ISIAN ANGGOTA]` | `src/task3_*.py`, `docs/milestones/tugas-3/` | `[ ] Dikonfirmasi` |
| Tugas 4 (Artikel, Reproduksibilitas, Presentasi) | `[ISIAN ANGGOTA]` | `article/`, `docs/reproducibility_report.md`, `Presentasi_Kelompok08.pdf` | `[ ] Dikonfirmasi` |

## 3. Verifikasi Reproduksibilitas Mandiri (Wajib untuk Non-Penulis-Utama Kode)
- **OS & Versi Python:** `[ISIAN]`
- **Hasil eksekusi `python -m src.run_pipeline` & `python -m src.run_task3`:** `[ ] Berhasil tanpa error` / `[ ] Ada kendala: ...`
- **Kecocokan angka kunci (`t3_summary.json`):** `[ ] Cocok (alpha=100, test R²=-0,052)`

## 4. Refleksi Pribadi
1. **Pembelajaran teknis paling berharga dari proyek ini:**  
   `[ISIAN REFLEKSI PRIBADI ANGGOTA — minimal 1 paragraf]`
2. **Tantangan terbesar (data sintetis, grain, kontrol kebocoran, reproduksibilitas) dan cara mengatasinya:**  
   `[ISIAN REFLEKSI PRIBADI ANGGOTA — minimal 1 paragraf]`
3. **Evaluasi kerja sama tim dan perbaikan untuk proyek berikutnya:**  
   `[ISIAN REFLEKSI PRIBADI ANGGOTA — minimal 1 paragraf]`

## 5. Pernyataan Kejujuran Akademik
Saya menyatakan bahwa laporan kontribusi dan refleksi ini diisi secara jujur sesuai keterlibatan nyata dalam Kelompok 8.

Karawang, ____ Desember 2026  
Tanda tangan / Nama: ______________________
"""
    md_path = TUGAS4_DIR / "Refleksi_Template.md"
    md_path.write_text(md_template, encoding="utf-8")

    outputs = []
    members = [
        ("Faraj Mu'afa Dhamir", "2410631250011", "Penulis utama pipeline kode (Tugas 2–3), artikel, dan integrasi teknis"),
        ("Apriansyah Maulana", "2410631250042", "Konsep & pertanyaan analitik (Tugas 1–2), reviu metodologi/risiko & uji reproduksibilitas mandiri (perlu konfirmasi anggota)"),
    ]
    box_style = ParagraphStyle(
        "RefBox", fontName="DejaVu-Oblique", fontSize=9.2, leading=14, textColor=GRAY
    )
    for name, nim, hint in members:
        pdf_path = TUGAS4_DIR / f"Refleksi_{nim}.pdf"
        doc = SimpleDocTemplate(
            str(pdf_path),
            pagesize=A4,
            leftMargin=MARGIN,
            rightMargin=MARGIN,
            topMargin=MARGIN,
            bottomMargin=MARGIN,
            title=f"Template Refleksi {nim} — {name}",
        )
        story = [
            Paragraph("TEMPLATE LAPORAN KONTRIBUSI & REFLEKSI ANGGOTA", S["CoverKicker"]),
            Paragraph("Tugas 4 (Final Project) — Pengantar Big Data", S["H1"]),
            HRFlowable(width="100%", thickness=1.0, color=BLUE, spaceAfter=6),
            Paragraph(
                "<b>Petunjuk:</b> Berkas ini adalah kerangka kosong untuk diisi secara pribadi oleh anggota. "
                "Lengkapi bagian isian (dapat menyunting <i>docs/milestones/tugas-4/Refleksi_Template.md</i> atau mengisi PDF ini), "
                f"lalu unggah ke LMS dengan nama berkas <b>Refleksi_{nim}.pdf</b>.",
                S["BodySmall"],
            ),
            Spacer(1, 4),
        ]
        st_cell_bold = ParagraphStyle("RefBold", fontName="DejaVu-Bold", fontSize=8.5, leading=11.5)
        st_cell = ParagraphStyle("RefCell", fontName="DejaVu", fontSize=8.5, leading=11.5)
        id_tbl = Table(
            [
                [Paragraph("Nama Lengkap", st_cell_bold), Paragraph(name, st_cell)],
                [Paragraph("NIM", st_cell_bold), Paragraph(nim, st_cell)],
                [Paragraph("Kelompok", st_cell_bold), Paragraph("Kelompok 8", st_cell)],
                [Paragraph("Program Studi", st_cell_bold), Paragraph("Sistem Informasi — FASILKOM, Universitas Singaperbangsa Karawang", st_cell)],
                [Paragraph("Peran Acuan di Repo", st_cell_bold), Paragraph(hint, st_cell)],
            ],
            colWidths=[4.2 * cm, CONTENT_W - 4.2 * cm],
        )
        id_tbl.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, LIGHT_GRAY),
            ("BACKGROUND", (0, 0), (0, -1), PALE_BLUE),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 3.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.extend([id_tbl, Spacer(1, 6), Paragraph("1. Rincian Kontribusi Tugas 1–4 (Konfirmasi Anggota)", S["H2"])])

        contrib_tbl = Table(
            [
                [Paragraph("Tahap", S["TableHeader"]), Paragraph("Kontribusi Spesifik Anggota (Diisi Sendiri)", S["TableHeader"]), Paragraph("Konfirmasi", S["TableHeader"])],
                [Paragraph("Tugas 1 (Data Card)", st_cell), Paragraph("[Isi peran Anda pada perumusan masalah & Data Card]", st_cell), Paragraph("[  ] Ya", st_cell)],
                [Paragraph("Tugas 2 (Akuisisi & EDA)", st_cell), Paragraph("[Isi peran Anda pada akuisisi, audit, cleaning, atau reviu EDA]", st_cell), Paragraph("[  ] Ya", st_cell)],
                [Paragraph("Tugas 3 (Ridge & Risiko)", st_cell), Paragraph("[Isi peran Anda pada pemodelan, evaluasi, atau reviu risiko]", st_cell), Paragraph("[  ] Ya", st_cell)],
                [Paragraph("Tugas 4 (Final Project)", st_cell), Paragraph("[Isi peran Anda pada artikel, uji reproduksibilitas, & presentasi]", st_cell), Paragraph("[  ] Ya", st_cell)],
            ],
            colWidths=[3.4 * cm, CONTENT_W - 5.4 * cm, 2.0 * cm],
        )
        contrib_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), BLUE),
            ("GRID", (0, 0), (-1, -1), 0.4, LIGHT_GRAY),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.extend([contrib_tbl, Spacer(1, 6), Paragraph("2. Catatan Uji Reproduksibilitas Mandiri (README.md)", S["H2"])])
        story.append(Paragraph(
            "OS / Python: _______________________   |   Status <code>run_pipeline</code> &amp; <code>run_task3</code>: [  ] Berhasil   [  ] Kendala: ____________",
            S["BodySmall"],
        ))
        story.append(Spacer(1, 4))
        story.append(Paragraph("3. Refleksi Pribadi Anggota", S["H2"]))

        for q in [
            "A. Pembelajaran teknis utama yang diperoleh selama mengerjakan proyek Tugas 1–4:",
            "B. Tantangan terbesar yang dihadapi (mis. data sintetis, grain, kebocoran data, atau reproduksi lingkungan) dan solusinya:",
            "C. Evaluasi kolaborasi kelompok serta perbaikan yang ingin diterapkan ke depan:",
        ]:
            story.append(Paragraph(f"<b>{q}</b>", S["BodySmall"]))
            box = Table(
                [[Paragraph("[Ruang isian refleksi pribadi anggota — biarkan anggota mengisi dengan kata-kata sendiri]\n\n", box_style)]],
                colWidths=[CONTENT_W],
            )
            box.setStyle(TableStyle([
                ("BOX", (0, 0), (-1, -1), 0.6, LIGHT_GRAY),
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FAFAFA")),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ]))
            story.extend([box, Spacer(1, 4)])

        story.append(Spacer(1, 6))
        story.append(Paragraph(
            f"Karawang, ____ Desember 2026 &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Tanda Tangan: ________________________ ({name})",
            S["BodySmall"],
        ))
        doc.build(story)
        print(f"[reflection] PDF dibuat: {pdf_path} ({pdf_path.stat().st_size:,} byte)")
        outputs.append(pdf_path)
    return outputs


def main() -> None:
    build_article_pdf()
    build_presentation_pdf()
    build_reflection_templates()


if __name__ == "__main__":
    main()
