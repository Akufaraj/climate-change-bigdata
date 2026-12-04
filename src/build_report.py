# -*- coding: utf-8 -*-
"""Membangun laporan PDF Tugas 2.

Laporan mencakup:
- halaman identitas dan kontribusi,
- daftar isi,
- ringkasan eksekutif,
- revisi Tugas 1,
- akuisisi data dan kamus data,
- laporan kualitas data,
- catatan cleaning/integrasi/transformasi,
- EDA dengan tabel dan gambar,
- draf bagian artikel "Data dan Persiapan Data",
- lampiran artefak dan tabel tambahan.

Jalankan dari root repositori:
    python -m src.build_report
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from xml.sax.saxutils import escape

import matplotlib
import numpy as np
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.flowables import HRFlowable
from reportlab.platypus.tableofcontents import TableOfContents

from src import config

# ---------------------------------------------------------------------------
# Font dan warna
# ---------------------------------------------------------------------------
FONT_DIR = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
pdfmetrics.registerFont(TTFont("DejaVu", str(FONT_DIR / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(FONT_DIR / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Oblique", str(FONT_DIR / "DejaVuSans-Oblique.ttf")))
pdfmetrics.registerFont(
    TTFont("DejaVu-BoldOblique", str(FONT_DIR / "DejaVuSans-BoldOblique.ttf"))
)
pdfmetrics.registerFontFamily(
    "DejaVu",
    normal="DejaVu",
    bold="DejaVu-Bold",
    italic="DejaVu-Oblique",
    boldItalic="DejaVu-BoldOblique",
)

BLUE = colors.HexColor("#1F4E79")
LIGHT_BLUE = colors.HexColor("#DCE6F1")
PALE_BLUE = colors.HexColor("#F2F6FA")
RED = colors.HexColor("#C00000")
GRAY = colors.HexColor("#666666")
LIGHT_GRAY = colors.HexColor("#D9D9D9")
GREEN = colors.HexColor("#2E7D32")
ORANGE = colors.HexColor("#C55A11")

PAGE_W, PAGE_H = A4
MARGIN = 2.0 * cm
CONTENT_W = PAGE_W - 2 * MARGIN

# ---------------------------------------------------------------------------
# Gaya paragraf
# ---------------------------------------------------------------------------
S = {
    "CoverKicker": ParagraphStyle(
        "CoverKicker",
        fontName="DejaVu-Bold",
        fontSize=11,
        textColor=BLUE,
        alignment=TA_CENTER,
        spaceAfter=8,
    ),
    "CoverTitle": ParagraphStyle(
        "CoverTitle",
        fontName="DejaVu-Bold",
        fontSize=20,
        leading=25,
        textColor=colors.HexColor("#17365D"),
        alignment=TA_CENTER,
        spaceAfter=10,
    ),
    "CoverSubtitle": ParagraphStyle(
        "CoverSubtitle",
        fontName="DejaVu",
        fontSize=12,
        leading=17,
        textColor=colors.HexColor("#333333"),
        alignment=TA_CENTER,
        spaceAfter=6,
    ),
    "CoverMeta": ParagraphStyle(
        "CoverMeta",
        fontName="DejaVu",
        fontSize=10,
        leading=14,
        textColor=GRAY,
        alignment=TA_CENTER,
    ),
    "Body": ParagraphStyle(
        "Body",
        fontName="DejaVu",
        fontSize=9.6,
        leading=14.2,
        alignment=TA_JUSTIFY,
        spaceAfter=5,
    ),
    "BodySmall": ParagraphStyle(
        "BodySmall",
        fontName="DejaVu",
        fontSize=8.6,
        leading=12.2,
        alignment=TA_JUSTIFY,
        spaceAfter=4,
    ),
    "H1": ParagraphStyle(
        "H1",
        fontName="DejaVu-Bold",
        fontSize=15,
        leading=19,
        textColor=BLUE,
        spaceBefore=2,
        spaceAfter=8,
    ),
    "H1NoTOC": ParagraphStyle(
        "H1NoTOC",
        fontName="DejaVu-Bold",
        fontSize=15,
        leading=19,
        textColor=BLUE,
        spaceBefore=2,
        spaceAfter=8,
    ),
    "H2": ParagraphStyle(
        "H2",
        fontName="DejaVu-Bold",
        fontSize=11.4,
        leading=15,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=9,
        spaceAfter=4,
    ),
    "H3": ParagraphStyle(
        "H3",
        fontName="DejaVu-Bold",
        fontSize=10,
        leading=13,
        textColor=colors.HexColor("#333333"),
        spaceBefore=6,
        spaceAfter=2,
    ),
    "Bullet": ParagraphStyle(
        "Bullet",
        fontName="DejaVu",
        fontSize=9.6,
        leading=13.6,
        leftIndent=14,
        bulletIndent=3,
        spaceAfter=2,
        alignment=TA_JUSTIFY,
    ),
    "Numbered": ParagraphStyle(
        "Numbered",
        fontName="DejaVu",
        fontSize=9.6,
        leading=13.6,
        leftIndent=16,
        firstLineIndent=-12,
        spaceAfter=2,
        alignment=TA_JUSTIFY,
    ),
    "Caption": ParagraphStyle(
        "Caption",
        fontName="DejaVu-Oblique",
        fontSize=7.8,
        leading=10,
        textColor=GRAY,
        alignment=TA_CENTER,
        spaceBefore=3,
        spaceAfter=7,
    ),
    "TableCell": ParagraphStyle(
        "TableCell",
        fontName="DejaVu",
        fontSize=7.2,
        leading=9.2,
        alignment=TA_LEFT,
    ),
    "TableCellRight": ParagraphStyle(
        "TableCellRight",
        fontName="DejaVu",
        fontSize=7.2,
        leading=9.2,
        alignment=TA_RIGHT,
    ),
    "TableHeader": ParagraphStyle(
        "TableHeader",
        fontName="DejaVu-Bold",
        fontSize=7.2,
        leading=9.2,
        textColor=colors.white,
        alignment=TA_CENTER,
    ),
    "TableHeaderLeft": ParagraphStyle(
        "TableHeaderLeft",
        fontName="DejaVu-Bold",
        fontSize=7.2,
        leading=9.2,
        textColor=colors.white,
        alignment=TA_LEFT,
    ),
    "Small": ParagraphStyle(
        "Small",
        fontName="DejaVu",
        fontSize=8,
        leading=11,
        textColor=GRAY,
    ),
    "TOC1": ParagraphStyle(
        "TOC1",
        fontName="DejaVu-Bold",
        fontSize=10,
        leading=14,
        leftIndent=0,
        firstLineIndent=0,
        spaceBefore=3,
    ),
    "TOC2": ParagraphStyle(
        "TOC2",
        fontName="DejaVu",
        fontSize=9,
        leading=12,
        leftIndent=16,
        firstLineIndent=0,
    ),
}

# ---------------------------------------------------------------------------
# Util format angka Indonesia
# ---------------------------------------------------------------------------
def is_missing(value) -> bool:
    if value is None:
        return True
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def id_num(value, digits: int = 2) -> str:
    """Format angka dengan pemisah ribuan titik dan desimal koma."""
    if is_missing(value):
        return "-"
    if isinstance(value, (bool, np.bool_)):
        return "Ya" if value else "Tidak"
    if isinstance(value, (int, np.integer)):
        text = f"{value:,}"
    else:
        text = f"{float(value):,.{digits}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


def id_p(value) -> str:
    if is_missing(value):
        return "-"
    if value < 0.001:
        return "kurang dari 0,001"
    return id_num(value, 3)


def id_pct(value, digits: int = 1) -> str:
    if is_missing(value):
        return "-"
    return f"{id_num(value, digits)}%"


def id_compact(value, digits: int = 2) -> str:
    """Format angka besar menjadi juta/miliar agar muat di kolom tabel."""
    if is_missing(value):
        return "-"
    number = float(value)
    if abs(number) >= 1_000_000_000:
        return f"{id_num(number / 1_000_000_000, digits)} miliar"
    if abs(number) >= 1_000_000:
        return f"{id_num(number / 1_000_000, digits)} juta"
    if abs(number) >= 10_000:
        return f"{id_num(number / 1_000, 1)} ribu"
    return id_num(number, digits)


def format_population_row(df: pd.DataFrame) -> pd.DataFrame:
    """Bulatkan baris populasi pada tabel deskriptif agar tidak meluber."""
    out = df.copy()
    if "variabel" not in out.columns:
        return out
    mask = out["variabel"] == "population"
    for column in ("mean", "std", "min", "median", "max"):
        if column in out.columns and mask.any():
            out[column] = out[column].astype(object)
            out.loc[mask, column] = out.loc[mask, column].map(id_compact)
    return out


def safe(value) -> str:
    return escape(str(value))


# ---------------------------------------------------------------------------
# Helper tabel
# ---------------------------------------------------------------------------
def cell(text, style: str = "TableCell") -> Paragraph:
    return Paragraph(safe(text), S[style])


def header(text, align: str = "center") -> Paragraph:
    style = "TableHeader" if align == "center" else "TableHeaderLeft"
    return Paragraph(safe(text), S[style])


def make_table(
    rows,
    widths,
    align_right: set[int] | None = None,
    header_row: bool = True,
    zebra: bool = True,
) -> Table:
    """Buat tabel dengan header berwarna dan baris zebra."""
    align_right = align_right or set()
    data = []
    for r_index, row in enumerate(rows):
        new_row = []
        for c_index, value in enumerate(row):
            if isinstance(value, Paragraph):
                new_row.append(value)
            elif r_index == 0 and header_row:
                new_row.append(header(value))
            else:
                style = "TableCellRight" if c_index in align_right else "TableCell"
                new_row.append(cell(value, style))
        data.append(new_row)

    table = Table(
        data,
        colWidths=widths,
        repeatRows=1 if header_row else 0,
        hAlign="LEFT",
    )
    style_commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.35, LIGHT_GRAY),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]
    if header_row:
        style_commands += [
            ("BACKGROUND", (0, 0), (-1, 0), BLUE),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ]
    if zebra:
        style_commands.append(
            ("ROWBACKGROUNDS", (0, 1 if header_row else 0), (-1, -1),
             [colors.white, PALE_BLUE])
        )
    table.setStyle(TableStyle(style_commands))
    return table


def df_table(
    df: pd.DataFrame,
    columns: list[str],
    headers: list[str],
    widths: list[float],
    digits: dict[str, int] | None = None,
    align_right: set[int] | None = None,
) -> Table:
    digits = digits or {}
    align_right = align_right or set()
    rows = [[header(h) for h in headers]]
    for _, record in df.iterrows():
        row = []
        for column in columns:
            value = record[column]
            if isinstance(value, str):
                text = value
            elif column in {"year", "tahun"} and not is_missing(value):
                text = str(int(value))
            elif column in {"is_observed"}:
                text = "Ya" if bool(value) else "Tidak"
            elif column in digits:
                text = id_num(value, digits[column])
            elif isinstance(value, (int, np.integer)) and not isinstance(
                value, (bool, np.bool_)
            ):
                text = id_num(value, 0)
            elif isinstance(value, (float, np.floating)):
                if float(value).is_integer():
                    text = id_num(value, 0)
                else:
                    text = id_num(value, 2)
            else:
                text = str(value)
            style = "TableCellRight" if len(row) in align_right else "TableCell"
            row.append(cell(text, style))
        rows.append(row)
    return make_table(rows, widths, align_right=align_right)


def info_table(rows, widths) -> Table:
    data = []
    for label, value in rows:
        data.append(
            [
                Paragraph(safe(label), ParagraphStyle(
                    "InfoLabel",
                    fontName="DejaVu-Bold",
                    fontSize=8.4,
                    leading=11,
                    textColor=colors.HexColor("#17365D"),
                )),
                Paragraph(safe(value), ParagraphStyle(
                    "InfoValue",
                    fontName="DejaVu",
                    fontSize=8.4,
                    leading=11,
                )),
            ]
        )
    table = Table(data, colWidths=widths, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LINEBELOW", (0, 0), (-1, -1), 0.3, LIGHT_GRAY),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 2.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
            ]
        )
    )
    return table


def add_figure(story, filename: str, caption: str, width_cm: float = 16.2):
    path = config.FIG_DIR / filename
    if not path.exists():
        return
    iw, ih = ImageReader(str(path)).getSize()
    max_w = width_cm * cm
    max_h = 11.6 * cm
    scale = min(max_w / iw, max_h / ih)
    image = Image(str(path), width=iw * scale, height=ih * scale)
    story.append(KeepTogether([image, Paragraph(safe(caption), S["Caption"])]))


def add_table(story, table: Table, caption: str, spacer_after=6):
    story.append(KeepTogether([table, Paragraph(safe(caption), S["Caption"])]))
    story.append(Spacer(1, spacer_after))


def bullet(text: str) -> Paragraph:
    return Paragraph(f"• {text}", S["Bullet"])


def numbered(items: list[str]) -> list[Paragraph]:
    return [Paragraph(f"{i}. {text}", S["Numbered"]) for i, text in enumerate(items, 1)]


def md_inline(text: str) -> str:
    text = escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*(.+?)\*", r"<i>\1</i>", text)
    text = re.sub(r"`(.+?)`", r'<font name="DejaVu">\1</font>', text)
    return text


def add_markdown(story, path: Path, skip_first_h1: bool = True):
    """Parser Markdown sederhana untuk draf artikel."""
    lines = path.read_text(encoding="utf-8").splitlines()
    paragraph_buffer: list[str] = []
    table_buffer: list[str] = []

    def flush_paragraph():
        if paragraph_buffer:
            text = " ".join(part.strip() for part in paragraph_buffer)
            story.append(Paragraph(md_inline(text), S["Body"]))
            paragraph_buffer.clear()

    def flush_table():
        if not table_buffer:
            return
        raw_rows = []
        for line in table_buffer:
            if re.match(r"^\|[\s:\-|]+\|$", line.strip()):
                continue
            parts = [p.strip() for p in line.strip().strip("|").split("|")]
            raw_rows.append(parts)
        table_buffer.clear()
        if len(raw_rows) < 2:
            return
        n_cols = max(len(row) for row in raw_rows)
        raw_rows = [row + [""] * (n_cols - len(row)) for row in raw_rows]
        if n_cols > 2:
            first_w = CONTENT_W * 0.26
            col_widths = [first_w] + [(CONTENT_W - first_w) / (n_cols - 1)] * (
                n_cols - 1
            )
        else:
            col_widths = [CONTENT_W / n_cols] * n_cols
        rows = []
        for i, row in enumerate(raw_rows):
            if i == 0:
                rows.append([header(value) for value in row])
            else:
                rows.append(
                    [Paragraph(md_inline(value), S["TableCell"]) for value in row]
                )
        table = make_table(rows, col_widths)
        story.append(table)
        story.append(Spacer(1, 4))

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("|"):
            flush_paragraph()
            table_buffer.append(stripped)
            continue
        if table_buffer:
            flush_table()

        if stripped.startswith("# "):
            flush_paragraph()
            if skip_first_h1:
                skip_first_h1 = False
                continue
            story.append(Paragraph(md_inline(stripped[2:]), S["H1"]))
        elif stripped.startswith("## "):
            flush_paragraph()
            story.append(Paragraph(md_inline(stripped[3:]), S["H2"]))
        elif stripped.startswith("### "):
            flush_paragraph()
            story.append(Paragraph(md_inline(stripped[4:]), S["H3"]))
        elif stripped.startswith("- "):
            flush_paragraph()
            story.append(bullet(md_inline(stripped[2:])))
        elif re.match(r"^\d+\.\s+", stripped):
            flush_paragraph()
            story.append(Paragraph(md_inline(stripped), S["Numbered"]))
        elif stripped == "":
            flush_paragraph()
        else:
            paragraph_buffer.append(stripped)

    flush_paragraph()
    flush_table()


# ---------------------------------------------------------------------------
# Dokumen dan header/footer
# ---------------------------------------------------------------------------
class ReportDoc(BaseDocTemplate):
    def __init__(self, filename, **kwargs):
        BaseDocTemplate.__init__(
            self,
            filename,
            pagesize=A4,
            leftMargin=MARGIN,
            rightMargin=MARGIN,
            topMargin=MARGIN,
            bottomMargin=MARGIN,
            title="Tugas 2 — Akuisisi, Kualitas Data, dan EDA",
            author=config.STUDENT_NAME,
            subject="Laporan Tugas 2 Pengantar Big Data",
            creator="Pipeline Python src/build_report.py",
            **kwargs,
        )
        frame = Frame(
            MARGIN,
            MARGIN,
            CONTENT_W,
            PAGE_H - 2 * MARGIN,
            id="normal",
            leftPadding=0,
            rightPadding=0,
            topPadding=0,
            bottomPadding=0,
        )
        self.addPageTemplates(
            [PageTemplate(id="main", frames=[frame], onPage=self.header_footer)]
        )

    def header_footer(self, canvas, doc):
        canvas.saveState()
        if doc.page > 1:
            canvas.setFont("DejaVu", 7.6)
            canvas.setFillColor(GRAY)
            canvas.drawString(
                MARGIN,
                1.15 * cm,
                "Tugas 2 — Pengantar Big Data | Faraj Mu'afa Dhamir | 2410631250011",
            )
            canvas.drawRightString(
                PAGE_W - MARGIN, 1.15 * cm, f"Halaman {doc.page}"
            )
            canvas.setStrokeColor(LIGHT_GRAY)
            canvas.setLineWidth(0.5)
            canvas.line(MARGIN, 1.42 * cm, PAGE_W - MARGIN, 1.42 * cm)
        canvas.restoreState()

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            style = flowable.style.name
            if style == "H1":
                self.notify("TOCEntry", (0, flowable.getPlainText(), self.page))
            elif style == "H2":
                self.notify("TOCEntry", (1, flowable.getPlainText(), self.page))


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
def load_data() -> dict:
    profile = json.loads(
        (config.TABLE_DIR / "profiling_summary.json").read_text(encoding="utf-8")
    )
    cleaning = json.loads(
        (config.TABLE_DIR / "cleaning_summary.json").read_text(encoding="utf-8")
    )
    eda = json.loads(
        (config.TABLE_DIR / "eda_summary.json").read_text(encoding="utf-8")
    )
    acquisition = json.loads(
        config.ACQUISITION_JSON.read_text(encoding="utf-8")
    )
    return {
        "profile": profile,
        "cleaning": cleaning,
        "eda": eda,
        "acquisition": acquisition,
        "dq_summary": pd.read_csv(
            config.TABLE_DIR / "tb_data_quality_summary.csv", encoding="utf-8-sig"
        ),
        "missing_keys": pd.read_csv(
            config.TABLE_DIR / "tb_missing_country_year.csv", encoding="utf-8-sig"
        ),
        "dup_summary": pd.read_csv(
            config.TABLE_DIR / "tb_duplicates_summary.csv", encoding="utf-8-sig"
        ),
        "key_dist": pd.read_csv(
            config.TABLE_DIR / "tb_key_distribution.csv", encoding="utf-8-sig"
        ),
        "outliers": pd.read_csv(
            config.TABLE_DIR / "tb_outliers.csv", encoding="utf-8-sig"
        ),
        "desc_raw": pd.read_csv(
            config.TABLE_DIR / "tb_descriptive_raw.csv", encoding="utf-8-sig"
        ),
        "variability": pd.read_csv(
            config.TABLE_DIR / "tb_within_key_variability.csv", encoding="utf-8-sig"
        ),
        "volatility": pd.read_csv(
            config.TABLE_DIR / "tb_population_volatility.csv", encoding="utf-8-sig"
        ),
        "coverage": pd.read_csv(
            config.TABLE_DIR / "tb_country_coverage.csv", encoding="utf-8-sig"
        ),
        "sensitivity": pd.read_csv(
            config.TABLE_DIR / "tb_aggregation_sensitivity.csv", encoding="utf-8-sig"
        ),
        "desc_all": pd.read_csv(
            config.TABLE_DIR / "tb_descriptive_processed.csv", encoding="utf-8-sig"
        ),
        "desc_ind": pd.read_csv(
            config.TABLE_DIR / "tb_descriptive_indonesia.csv", encoding="utf-8-sig"
        ),
        "corr_tests": pd.read_csv(
            config.TABLE_DIR / "tb_correlation_tests.csv", encoding="utf-8-sig"
        ),
        "trends": pd.read_csv(
            config.TABLE_DIR / "tb_trend_tests.csv", encoding="utf-8-sig"
        ),
        "comparison": pd.read_csv(
            config.TABLE_DIR / "tb_country_comparison.csv", encoding="utf-8-sig"
        ),
        "indonesia": pd.read_csv(
            config.TABLE_DIR / "tb_indonesia_yearly_eda.csv", encoding="utf-8-sig"
        ),
        "dictionary": pd.read_csv(
            config.TABLE_DIR / "data_dictionary.csv", encoding="utf-8-sig"
        ),
    }


# ---------------------------------------------------------------------------
# Isi laporan
# ---------------------------------------------------------------------------
def build_story(data: dict) -> list:
    profile = data["profile"]
    cleaning = data["cleaning"]
    eda = data["eda"]
    acquisition = data["acquisition"]
    ind = eda["indonesia"]
    corr = eda["correlation"]
    trend_co2 = eda["trend_co2"]
    trend_temp = eda["trend_temp"]
    comp = eda["comparison"]

    story: list = []

    # ------------------------------------------------------------------
    # Cover
    # ------------------------------------------------------------------
    story.append(Spacer(1, 1.2 * cm))
    story.append(Paragraph("TUGAS KELOMPOK 2", S["CoverKicker"]))
    story.append(
        Paragraph(
            "AKUISISI, KUALITAS DATA, DAN<br/>EXPLORATORY DATA ANALYSIS",
            S["CoverTitle"],
        )
    )
    story.append(
        Paragraph(
            "Analisis Korelasi Emisi CO2 dengan Perubahan Suhu Rata-rata "
            "di Indonesia (2000–2023)",
            S["CoverSubtitle"],
        )
    )
    story.append(Spacer(1, 0.5 * cm))
    story.append(
        HRFlowable(width="80%", thickness=1.2, color=BLUE, spaceBefore=4, spaceAfter=16)
    )
    story.append(
        Paragraph(
            "Laporan Kualitas Data dan Exploratory Data Analysis",
            ParagraphStyle(
                "CoverLabel",
                fontName="DejaVu-Bold",
                fontSize=12,
                textColor=colors.HexColor("#17365D"),
                alignment=TA_CENTER,
                spaceAfter=14,
            ),
        )
    )
    story.append(
        info_table(
            [
                ("Nama", config.STUDENT_NAME),
                ("NIM", config.STUDENT_NIM),
                ("Kelompok", config.GROUP_NAME),
                ("Mata Kuliah", config.COURSE),
                ("Dosen Pengampu", config.LECTURER),
                ("Program Studi", config.PROGRAM),
                ("Fakultas", config.FACULTY),
                ("Universitas", config.UNIVERSITY),
            ],
            [4.2 * cm, 11.0 * cm],
        )
    )
    story.append(Spacer(1, 0.9 * cm))
    story.append(
        Paragraph(
            "PROGRAM STUDI SISTEM INFORMASI<br/>"
            "FAKULTAS ILMU KOMPUTER<br/>"
            "UNIVERSITAS SINGAPERBANGSA KARAWANG<br/>"
            "2026",
            ParagraphStyle(
                "CoverFooter",
                fontName="DejaVu-Bold",
                fontSize=9.5,
                leading=14,
                textColor=GRAY,
                alignment=TA_CENTER,
            ),
        )
    )
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # Kontribusi
    # ------------------------------------------------------------------
    story.append(Paragraph("Pernyataan Kontribusi dan Daftar Anggota", S["H1NoTOC"]))
    story.append(
        Paragraph(
            "Laporan ini disusun oleh Kelompok 8 untuk memenuhi Tugas Kelompok 2 "
            "mata kuliah Pengantar Big Data. Seluruh pengolahan data dilakukan "
            "melalui kode yang disertakan di repositori sehingga hasil dapat "
            "dijalankan ulang dan diverifikasi.",
            S["Body"],
        )
    )
    story.append(
        make_table(
            [
                ["Nama", "NIM", "Kontribusi"],
                [
                    "Apriansyah Maulana",
                    "2410631250042",
                    "Konsep penelitian, perumusan pertanyaan analitik, dan reviu laporan.",
                ],
                [
                    config.STUDENT_NAME,
                    config.STUDENT_NIM,
                    "Akuisisi data, profiling kualitas data, cleaning dan transformasi, "
                    "EDA, visualisasi, serta penyusunan laporan dan artefak.",
                ],
            ],
            [4.0 * cm, 3.2 * cm, 9.8 * cm],
            align_right=set(),
        )
    )
    story.append(Spacer(1, 8))
    story.append(
        Paragraph(
            "<b>Kontribusi pribadi penulis (Faraj Mu'afa Dhamir).</b> Penulis "
            "mengerjakan akuisisi data dan pencatatan metadata, profiling null/"
            "duplikasi/outlier/distribusi/inkonsistensi, penulisan kode cleaning "
            "dan transformasi, pembentukan panel negara-tahun, seluruh analisis "
            "EDA, pembuatan tabel dan gambar, serta penyusunan laporan PDF ini. "
            "Pembagian kontribusi dapat disesuaikan dengan kesepakatan kelompok "
            "sebelum pengumpulan.",
            S["Body"],
        )
    )
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # Daftar isi
    # ------------------------------------------------------------------
    story.append(Paragraph("Daftar Isi", S["H1NoTOC"]))
    toc = TableOfContents()
    toc.levelStyles = [S["TOC1"], S["TOC2"]]
    toc.dotsMinLevel = 0
    story.append(toc)
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # Ringkasan eksekutif
    # ------------------------------------------------------------------
    story.append(Paragraph("Ringkasan Eksekutif", S["H1"]))
    story.append(
        Paragraph(
            "Laporan ini mendokumentasikan akuisisi, profiling kualitas data, "
            "cleaning, integrasi, transformasi, dan exploratory data analysis "
            "(EDA) atas dataset iklim yang telah disetujui pada Tugas 1. "
            "Fokus analisis adalah hubungan antara emisi CO2 per kapita dan suhu "
            "rata-rata di Indonesia pada 2000–2023, serta posisi Indonesia "
            "dibanding India, China, dan USA.",
            S["Body"],
        )
    )
    story.append(
        Paragraph(
            f"Dataset mentah berisi <b>{profile['rows']:,} baris</b> dan "
            f"<b>{profile['columns']} kolom</b>, mencakup <b>{profile['countries']} negara</b> "
            f"dan tahun <b>{profile['years'][0]}–{profile['years'][1]}</b>. "
            f"Setelah agregasi, terbentuk panel <b>{cleaning['panel_rows']} baris</b> "
            f"(15 negara × 24 tahun) dengan <b>{cleaning['panel_observed']} observasi teramati</b> "
            f"dan <b>{cleaning['panel_missing']} negara-tahun hilang</b> "
            f"({id_pct(cleaning['panel_missing'] / cleaning['panel_rows'] * 100)}). "
            f"Indonesia tidak memiliki data untuk tahun "
            f"{' dan '.join(str(y) for y in cleaning['indonesia_missing_years'])}.",
            S["Body"],
        )
    )
    story.append(Paragraph("Temuan utama", S["H2"]))
    story.append(
        bullet(
            f"<b>Tidak ada sel kosong, duplikat persis, atau outlier statistik</b>, "
            f"tetapi terdapat <b>{profile['duplicate_key_rows']:,} baris</b> yang berbagi "
            f"kunci negara-tahun (1–{profile['max_records_per_key']} rekaman per kunci). "
            f"Variabilitas suhu di dalam satu kunci mencapai "
            f"{id_num(float(data['variability'].loc[data['variability']['variabel']=='avg_temperature_c','rata_rata_std_dalam_kunci'].iloc[0]),2)} °C, "
            f"hampir sebesar simpangan baku seluruh data."
        )
    )
    story.append(
        bullet(
            f"<b>Inkonsistensi domain</b>: populasi berfluktuasi hingga "
            f"{id_pct(profile['population_max_change_pct'])} dari tahun sebelumnya "
            f"({profile['population_max_change_country']} {profile['population_max_change_year']}), "
            f"dan suhu Indonesia turun sampai 12,7 °C. Dataset kemungkinan besar "
            f"bersifat sintetis."
        )
    )
    story.append(
        bullet(
            f"<b>Tren CO2 Indonesia</b>: rata-rata {id_num(ind['mean_co2'])} ton/kapita/tahun; "
            f"2000 = {id_num(ind['co2_first'])} dan 2023 = {id_num(ind['co2_last'])} "
            f"({id_pct(ind['co2_pct_change'])}). Slope {id_num(trend_co2['slope'],3)} "
            f"ton/kapita/tahun, p = {id_p(trend_co2['p'])}; tidak signifikan."
        )
    )
    story.append(
        bullet(
            f"<b>Tren suhu Indonesia</b>: rata-rata {id_num(ind['mean_temp'])} °C; "
            f"2000 = {id_num(ind['temp_first'])} °C dan 2023 = {id_num(ind['temp_last'])} °C "
            f"({id_num(ind['temp_change'],2)} °C). Slope {id_num(trend_temp['slope'],3)} °C/tahun, "
            f"p = {id_p(trend_temp['p'])}; tidak signifikan."
        )
    )
    story.append(
        bullet(
            f"<b>Korelasi CO2–suhu Indonesia</b>: r = {id_num(corr['r'],3)} "
            f"(p = {id_p(corr['p'])}; n = {corr['n']}), R² = {id_num(corr['r2'],3)}. "
            f"Korelasi lemah dan tidak signifikan; interval kepercayaan 95% "
            f"[{id_num(corr['ci_low'],3)}; {id_num(corr['ci_high'],3)}] mencakup nol."
        )
    )
    story.append(
        bullet(
            f"<b>Posisi Indonesia</b>: peringkat {ind['rank_co2_mean']} dari 15 negara "
            f"berdasarkan rata-rata CO2 ({id_num(comp['Indonesia']['mean_co2'])} ton/kapita), "
            f"dan peringkat {ind['rank_temp_mean']} berdasarkan rata-rata suhu. "
            f"Perbandingan ini hanya berlaku internal dataset."
        )
    )
    story.append(
        Paragraph(
            "<b>Kesimpulan.</b> Pipeline akuisisi–profiling–cleaning–EDA berhasil "
            "dibangun dan dapat dijalankan ulang. Namun, dataset tidak mendukung "
            "klaim empiris tentang iklim Indonesia: korelasi lemah, tren tidak "
            "signifikan, grain mentah tidak unik, dan terdapat indikasi kuat data "
            "sintetis. Hasil terpenting adalah transparansi metodologis dan "
            "dokumentasi keterbatasan, bukan klaim kausal.",
            S["Body"],
        )
    )

    # Tabel indikator kunci
    indicator_rows = [
        ["Indikator", "Nilai"],
        ["Jumlah baris mentah", id_num(profile["rows"], 0)],
        ["Jumlah kolom", str(profile["columns"])],
        ["Negara / tahun", f"{profile['countries']} / {profile['years'][0]}–{profile['years'][1]}"],
        ["Kombinasi negara-tahun unik", f"{profile['unique_keys']} dari {profile['expected_keys']}"],
        ["Negara-tahun hilang", f"{profile['missing_keys']} ({id_pct(profile['missing_keys']/profile['expected_keys']*100)})"],
        ["Duplikat baris persis", str(profile["exact_duplicates"])],
        ["Baris dengan kunci ganda", id_num(profile["duplicate_key_rows"], 0)],
        ["Outlier IQR / z-score", f"{profile['outliers_iqr']} / {profile['outliers_z3']}"],
        ["Korelasi Indonesia (mean)", f"r = {id_num(corr['r'],3)}; p = {id_p(corr['p'])}"],
        ["R² korelasi Indonesia", id_num(corr["r2"], 3)],
        ["Slope CO2 Indonesia", f"{id_num(trend_co2['slope'],3)} ton/kapita/tahun"],
        ["Slope suhu Indonesia", f"{id_num(trend_temp['slope'],3)} °C/tahun"],
    ]
    add_table(
        story,
        make_table(indicator_rows, [8.5 * cm, 7.5 * cm]),
        "Tabel 1. Ringkasan indikator kunci Tugas 2.",
    )
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # 1. Pendahuluan dan revisi Tugas 1
    # ------------------------------------------------------------------
    story.append(Paragraph("1. Pendahuluan dan Revisi Tugas 1", S["H1"]))
    story.append(Paragraph("1.1 Latar belakang dan pertanyaan analitik", S["H2"]))
    story.append(
        Paragraph(
            "Tugas 1 menetapkan dataset Climate Change Dataset sebagai sumber "
            "analisis dan merumuskan empat pertanyaan: (1) bagaimana tren emisi "
            "CO2 per kapita Indonesia 2000–2023; (2) bagaimana tren suhu rata-rata "
            "Indonesia pada periode yang sama; (3) seberapa kuat korelasi statistik "
            "antara emisi CO2 dan suhu; serta (4) bagaimana posisi Indonesia "
            "dibanding India, China, dan USA. Tugas 2 melanjutkan pekerjaan tersebut "
            "dengan menekankan akuisisi data, kualitas data, dan EDA yang dapat "
            "direproduksi.",
            S["Body"],
        )
    )
    story.append(Paragraph("1.2 Revisi hasil Tugas 1", S["H2"]))
    story.append(
        Paragraph(
            "Beberapa klaim pada Tugas 1 perlu dikoreksi berdasarkan pemeriksaan "
            "langsung terhadap berkas data. Revisi ini bukan sekadar perbaikan "
            "angka, melainkan bagian dari penilaian kualitas data.",
            S["Body"],
        )
    )
    revision_rows = [
        ["Aspek", "Tugas 1", "Temuan Tugas 2", "Tindakan"],
        [
            "Periode data",
            "2000–2023, judul dataset 2000–2024",
            "Data berakhir 2023; tidak ada baris 2024",
            "Periode analisis ditetapkan 2000–2023",
        ],
        [
            "Jumlah data",
            "15 negara × 24 tahun (implisit 360 baris)",
            "1.000 baris mentah; 340 kombinasi negara-tahun unik",
            "Grain mentah dijelaskan; data diagregasi",
        ],
        [
            "Duplikasi",
            "Ditemukan lebih dari satu baris per tahun",
            "660 baris tambahan; 1–8 rekaman per kunci",
            "Agregasi mean; median untuk sensitivitas",
        ],
        [
            "Missing",
            "Belum dilaporkan",
            "20 negara-tahun hilang; Indonesia 2013 dan 2017",
            "Ditandai is_observed = False; tanpa imputasi",
        ],
        [
            "Korelasi",
            "Sangat lemah, mendekati nol",
            "r = -0,091 (raw); 0,176 (mean); 0,064 (median)",
            "Dilaporkan sebagai tidak stabil dan tidak signifikan",
        ],
        [
            "Sifat data",
            "Indikasi simulasi/sintetis",
            "Variabilitas dalam kunci hampir sebesar seluruh data; populasi tidak wajar",
            "Dinyatakan sebagai keterbatasan utama",
        ],
    ]
    add_table(
        story,
        make_table(
            revision_rows,
            [3.0 * cm, 4.6 * cm, 5.4 * cm, 4.0 * cm],
            align_right=set(),
        ),
        "Tabel 2. Revisi klaim Tugas 1 berdasarkan temuan Tugas 2.",
    )
    story.append(Paragraph("1.3 Ruang lingkup dan unit analisis", S["H2"]))
    story.append(
        Paragraph(
            "Unit analisis adalah negara-tahun. Data mentah memiliki beberapa baris "
            "per negara-tahun sehingga tidak dapat dianalisis langsung sebagai panel. "
            "Setelah cleaning, satu baris merepresentasikan satu kombinasi "
            "<b>(country, year)</b>; kunci komposit ini unik pada data olahan. "
            "Target eksploratif adalah <b>avg_temperature_c</b>, sedangkan prediktor "
            "utama adalah <b>co2_emissions_tons_per_capita</b>. Seluruh analisis "
            "bersifat asosiatif, bukan kausal.",
            S["Body"],
        )
    )
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # 2. Akuisisi data
    # ------------------------------------------------------------------
    story.append(Paragraph("2. Akuisisi Data", S["H1"]))
    story.append(Paragraph("2.1 Sumber dan metadata", S["H2"]))
    story.append(
        Paragraph(
            "Data diunduh pada 4 Desember 2026 dan disimpan tanpa perubahan di "
            "folder <b>data/raw/</b>. Metadata akuisisi dicatat dalam berkas JSON "
            "agar versi, tanggal akses, parameter, ukuran, dan checksum dapat "
            "diverifikasi ulang.",
            S["Body"],
        )
    )
    file_info = acquisition["file"]
    metadata_rows = [
        ("Judul dataset", acquisition["dataset_title"]),
        ("Penerbit", acquisition["publisher"]),
        ("URL sumber", acquisition["source_url"]),
        ("URL mirror", acquisition["mirror_url"]),
        ("Lisensi", acquisition["license"]),
        ("Versi", acquisition["version"]),
        ("Tanggal akses", acquisition["access_date"]),
        ("Berkas", file_info["name"]),
        ("Ukuran", f"{id_num(file_info['size_bytes'], 0)} byte"),
        ("SHA-256", file_info["sha256"]),
        ("Jumlah baris / kolom", f"{id_num(profile['rows'], 0)} / {profile['columns']}"),
        ("Negara / tahun", f"{profile['countries']} / {profile['years'][0]}–{profile['years'][1]}"),
    ]
    add_table(
        story,
        info_table(metadata_rows, [4.3 * cm, 12.3 * cm]),
        "Tabel 3. Metadata akuisisi data.",
    )
    story.append(Paragraph("2.2 Parameter, checksum, dan integritas", S["H2"]))
    story.append(
        Paragraph(
            "Akuisisi dilakukan dengan metode HTTP GET, mode berkas penuh, tanpa "
            "filter, tanpa sampling, dan tanpa transformasi. Checksum SHA-256 "
            "digunakan untuk memastikan berkas mentah tidak berubah. Prinsip "
            "integritas yang dipegang adalah: data mentah tidak boleh diedit "
            "manual; seluruh perubahan harus melalui kode; dan setiap keluaran "
            "harus dapat dihasilkan ulang dari berkas mentah.",
            S["Body"],
        )
    )
    story.append(
        Paragraph(
            "<b>Catatan akses Kaggle.</b> API Kaggle mengembalikan HTTP 403 tanpa "
            "kredensial. Oleh karena itu, berkas diambil dari mirror publik yang "
            "memuat dataset dengan karakteristik identik (1.000 baris, 15 negara, "
            "2000–2023). Checksum berkas yang dipakai dicatat, dan pipeline "
            "mendukung penggantian dengan berkas Kaggle asli tanpa mengubah kode "
            "analisis. Transparansi ini penting agar pembaca mengetahui jalur "
            "perolehan data.",
            S["Body"],
        )
    )
    story.append(Paragraph("2.3 Struktur repositori", S["H2"]))
    repo_rows = [
        ["Folder", "Isi", "Peran"],
        ["data/raw/", "climate_change_dataset.csv, acquisition_metadata.json", "Data mentah tanpa perubahan"],
        ["data/processed/", "records clean, panel negara-tahun, subset Indonesia, referensi negara", "Data siap analisis"],
        ["src/", "acquire_data.py, profile_data.py, clean_transform.py, eda.py, build_report.py", "Kode pipeline"],
        ["tables/", "Tabel profiling, EDA, kamus data, ringkasan JSON", "Artefak tabel"],
        ["figures/", "10 visualisasi EDA", "Artefak gambar"],
        ["docs/", "Laporan kualitas data, catatan cleaning, kamus data, draf artikel, PDF", "Dokumentasi"],
    ]
    add_table(
        story,
        make_table(repo_rows, [3.2 * cm, 8.4 * cm, 5.0 * cm], align_right=set()),
        "Tabel 4. Struktur repositori dan peran setiap folder.",
    )
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # 3. Kamus data
    # ------------------------------------------------------------------
    story.append(Paragraph("3. Kamus Data", S["H1"]))
    story.append(Paragraph("3.1 Grain, kunci, target, dan missing", S["H2"]))
    story.append(
        Paragraph(
            "Grain data mentah adalah satu rekaman per baris, dengan kunci "
            "<b>(country, year)</b> yang tidak unik. Grain data olahan adalah satu "
            "baris per kombinasi negara-tahun pada panel 15 negara × 24 tahun. "
            "Kunci komposit <b>(country, year)</b> unik pada data olahan. Target "
            "eksploratif adalah <b>avg_temperature_c</b>; prediktor utama adalah "
            "<b>co2_emissions_tons_per_capita</b>. Data mentah tidak memiliki sel "
            "kosong, tetapi panel memiliki 20 negara-tahun tidak teramati (5,56%).",
            S["Body"],
        )
    )
    story.append(Paragraph("3.2 Variabel utama", S["H2"]))
    main_dict = data["dictionary"][
        data["dictionary"]["nama_kolom"].isin(
            [
                "country",
                "year",
                "avg_temperature_c",
                "co2_emissions_tons_per_capita",
                "sea_level_rise_mm",
                "rainfall_mm",
                "population",
                "renewable_energy_pct",
                "extreme_weather_events",
                "forest_area_pct",
            ]
        )
    ].copy()
    add_table(
        story,
        df_table(
            main_dict,
            ["nama_kolom", "tipe", "satuan", "peran", "missing"],
            ["Kolom", "Tipe", "Satuan", "Peran", "Missing"],
            [4.9 * cm, 1.7 * cm, 3.2 * cm, 3.0 * cm, 3.6 * cm],
        ),
        "Tabel 5. Kamus variabel utama.",
    )
    story.append(Paragraph("3.3 Variabel turunan", S["H2"]))
    derived = data["dictionary"][
        data["dictionary"]["nama_kolom"].isin(
            [
                "decade",
                "temp_anomaly_c",
                "co2_change_from_2000",
                "temp_change_from_2000",
                "co2_index_2000",
                "n_records",
                "is_observed",
                "region",
                "income_group",
            ]
        )
    ].copy()
    add_table(
        story,
        df_table(
            derived,
            ["nama_kolom", "tipe", "satuan", "deskripsi"],
            ["Kolom", "Tipe", "Satuan", "Deskripsi"],
            [3.6 * cm, 1.8 * cm, 2.8 * cm, 8.4 * cm],
        ),
        "Tabel 6. Variabel turunan hasil transformasi dan integrasi.",
    )
    story.append(
        Paragraph(
            "Kamus data lengkap (29 kolom) tersedia di "
            "<b>docs/data_dictionary.md</b> dan <b>tables/data_dictionary.csv</b>. "
            "Setiap variabel mencantumkan tipe, satuan, peran, grain, dan status "
            "missing agar pembaca dapat menelusuri asal setiap kolom.",
            S["Body"],
        )
    )
    regions = sorted({meta["region"] for meta in config.COUNTRY_META.values()})
    incomes = sorted({meta["income_group"] for meta in config.COUNTRY_META.values()})
    story.append(
        Paragraph(
            "<b>Kategori dan nilai unik.</b> Kolom <b>country</b> memiliki 15 "
            "kategori: " + ", ".join(sorted(config.COUNTRY_META)) + ". Kolom "
            "<b>region</b> mencakup " + ", ".join(regions) + ", sedangkan "
            "<b>income_group</b> mencakup " + ", ".join(incomes) + ". Penanda "
            "boolean <b>is_asean</b> dan <b>is_comparator</b> bernilai Ya/Tidak. "
            "Rincian satuan dan kategori juga tersedia di "
            "<b>docs/data_dictionary.md</b>.",
            S["Body"],
        )
    )
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # 4. Profiling kualitas data
    # ------------------------------------------------------------------
    story.append(Paragraph("4. Profiling Kualitas Data", S["H1"]))
    story.append(Paragraph("4.1 Ringkasan kualitas", S["H2"]))
    story.append(
        Paragraph(
            "Profiling dilakukan oleh <b>src/profile_data.py</b> tanpa mengubah "
            "data mentah. Pemeriksaan mencakup kelengkapan, duplikasi, outlier, "
            "distribusi, inkonsistensi, label, dan perubahan skema. Ringkasan "
            "indikator disajikan pada Tabel 7.",
            S["Body"],
        )
    )
    add_table(
        story,
        df_table(
            data["dq_summary"],
            ["metrik", "nilai"],
            ["Metrik", "Nilai"],
            [9.0 * cm, 7.0 * cm],
        ),
        "Tabel 7. Ringkasan kualitas data.",
    )
    story.append(Paragraph("4.2 Kelengkapan dan missing", S["H2"]))
    story.append(
        Paragraph(
            f"Secara sel, tidak ada missing value: 0 dari "
            f"{id_num(profile['rows'] * profile['columns'], 0)} sel. Namun, pada level "
            f"kombinasi negara-tahun terdapat "
            f"<b>{profile['missing_keys']} kombinasi hilang</b> "
            f"({id_pct(profile['missing_keys']/profile['expected_keys']*100)}). "
            f"Indonesia kehilangan tahun 2013 dan 2017. Missing ini dipertahankan "
            f"sebagai baris kosong bertanda <b>is_observed = False</b>; tidak ada "
            f"imputasi pada data analitis.",
            S["Body"],
        )
    )
    missing = data["missing_keys"].copy()
    # Bagi menjadi dua kolom agar tabel 20 baris tetap ringkas.
    half = (len(missing) + 1) // 2
    left = missing.iloc[:half].reset_index(drop=True)
    right = missing.iloc[half:].reset_index(drop=True)
    missing_rows = [["Negara", "Tahun", "Negara", "Tahun"]]
    for i in range(half):
        l = left.iloc[i] if i < len(left) else None
        r = right.iloc[i] if i < len(right) else None
        missing_rows.append(
            [
                l["negara"] if l is not None else "",
                str(int(l["tahun"])) if l is not None else "",
                r["negara"] if r is not None else "",
                str(int(r["tahun"])) if r is not None else "",
            ]
        )
    add_table(
        story,
        make_table(missing_rows, [4.2 * cm, 2.2 * cm, 4.2 * cm, 2.2 * cm]),
        "Tabel 8. Kombinasi negara-tahun yang tidak tersedia pada dataset sumber.",
    )
    story.append(Paragraph("4.3 Duplikasi dan grain", S["H2"]))
    story.append(
        Paragraph(
            f"Tidak ada duplikat baris persis. Namun, kunci <b>(country, year)</b> "
            f"tidak unik: <b>{profile['duplicate_key_rows']:,} baris</b> berbagi kunci "
            f"dengan baris lain, dengan {id_num(profile['mean_records_per_key'], 2)} "
            f"rekaman per kunci secara rata-rata dan maksimum "
            f"{profile['max_records_per_key']} "
            f"rekaman. Baris-baris tersebut bukan pengukuran berulang yang konsisten; "
            f"oleh karena itu data diagregasi ke level negara-tahun.",
            S["Body"],
        )
    )
    add_table(
        story,
        df_table(
            data["dup_summary"],
            ["metrik", "nilai"],
            ["Metrik", "Nilai"],
            [9.0 * cm, 7.0 * cm],
        ),
        "Tabel 9. Ringkasan duplikasi dan grain.",
    )
    add_table(
        story,
        df_table(
            data["key_dist"],
            ["jumlah_rekaman_per_kunci", "jumlah_kunci", "jumlah_baris"],
            ["Rekaman per kunci", "Jumlah kunci", "Jumlah baris"],
            [5.0 * cm, 4.0 * cm, 4.0 * cm],
            align_right={0, 1, 2},
        ),
        "Tabel 10. Distribusi jumlah rekaman per kunci negara-tahun.",
    )
    story.append(Paragraph("4.4 Outlier", S["H2"]))
    story.append(
        Paragraph(
            "Outlier diperiksa dengan aturan 1,5 × IQR dan ambang |z| > 3. "
            "Tidak ada observasi yang melewati kedua ambang tersebut. Rentang "
            "nilai juga berada di dalam batas validasi domain yang wajar secara "
            "numerik. Ketiadaan outlier statistik tidak berarti data bersih; "
            "inkonsistensi domain dibahas pada Bagian 4.6.",
            S["Body"],
        )
    )
    outlier_view = data["outliers"].copy()
    for column in ("q1", "q3", "iqr", "batas_bawah", "batas_atas"):
        outlier_view[column] = outlier_view[column].map(id_compact)
    add_table(
        story,
        df_table(
            outlier_view,
            ["variabel", "q1", "q3", "iqr", "batas_bawah", "batas_atas", "outlier_iqr", "outlier_z3"],
            ["Variabel", "Q1", "Q3", "IQR", "Batas bawah", "Batas atas", "Outlier IQR", "|z|>3"],
            [4.0 * cm, 2.0 * cm, 2.0 * cm, 2.0 * cm, 2.0 * cm, 2.0 * cm, 1.4 * cm, 1.4 * cm],
            align_right={1, 2, 3, 4, 5, 6, 7},
        ),
        "Tabel 11. Pemeriksaan outlier per variabel (nilai besar diringkas dalam juta/miliar).",
    )
    story.append(Paragraph("4.5 Distribusi", S["H2"]))
    story.append(
        Paragraph(
            "Distribusi seluruh variabel numerik cukup lebar dan hampir simetris. "
            "Variabel populasi memiliki skala jutaan hingga miliaran sehingga "
            "dibaca terpisah. Histogram dan boxplot disajikan pada Gambar 6 dan "
            "Gambar 8 di bagian EDA. Tabel 12 merangkum statistik deskriptif data "
            "mentah.",
            S["Body"],
        )
    )
    add_table(
        story,
        df_table(
            format_population_row(data["desc_raw"]),
            ["variabel", "n", "mean", "std", "min", "median", "max", "skew"],
            ["Variabel", "n", "Mean", "Std", "Min", "Median", "Max", "Skew"],
            [3.0 * cm, 0.9 * cm, 2.4 * cm, 2.4 * cm, 2.3 * cm, 2.3 * cm, 2.3 * cm, 1.4 * cm],
            digits={"mean": 2, "std": 2, "min": 2, "median": 2, "max": 2, "skew": 3},
            align_right={1, 2, 3, 4, 5, 6, 7},
        ),
        "Tabel 12. Statistik deskriptif data mentah (n = 1.000).",
    )
    story.append(Paragraph("4.6 Inkonsistensi dan validasi domain", S["H2"]))
    story.append(
        Paragraph(
            "Variabilitas di dalam satu kunci negara-tahun hampir sebesar "
            "variabilitas seluruh dataset. Rasio rata-rata simpangan baku dalam "
            "kunci terhadap simpangan baku keseluruhan mendekati 1 untuk hampir "
            "semua variabel. Ini menunjukkan baris-baris tersebut bukan pengukuran "
            "berulang dari fenomena yang sama, melainkan sampel acak.",
            S["Body"],
        )
    )
    add_table(
        story,
        df_table(
            data["variability"],
            ["variabel", "std_keseluruhan", "rata_rata_std_dalam_kunci", "rasio_terhadap_std_keseluruhan"],
            ["Variabel", "Std keseluruhan", "Std dalam kunci", "Rasio"],
            [5.0 * cm, 3.6 * cm, 4.2 * cm, 2.6 * cm],
            digits={
                "std_keseluruhan": 3,
                "rata_rata_std_dalam_kunci": 3,
                "rasio_terhadap_std_keseluruhan": 2,
            },
            align_right={1, 2, 3},
        ),
        "Tabel 13. Variabilitas di dalam kunci negara-tahun.",
    )
    vol = data["volatility"].head(5).copy()
    add_table(
        story,
        df_table(
            vol,
            ["negara", "perubahan_populasi_maks_pct", "tahun"],
            ["Negara", "Perubahan populasi maksimum", "Tahun"],
            [5.0 * cm, 6.5 * cm, 2.5 * cm],
            digits={"perubahan_populasi_maks_pct": 2},
            align_right={1, 2},
        ),
        "Tabel 14. Lima lonjakan populasi tahunan terbesar (indikasi inkonsistensi).",
    )
    story.append(
        Paragraph(
            f"Contoh paling mencolok adalah {profile['population_max_change_country']} "
            f"pada {profile['population_max_change_year']} yang berubah "
            f"{id_pct(profile['population_max_change_pct'])} dari tahun sebelumnya. "
            f"Suhu Indonesia juga berkisar 12,7–29,1 °C, dengan nilai minimum yang "
            f"tidak konsisten dengan iklim tropis. Label <b>UK</b> dan <b>USA</b> "
            f"memakai singkatan, sedangkan negara lain memakai nama penuh. Semua "
            f"temuan ini dicatat sebagai keterbatasan, bukan diperbaiki dengan "
            f"asumsi yang tidak dapat dipertanggungjawabkan.",
            S["Body"],
        )
    )
    story.append(Paragraph("4.7 Label, skema, dan implikasi", S["H2"]))
    schema_rows = [
        ["Pemeriksaan", "Hasil"],
        ["Jumlah kolom sesuai Data Card", "Ya, 10 kolom"],
        ["Tipe numerik sesuai deskripsi", "Ya, 8 variabel numerik + tahun + negara"],
        ["Rentang tahun", "2000–2023 (bukan 2000–2024)"],
        ["Nama kolom", "Konsisten, tetapi memuat spasi/satuan dan perlu normalisasi"],
        ["Perubahan skema antarsnapshot", "Tidak terdeteksi (satu snapshot)"],
        ["Label negara", "15 kategori; UK dan USA berupa singkatan"],
        ["Nilai di luar rentang validasi", "0"],
    ]
    add_table(
        story,
        make_table(schema_rows, [6.0 * cm, 10.0 * cm], align_right=set()),
        "Tabel 15. Pemeriksaan label dan skema.",
    )
    story.append(
        Paragraph(
            "Implikasi untuk analisis: (1) agregasi wajib sebelum analisis tren; "
            "(2) missing 20 negara-tahun harus dilaporkan; (3) korelasi sensitif "
            "terhadap grain sehingga perlu analisis sensitivitas; (4) klaim kausal "
            "tidak boleh dibuat; dan (5) outlier tidak dihapus karena tidak ada "
            "dasar domain yang kuat.",
            S["Body"],
        )
    )
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # 5. Cleaning, integrasi, transformasi
    # ------------------------------------------------------------------
    story.append(Paragraph("5. Cleaning, Integrasi, dan Transformasi", S["H1"]))
    story.append(Paragraph("5.1 Prinsip", S["H2"]))
    story.append(bullet("Data mentah tidak diedit manual; seluruh perubahan dilakukan oleh kode."))
    story.append(bullet("Nilai yang mencurigakan ditandai, bukan langsung dihapus."))
    story.append(bullet("Missing pada level panel dipertahankan sebagai baris kosong dengan penanda."))
    story.append(bullet("Agregasi utama memakai mean; median disimpan untuk sensitivitas."))
    story.append(Paragraph("5.2 Langkah cleaning", S["H2"]))
    steps = [
        ["Langkah", "Sebelum", "Sesudah", "Keterangan"],
        ["Normalisasi nama kolom", "10 kolom", "10 kolom snake_case", "Pemetaan 1:1"],
        ["Trim label dan cast tipe", "1.000 baris", "1.000 baris", "Country di-strip; tipe numerik di-cast"],
        ["Validasi rentang domain", "1.000 baris", "0 baris ditandai", "Nilai di luar rentang ditandai, tidak dihapus"],
        ["Hapus duplikat persis", "1.000 baris", "1.000 baris", "0 duplikat"],
        ["Tandai kunci ganda", "1.000 baris", "922 baris bertanda", "660 baris tambahan pada kunci ganda"],
        ["Agregasi negara-tahun", "1.000 baris", "340 baris", "Mean untuk analisis; median untuk sensitivitas"],
        ["Bentuk panel lengkap", "340 baris", "360 baris", "20 baris ditandai tidak teramati"],
        ["Integrasi referensi", "15 label", "15 baris referensi", "Region, income group, nama panjang"],
        ["Derivasi variabel", "23 kolom", "28 kolom", "Dekade, anomali, indeks, perubahan"],
    ]
    add_table(
        story,
        make_table(steps, [3.6 * cm, 2.4 * cm, 3.2 * cm, 6.8 * cm], align_right=set()),
        "Tabel 16. Langkah cleaning, integrasi, dan transformasi.",
    )
    story.append(Paragraph("5.3 Agregasi dan sensitivitas", S["H2"]))
    story.append(
        Paragraph(
            "Agregasi mean dipilih karena tidak ada informasi bobot, urutan, atau "
            "metode pengukuran. Untuk menguji ketahanan hasil, agregasi median "
            "dihitung sebagai pembanding. Tabel 17 menunjukkan bahwa korelasi "
            "Indonesia berubah cukup besar menurut grain, sehingga hasil tidak "
            "boleh disimpulkan dari satu angka saja.",
            S["Body"],
        )
    )
    add_table(
        story,
        df_table(
            data["sensitivity"],
            ["level", "n", "r_pearson", "p_value"],
            ["Level agregasi", "n", "r Pearson", "p-value"],
            [6.6 * cm, 2.0 * cm, 3.4 * cm, 3.0 * cm],
            digits={"r_pearson": 3, "p_value": 3},
            align_right={1, 2, 3},
        ),
        "Tabel 17. Sensitivitas korelasi Indonesia terhadap pilihan grain/agregasi.",
    )
    story.append(Paragraph("5.4 Integrasi referensi negara", S["H2"]))
    story.append(
        Paragraph(
            "Tabel referensi negara ditambahkan melalui left join pada kolom "
            "<b>country</b>, sehingga tidak ada baris panel yang hilang atau "
            "bertambah. Atribut yang ditambahkan adalah <b>country_full</b> "
            "(nama panjang), <b>region</b>, <b>income_group</b>, <b>is_asean</b>, "
            "dan <b>is_comparator</b>. Integrasi ini memperkaya konteks tanpa "
            "mengubah nilai pengukuran.",
            S["Body"],
        )
    )
    story.append(Paragraph("5.5 Transformasi", S["H2"]))
    transform_rows = [
        ["Variabel turunan", "Rumus", "Tujuan"],
        ["decade", "(year // 10) * 10", "Agregasi deskriptif per dekade"],
        ["temp_baseline_2000_2004", "Rata-rata suhu 2000–2004 per negara", "Baseline anomali"],
        ["temp_anomaly_c", "avg_temperature_c - baseline", "Perubahan relatif"],
        ["co2_change_from_2000", "co2 - co2_2000", "Perubahan absolut"],
        ["temp_change_from_2000", "temp - temp_2000", "Perubahan absolut"],
        ["co2_index_2000", "co2 / co2_2000 * 100", "Indeks 2000 = 100"],
        ["n_records", "Jumlah baris mentah per negara-tahun", "Transparansi agregasi"],
        ["is_observed", "n_records > 0", "Penanda missing panel"],
    ]
    add_table(
        story,
        make_table(transform_rows, [4.4 * cm, 7.4 * cm, 4.2 * cm], align_right=set()),
        "Tabel 18. Variabel turunan dan tujuannya.",
    )
    story.append(Paragraph("5.6 Output data", S["H2"]))
    output_rows = [
        ["Berkas", "Grain", "Baris", "Keterangan"],
        ["data/raw/climate_change_dataset.csv", "Rekaman mentah", "1.000", "Tidak diubah"],
        ["data/processed/climate_change_records_clean.csv", "Rekaman baris-level", "1.000", "Nama kolom dan tipe standar"],
        ["data/processed/climate_change_country_year.csv", "Negara-tahun", "360", "Panel lengkap siap EDA"],
        ["data/processed/indonesia_yearly.csv", "Negara-tahun", "24", "Subset Indonesia"],
        ["data/processed/country_reference.csv", "Negara", "15", "Tabel referensi integrasi"],
    ]
    add_table(
        story,
        make_table(output_rows, [7.0 * cm, 3.2 * cm, 1.6 * cm, 4.2 * cm], align_right={2}),
        "Tabel 19. Berkas keluaran data olahan.",
    )
    story.append(
        Paragraph(
            "Seluruh keluaran dapat dihasilkan ulang dengan menjalankan "
            "<b>python -m src.run_pipeline</b> dari root repositori. Berkas mentah "
            "tidak pernah ditimpa oleh tahap cleaning.",
            S["Body"],
        )
    )
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # 6. EDA
    # ------------------------------------------------------------------
    story.append(Paragraph("6. Exploratory Data Analysis", S["H1"]))
    story.append(Paragraph("6.1 Metode", S["H2"]))
    story.append(
        Paragraph(
            "EDA dilakukan pada panel negara-tahun hasil cleaning. Metode yang "
            "digunakan adalah statistik deskriptif, regresi linear sederhana nilai "
            "terhadap tahun, korelasi Pearson dan Spearman, regresi linear CO2 vs "
            "suhu, serta perbandingan antarnegara. Tingkat signifikansi yang "
            "dipakai adalah alpha 0,05, tetapi p-value dilaporkan apa adanya agar "
            "pembaca dapat menilai sendiri. Seluruh visualisasi dibuat oleh "
            "<b>src/eda.py</b>.",
            S["Body"],
        )
    )
    story.append(Paragraph("6.2 Statistik deskriptif", S["H2"]))
    add_table(
        story,
        df_table(
            format_population_row(data["desc_all"]),
            ["variabel", "n", "mean", "std", "min", "median", "max", "skew"],
            ["Variabel", "n", "Mean", "Std", "Min", "Median", "Max", "Skew"],
            [3.0 * cm, 0.9 * cm, 2.4 * cm, 2.4 * cm, 2.3 * cm, 2.3 * cm, 2.3 * cm, 1.4 * cm],
            digits={"mean": 2, "std": 2, "min": 2, "median": 2, "max": 2, "skew": 3},
            align_right={1, 2, 3, 4, 5, 6, 7},
        ),
        "Tabel 20. Statistik deskriptif panel teramati (n = 340).",
    )
    add_table(
        story,
        df_table(
            format_population_row(data["desc_ind"]),
            ["variabel", "n", "mean", "std", "min", "median", "max", "skew"],
            ["Variabel", "n", "Mean", "Std", "Min", "Median", "Max", "Skew"],
            [3.0 * cm, 0.9 * cm, 2.4 * cm, 2.4 * cm, 2.3 * cm, 2.3 * cm, 2.3 * cm, 1.4 * cm],
            digits={"mean": 2, "std": 2, "min": 2, "median": 2, "max": 2, "skew": 3},
            align_right={1, 2, 3, 4, 5, 6, 7},
        ),
        "Tabel 21. Statistik deskriptif Indonesia (n = 22).",
    )

    # Q1
    story.append(Paragraph("6.3 Pertanyaan 1 — Tren emisi CO2 Indonesia", S["H2"]))
    add_figure(
        story,
        "fig_01_tren_co2_indonesia.png",
        "Gambar 1. Tren emisi CO2 per kapita Indonesia, 2000–2023. Garis putus-putus "
        "menandai tahun yang tidak tersedia (2013 dan 2017).",
    )
    story.append(
        Paragraph(
            f"Rata-rata emisi CO2 per kapita Indonesia adalah "
            f"<b>{id_num(ind['mean_co2'])} ton/kapita/tahun</b>. Nilai 2000 sebesar "
            f"{id_num(ind['co2_first'])} dan 2023 sebesar {id_num(ind['co2_last'])}, "
            f"sehingga terjadi perubahan {id_num(ind['co2_change'],2)} ton/kapita "
            f"({id_pct(ind['co2_pct_change'])}). Slope regresi linear terhadap tahun "
            f"adalah <b>{id_num(trend_co2['slope'],3)} ton/kapita/tahun</b> dengan "
            f"p = {id_p(trend_co2['p'])} dan R² = {id_num(trend_co2['r2'],3)}. "
            f"Korelasi peringkat tahun vs CO2 adalah rho = {id_num(trend_co2['spearman_rho'],3)} "
            f"(p = {id_p(trend_co2['spearman_p'])}).",
            S["Body"],
        )
    )
    story.append(
        Paragraph(
            "Arah slope dan selisih awal–akhir dapat berbeda karena fluktuasi "
            "tahunan yang besar. Keduanya tidak menunjukkan tren yang signifikan "
            "secara statistik. Fluktuasi dari 3,45 hingga 16,70 ton/kapita jauh "
            "lebih besar daripada perubahan rata-rata per tahun, sehingga narasi "
            "kenaikan atau penurunan mulus tidak didukung data.",
            S["Body"],
        )
    )

    # Q2
    story.append(Paragraph("6.4 Pertanyaan 2 — Tren suhu Indonesia", S["H2"]))
    add_figure(
        story,
        "fig_02_tren_suhu_indonesia.png",
        "Gambar 2. Tren suhu rata-rata Indonesia, 2000–2023, dengan baseline "
        "2000–2004 dan penanda tahun tanpa data.",
    )
    story.append(
        Paragraph(
            f"Rata-rata suhu Indonesia adalah <b>{id_num(ind['mean_temp'])} °C</b>. "
            f"Nilai 2000 sebesar {id_num(ind['temp_first'])} °C dan 2023 sebesar "
            f"{id_num(ind['temp_last'])} °C, dengan perubahan "
            f"{id_num(ind['temp_change'],2)} °C. Slope regresi adalah "
            f"<b>{id_num(trend_temp['slope'],3)} °C/tahun</b>, tetapi "
            f"p = {id_p(trend_temp['p'])} dan R² = {id_num(trend_temp['r2'],3)}; "
            f"tidak signifikan pada alpha 0,05. Korelasi peringkat tahun vs suhu "
            f"adalah rho = {id_num(trend_temp['spearman_rho'],3)} "
            f"(p = {id_p(trend_temp['spearman_p'])}).",
            S["Body"],
        )
    )
    story.append(
        Paragraph(
            "Variasi antartahun sangat besar dan nilai suhu tidak konsisten dengan "
            "iklim tropis. Oleh karena itu, tren ini tidak boleh ditafsirkan "
            "sebagai perubahan iklim Indonesia yang sebenarnya. Grafik ini lebih "
            "tepat dibaca sebagai ilustrasi keterbatasan data.",
            S["Body"],
        )
    )

    # Q3
    story.append(Paragraph("6.5 Pertanyaan 3 — Korelasi CO2 dan suhu", S["H2"]))
    add_figure(
        story,
        "fig_03_scatter_co2_suhu_indonesia.png",
        "Gambar 3. Scatter emisi CO2 per kapita vs suhu rata-rata Indonesia, "
        "dengan garis regresi dan interval kepercayaan statistik.",
    )
    add_table(
        story,
        df_table(
            data["corr_tests"],
            ["uji", "statistik", "p_value", "n"],
            ["Uji", "Statistik", "p-value", "n"],
            [7.0 * cm, 3.0 * cm, 3.0 * cm, 1.5 * cm],
            digits={"statistik": 3, "p_value": 3},
            align_right={1, 2, 3},
        ),
        "Tabel 22. Uji korelasi dan regresi CO2 vs suhu Indonesia.",
    )
    story.append(
        Paragraph(
            f"Korelasi Pearson adalah <b>r = {id_num(corr['r'],3)}</b> "
            f"(p = {id_p(corr['p'])}; n = {corr['n']}), dengan "
            f"<b>R² = {id_num(corr['r2'],3)}</b>. Artinya CO2 hanya menjelaskan "
            f"sekitar {id_pct(corr['r2']*100)} variasi suhu. Interval kepercayaan "
            f"95% untuk r adalah [{id_num(corr['ci_low'],3)}; "
            f"{id_num(corr['ci_high'],3)}] dan mencakup nol. Korelasi Spearman juga "
            f"lemah (rho = {id_num(corr['spearman_rho'],3)}; "
            f"p = {id_p(corr['spearman_p'])}).",
            S["Body"],
        )
    )
    story.append(
        Paragraph(
            "Analisis sensitivitas menunjukkan hasil berubah menurut grain: "
            f"r = {id_num(cleaning['r_raw_indonesia'],3)} pada baris mentah, "
            f"{id_num(cleaning['r_mean_indonesia'],3)} pada agregasi mean, dan "
            f"{id_num(cleaning['r_median_indonesia'],3)} pada agregasi median. "
            "Ketidakstabilan ini menegaskan bahwa dataset tidak mendukung klaim "
            "hubungan yang kuat. Tidak ada dasar untuk menyimpulkan kausalitas.",
            S["Body"],
        )
    )
    add_figure(
        story,
        "fig_07_heatmap_korelasi.png",
        "Gambar 4. Matriks korelasi Pearson antar variabel numerik Indonesia.",
    )
    story.append(
        Paragraph(
            "Heatmap menunjukkan bahwa korelasi suhu dengan variabel lain umumnya "
            "lemah. Beberapa pasangan variabel lain memiliki korelasi moderat yang "
            "kemungkinan besar merupakan artefak data acak, bukan hubungan "
            "substantif. Nilai korelasi tidak boleh ditafsirkan tanpa melihat "
            "kualitas data dan ukuran sampel.",
            S["Body"],
        )
    )

    # Q4
    story.append(Paragraph("6.6 Pertanyaan 4 — Perbandingan dengan India, China, dan USA", S["H2"]))
    add_figure(
        story,
        "fig_04_perbandingan_co2_negara.png",
        "Gambar 5. Perbandingan emisi CO2 per kapita Indonesia, India, China, dan USA.",
    )
    add_figure(
        story,
        "fig_05_perbandingan_suhu_negara.png",
        "Gambar 6. Perbandingan suhu rata-rata Indonesia, India, China, dan USA.",
    )
    comparison = data["comparison"].copy()
    comparison = comparison[
        [
            "negara",
            "mean_co2",
            "mean_temp",
            "co2_pct_change",
            "temp_change",
            "rank_co2_mean",
        ]
    ]
    add_table(
        story,
        df_table(
            comparison,
            ["negara", "mean_co2", "mean_temp", "co2_pct_change", "temp_change", "rank_co2_mean"],
            ["Negara", "Mean CO2", "Mean suhu", "Perubahan CO2 (%)", "Perubahan suhu (°C)", "Peringkat CO2"],
            [3.6 * cm, 2.4 * cm, 2.4 * cm, 3.2 * cm, 3.2 * cm, 2.2 * cm],
            digits={
                "mean_co2": 2,
                "mean_temp": 2,
                "co2_pct_change": 1,
                "temp_change": 2,
            },
            align_right={1, 2, 3, 4, 5},
        ),
        "Tabel 23. Perbandingan statistik antarnegara (15 negara).",
    )
    story.append(
        Paragraph(
            f"Berdasarkan rata-rata CO2 per kapita, Indonesia berada di peringkat "
            f"<b>{ind['rank_co2_mean']} dari 15</b> negara "
            f"({id_num(comp['Indonesia']['mean_co2'])} ton/kapita), di bawah "
            f"UK (12,50), USA ({id_num(comp['USA']['mean_co2'])}), Brazil (11,68), "
            f"France (11,39), dan China ({id_num(comp['China']['mean_co2'])}), "
            f"tetapi di atas India ({id_num(comp['India']['mean_co2'])}). "
            f"Perubahan CO2 2000–2023 adalah {id_pct(comp['Indonesia']['co2_pct_change'])} "
            f"untuk Indonesia, {id_pct(comp['India']['co2_pct_change'])} untuk India, "
            f"{id_pct(comp['China']['co2_pct_change'])} untuk China, dan "
            f"{id_pct(comp['USA']['co2_pct_change'])} untuk USA. Rata-rata suhu "
            f"Indonesia berada di peringkat {ind['rank_temp_mean']} dari 15 "
            f"({id_num(ind['mean_temp'])} °C).",
            S["Body"],
        )
    )
    story.append(
        Paragraph(
            "Pola perbandingan ini tidak dapat dipakai untuk menyimpulkan posisi "
            "riil Indonesia di dunia karena dataset hanya memuat 15 negara dan "
            "nilainya indikatif/sintetis. Perbandingan tetap berguna sebagai "
            "latihan membaca tren dan sebagai pembanding internal dataset.",
            S["Body"],
        )
    )

    # Distribusi
    story.append(Paragraph("6.7 Distribusi dan outlier", S["H2"]))
    add_figure(
        story,
        "fig_06_distribusi_variabel.png",
        "Gambar 7. Distribusi variabel numerik pada panel negara-tahun (n = 340).",
    )
    add_figure(
        story,
        "fig_08_boxplot_variabel.png",
        "Gambar 8. Boxplot variabel numerik untuk pemeriksaan outlier visual.",
    )
    story.append(
        Paragraph(
            "Distribusi seluruh variabel cukup lebar dan hampir simetris. Boxplot "
            "tidak menampilkan outlier statistik yang mencolok, konsisten dengan "
            "profiling (IQR = 0; |z| > 3 = 0). Namun, rentang suhu dan fluktuasi "
            "populasi tetap tidak wajar secara domain. Outlier statistik yang "
            "tidak terdeteksi bukan bukti data berkualitas baik.",
            S["Body"],
        )
    )

    # Kelengkapan
    story.append(Paragraph("6.8 Kelengkapan panel", S["H2"]))
    add_figure(
        story,
        "fig_09_kelengkapan_panel.png",
        "Gambar 9. Heatmap jumlah rekaman mentah per negara-tahun; tanda × "
        "menunjukkan sel yang tidak tersedia.",
    )
    add_figure(
        story,
        "fig_10_tahun_teramati.png",
        "Gambar 10. Jumlah tahun teramati per negara dari 24 tahun yang diharapkan.",
    )
    story.append(
        Paragraph(
            f"Panel memiliki {cleaning['panel_missing']} sel negara-tahun kosong "
            f"({id_pct(cleaning['panel_missing']/cleaning['panel_rows']*100)}). "
            f"Indonesia kehilangan 2013 dan 2017. Negara dengan kelengkapan "
            f"terendah adalah Australia dan Japan (masing-masing 21 tahun "
            f"teramati). Missing tidak diimputasi pada data analitis.",
            S["Body"],
        )
    )

    # Ringkasan temuan
    story.append(Paragraph("6.9 Ringkasan temuan EDA", S["H2"]))
    finding_rows = [
        ["Pertanyaan", "Jawaban singkat", "Statistik kunci"],
        [
            "Tren CO2 Indonesia",
            "Fluktuatif; tidak ada tren signifikan",
            f"Slope {id_num(trend_co2['slope'],3)}/tahun; p = {id_p(trend_co2['p'])}; R² = {id_num(trend_co2['r2'],3)}",
        ],
        [
            "Tren suhu Indonesia",
            "Fluktuatif; tidak ada tren signifikan",
            f"Slope {id_num(trend_temp['slope'],3)} °C/tahun; p = {id_p(trend_temp['p'])}; R² = {id_num(trend_temp['r2'],3)}",
        ],
        [
            "Korelasi CO2–suhu",
            "Lemah dan tidak signifikan",
            f"r = {id_num(corr['r'],3)}; p = {id_p(corr['p'])}; R² = {id_num(corr['r2'],3)}",
        ],
        [
            "Posisi Indonesia",
            "Peringkat 6/15 CO2; 13/15 suhu",
            f"Mean CO2 {id_num(comp['Indonesia']['mean_co2'])}; mean suhu {id_num(ind['mean_temp'])} °C",
        ],
    ]
    add_table(
        story,
        make_table(finding_rows, [3.6 * cm, 6.0 * cm, 6.4 * cm], align_right=set()),
        "Tabel 24. Ringkasan jawaban atas pertanyaan analitik.",
    )
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # 7. Kesimpulan dan keterbatasan
    # ------------------------------------------------------------------
    story.append(Paragraph("7. Kesimpulan dan Keterbatasan", S["H1"]))
    story.append(Paragraph("7.1 Kesimpulan", S["H2"]))
    story.extend(
        numbered(
            [
                "Dataset berhasil diakuisisi, disimpan tanpa perubahan, dan "
                "diverifikasi dengan checksum SHA-256. Pipeline akuisisi, profiling, "
                "cleaning, transformasi, dan EDA dapat dijalankan ulang.",
                "Kualitas data memiliki masalah mendasar: kunci negara-tahun tidak "
                "unik (660 baris tambahan), 20 negara-tahun hilang, variabilitas "
                "dalam kunci hampir sebesar seluruh data, dan beberapa nilai tidak "
                "masuk akal secara domain. Dataset kemungkinan besar sintetis.",
                "Tren CO2 dan suhu Indonesia tidak signifikan secara statistik. "
                "Fluktuasi tahunan jauh lebih besar daripada tren jangka panjang.",
                "Korelasi CO2–suhu Indonesia lemah (r = 0,176; p = 0,434; "
                "R² = 0,031) dan tidak stabil terhadap pilihan agregasi. Tidak ada "
                "bukti statistik untuk menyimpulkan hubungan yang kuat.",
                "Perbandingan dengan India, China, dan USA hanya berlaku internal "
                "dataset. Indonesia berada di peringkat 6 dari 15 berdasarkan "
                "rata-rata CO2 dan peringkat 13 berdasarkan rata-rata suhu.",
            ]
        )
    )
    story.append(Paragraph("7.2 Keterbatasan", S["H2"]))
    story.append(bullet("Dataset kemungkinan sintetis dan tidak merepresentasikan iklim Indonesia sebenarnya."))
    story.append(bullet("Cakupan hanya 15 negara sehingga tidak representatif secara global."))
    story.append(bullet("Grain mentah tidak unik; agregasi mean berpotensi menghilangkan informasi."))
    story.append(bullet("Terdapat 20 negara-tahun hilang, termasuk Indonesia 2013 dan 2017."))
    story.append(bullet("Analisis bersifat asosiatif, bukan kausal; tidak ada kontrol variabel perancu."))
    story.append(bullet("Nama kolom dan label negara memerlukan normalisasi; UK dan USA memakai singkatan."))
    story.append(Paragraph("7.3 Rekomendasi", S["H2"]))
    story.append(bullet("Gunakan dataset resmi BMKG/NOAA atau sumber primer lain untuk klaim empiris tentang iklim."))
    story.append(bullet("Laporkan grain, jumlah rekaman per kunci, dan status missing pada setiap analisis."))
    story.append(bullet("Sertakan analisis sensitivitas agregasi (mean vs median) untuk variabel yang sensitif."))
    story.append(bullet("Jangan mengimputasi data analitis tanpa justifikasi; pisahkan imputasi visual dari uji statistik."))
    story.append(bullet("Perbarui Data Card Tugas 1: periode 2000–2023, 1.000 baris, 20 negara-tahun hilang."))
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # 8. Draf artikel
    # ------------------------------------------------------------------
    story.append(Paragraph("8. Draf Bagian Artikel: Data dan Persiapan Data", S["H1"]))
    story.append(
        Paragraph(
            "Bagian ini merupakan draf yang dapat langsung diadaptasi menjadi "
            "subbagian <i>Data dan Persiapan Data</i> pada artikel. Angka dan "
            "rujukan tabel/gambar mengikuti hasil pipeline di repositori.",
            S["Body"],
        )
    )
    add_markdown(story, config.DOCS_DIR / "draft_artikel_data.md")
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # Lampiran
    # ------------------------------------------------------------------
    story.append(Paragraph("Lampiran", S["H1"]))
    story.append(Paragraph("A. Daftar artefak", S["H2"]))
    artifact_rows = [
        ["Kategori", "Berkas", "Keterangan"],
        ["Data mentah", "data/raw/climate_change_dataset.csv", "1.000 baris, tidak diubah"],
        ["Metadata", "data/raw/acquisition_metadata.json", "Versi, tanggal, checksum"],
        ["Data olahan", "data/processed/climate_change_country_year.csv", "Panel 360 baris"],
        ["Kamus data", "docs/data_dictionary.md; tables/data_dictionary.csv", "29 kolom"],
        ["Kualitas data", "docs/data_quality_report.md", "Laporan profiling"],
        ["Cleaning", "docs/cleaning_notes.md", "Catatan langkah dan keputusan"],
        ["EDA", "docs/eda_report.md", "Narasi dan tabel EDA"],
        ["Artikel", "docs/draft_artikel_data.md", "Draf bagian Data dan Persiapan Data"],
        ["Gambar", "figures/fig_01 ... fig_10", "10 visualisasi"],
        ["Tabel", "tables/tb_*.csv", "Tabel profiling dan EDA"],
        ["Laporan PDF", str(config.REPORT_PDF.relative_to(config.ROOT)), "Dokumen ini"],
    ]
    add_table(
        story,
        make_table(artifact_rows, [3.0 * cm, 8.0 * cm, 5.6 * cm], align_right=set()),
        "Tabel 25. Daftar artefak Tugas 2.",
    )
    story.append(Paragraph("B. Tabel data Indonesia per tahun", S["H2"]))
    ind_table = data["indonesia"].copy()
    ind_table["is_observed"] = ind_table["is_observed"].map(
        {True: "Ya", False: "Tidak"}
    )
    add_table(
        story,
        df_table(
            ind_table,
            ["year", "is_observed", "n_records", "co2_emissions_tons_per_capita", "avg_temperature_c", "temp_anomaly_c", "co2_index_2000"],
            ["Tahun", "Teramati", "n", "CO2", "Suhu (°C)", "Anomali (°C)", "Indeks CO2"],
            [1.6 * cm, 1.8 * cm, 1.2 * cm, 2.4 * cm, 2.4 * cm, 2.6 * cm, 2.6 * cm],
            digits={
                "co2_emissions_tons_per_capita": 2,
                "avg_temperature_c": 2,
                "temp_anomaly_c": 2,
                "co2_index_2000": 1,
            },
            align_right={0, 2, 3, 4, 5, 6},
        ),
        "Tabel 26. Data Indonesia per tahun (24 baris; 2013 dan 2017 tidak tersedia).",
    )
    story.append(Paragraph("C. Tabel perbandingan negara", S["H2"]))
    comp_full = data["comparison"].copy()
    add_table(
        story,
        df_table(
            comp_full,
            ["negara", "region", "mean_co2", "mean_temp", "co2_pct_change", "temp_change", "rank_co2_mean"],
            ["Negara", "Region", "Mean CO2", "Mean suhu", "ΔCO2 (%)", "ΔSuhu (°C)", "Rank"],
            [3.0 * cm, 3.0 * cm, 2.0 * cm, 2.0 * cm, 2.4 * cm, 2.4 * cm, 1.2 * cm],
            digits={
                "mean_co2": 2,
                "mean_temp": 2,
                "co2_pct_change": 1,
                "temp_change": 2,
            },
            align_right={2, 3, 4, 5, 6},
        ),
        "Tabel 27. Perbandingan seluruh negara pada dataset.",
    )
    story.append(Paragraph("D. Checklist luaran tugas", S["H2"]))
    checklist_rows = [
        ["Luaran", "Status", "Lokasi"],
        ["Laporan kualitas data dan EDA (PDF)", "Selesai", str(config.REPORT_PDF.relative_to(config.ROOT))],
        ["Data mentah dan terolah", "Selesai", "data/raw/; data/processed/"],
        ["Kamus data dan catatan cleaning", "Selesai", "docs/data_dictionary.md; docs/cleaning_notes.md"],
        ["Kode akuisisi, profiling, cleaning, integrasi, transformasi", "Selesai", "src/"],
        ["Tabel dan visualisasi EDA", "Selesai", "tables/; figures/"],
        ["Draf bagian Data dan Persiapan Data", "Selesai", "docs/draft_artikel_data.md"],
        ["Release/tag GitHub tugas-2", "Selesai", "github.com/Akufaraj/climate-change-bigdata/releases/tag/tugas-2"],
    ]
    add_table(
        story,
        make_table(checklist_rows, [7.4 * cm, 2.4 * cm, 6.8 * cm], align_right=set()),
        "Tabel 28. Checklist luaran Tugas 2.",
    )
    story.append(Paragraph("E. Pernyataan reproducibility", S["H2"]))
    story.append(
        Paragraph(
            "Seluruh angka dalam laporan ini dihasilkan oleh kode di folder "
            "<b>src/</b>. Untuk mereproduksi dari awal, jalankan perintah berikut "
            "dari root repositori:",
            S["Body"],
        )
    )
    story.append(
        Paragraph(
            "<font name='DejaVu'>python -m src.run_pipeline</font>",
            ParagraphStyle(
                "Code",
                fontName="DejaVu",
                fontSize=8.6,
                leading=12,
                backColor=colors.HexColor("#F2F2F2"),
                borderPadding=4,
                spaceBefore=3,
                spaceAfter=6,
            ),
        )
    )
    story.append(
        Paragraph(
            "Pipeline akan mengunduh data (jika belum ada), melakukan profiling, "
            "cleaning, EDA, dan membangun laporan PDF. Berkas mentah tidak diubah. "
            "Checksum pada metadata dapat dipakai untuk memverifikasi integritas "
            "data.",
            S["Body"],
        )
    )

    return story


def main() -> Path:
    config.ensure_dirs()
    data = load_data()
    story = build_story(data)
    doc = ReportDoc(str(config.REPORT_PDF))
    doc.multiBuild(story)
    print(f"[report] PDF: {config.REPORT_PDF}")
    print(f"[report] ukuran: {config.REPORT_PDF.stat().st_size:,} byte")
    return config.REPORT_PDF


if __name__ == "__main__":
    main()
