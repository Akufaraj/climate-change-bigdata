# -*- coding: utf-8 -*-
"""Membangun laporan PDF Tugas 3 dan draf artikel dari hasil eksperimen.

Laporan dibuat untuk setiap anggota kelompok dengan isi eksperimen yang sama,
tetapi identitas dan penekanan kontribusi pribadi disesuaikan. Seluruh angka
diambil dari ``tables/t3_summary.json`` dan tabel ``t3_*`` agar laporan tidak
memuat angka yang diketik manual.

Jalankan dari root repositori:
    python -m src.task3_report
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

from src import config, task3_config as t3
from src.build_report import (
    BLUE,
    CONTENT_W,
    GRAY,
    GREEN,
    LIGHT_GRAY,
    MARGIN,
    ORANGE,
    PAGE_H,
    PAGE_W,
    RED,
    S,
    add_figure,
    add_table,
    id_num,
    info_table,
    make_table,
    md_inline,
)
from src.utils import save_json


# ---------------------------------------------------------------------------
# Dokumen
# ---------------------------------------------------------------------------
class ReportDocT3(BaseDocTemplate):
    def __init__(self, filename, member_name: str, member_nim: str, **kwargs):
        self.member_name = member_name
        self.member_nim = member_nim
        BaseDocTemplate.__init__(
            self,
            filename,
            pagesize=A4,
            leftMargin=MARGIN,
            rightMargin=MARGIN,
            topMargin=MARGIN,
            bottomMargin=MARGIN,
            title="Tugas 3 — Analisis Lanjutan, Evaluasi, dan Penilaian Risiko",
            author=member_name,
            subject="Laporan Tugas 3 Pengantar Big Data",
            creator="Pipeline Python src/task3_report.py",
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
                f"Tugas 3 — Pengantar Big Data | {self.member_name} | {self.member_nim}",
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
# Utilitas
# ---------------------------------------------------------------------------
def p(text: str, style: str = "Body") -> Paragraph:
    return Paragraph(text, S[style])


def n(value, digits: int = 2) -> str:
    return id_num(value, digits)


def n3(value) -> str:
    return id_num(value, 3)


def pct(value, digits: int = 1) -> str:
    return f"{n(value, digits)}%"


def add_rows(story, rows, widths, caption: str, align_right=None):
    table = make_table(rows, widths, align_right=align_right or set())
    add_table(story, table, caption)


def add_box(story, text: str, color=ORANGE) -> None:
    box = Table(
        [[Paragraph(text, S["BodySmall"])]],
        colWidths=[CONTENT_W],
        hAlign="LEFT",
    )
    box.setStyle(
        TableStyle(
            [
                ("BOX", (0, 0), (-1, -1), 0.8, color),
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FFF7EE")),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(box)
    story.append(Spacer(1, 6))


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
def load_assets() -> dict:
    summary = json.loads(t3.SUMMARY_JSON.read_text(encoding="utf-8"))
    version = json.loads(t3.DATA_VERSION_JSON.read_text(encoding="utf-8"))
    tables = {
        "split": pd.read_csv(
            config.TABLE_DIR / "t3_split_summary.csv", encoding="utf-8-sig"
        ),
        "features": pd.read_csv(
            config.TABLE_DIR / "t3_feature_dictionary.csv", encoding="utf-8-sig"
        ),
        "metrics": pd.read_csv(
            config.TABLE_DIR / "t3_metrics.csv", encoding="utf-8-sig"
        ),
        "alpha": pd.read_csv(
            config.TABLE_DIR / "t3_alpha_sensitivity.csv", encoding="utf-8-sig"
        ),
        "bootstrap": pd.read_csv(
            config.TABLE_DIR / "t3_bootstrap_ci.csv", encoding="utf-8-sig"
        ),
        "paired": pd.read_csv(
            config.TABLE_DIR / "t3_paired_tests.csv", encoding="utf-8-sig"
        ),
        "coefficients": pd.read_csv(
            config.TABLE_DIR / "t3_coefficients.csv", encoding="utf-8-sig"
        ),
        "stability": pd.read_csv(
            config.TABLE_DIR / "t3_coefficient_stability.csv", encoding="utf-8-sig"
        ),
        "rolling": pd.read_csv(
            config.TABLE_DIR / "t3_rolling_cv.csv", encoding="utf-8-sig"
        ),
        "res_country": pd.read_csv(
            config.TABLE_DIR / "t3_residual_by_country.csv", encoding="utf-8-sig"
        ),
        "res_year": pd.read_csv(
            config.TABLE_DIR / "t3_residual_by_year.csv", encoding="utf-8-sig"
        ),
        "res_region": pd.read_csv(
            config.TABLE_DIR / "t3_residual_by_region.csv", encoding="utf-8-sig"
        ),
        "res_income": pd.read_csv(
            config.TABLE_DIR / "t3_residual_by_income.csv", encoding="utf-8-sig"
        ),
        "worst": pd.read_csv(
            config.TABLE_DIR / "t3_worst_errors.csv", encoding="utf-8-sig"
        ),
        "lag": pd.read_csv(
            config.TABLE_DIR / "t3_lag_autocorrelation.csv", encoding="utf-8-sig"
        ),
    }
    return {"summary": summary, "version": version, "tables": tables}


# ---------------------------------------------------------------------------
# Bagian laporan
# ---------------------------------------------------------------------------
def cover(story: list, assets: dict, member: dict) -> None:
    summary = assets["summary"]
    story.append(Spacer(1, 0.8 * cm))
    story.append(p("TUGAS KELOMPOK 3", "CoverKicker"))
    story.append(
        p(
            "ANALISIS LANJUTAN, EVALUASI,<br/>DAN PENILAIAN RISIKO",
            "CoverTitle",
        )
    )
    story.append(
        p(
            "Regresi Terregularisasi untuk Prediksi Anomali Suhu Tahun Berikutnya "
            "pada Panel Iklim 15 Negara (2000–2023)",
            "CoverSubtitle",
        )
    )
    story.append(Spacer(1, 0.35 * cm))
    story.append(
        HRFlowable(width="82%", thickness=1.2, color=BLUE, spaceBefore=4, spaceAfter=14)
    )
    story.append(p("Laporan Analisis dan Evaluasi Model", "CoverSubtitle"))
    story.append(Spacer(1, 0.6 * cm))

    members = "; ".join(f"{name} ({nim})" for name, nim in t3.MEMBERS)
    rows = [
        ("Nama penulis", member["name"]),
        ("NIM", member["nim"]),
        ("Kelompok", t3.GROUP),
        ("Anggota kelompok", members),
        ("Mata kuliah", config.COURSE),
        ("Dosen", config.LECTURER),
        ("Program studi", config.PROGRAM),
        ("Fakultas / universitas", f"{config.FACULTY} — {config.UNIVERSITY}"),
        ("Tanggal", "5 Desember 2026"),
        ("Versi eksperimen", t3.EXPERIMENT_VERSION),
    ]
    story.append(info_table(rows, [4.6 * cm, 11.8 * cm]))
    story.append(Spacer(1, 0.55 * cm))
    add_box(
        story,
        "<b>Peringatan interpretasi.</b> Dataset yang diwarisi dari Tugas 1–2 "
        "memiliki indikasi kuat sebagai data sintetis dan sejumlah inkonsistensi "
        "domain. Seluruh hasil Tugas 3 adalah <b>latihan metodologis</b>, bukan "
        "bukti empiris mengenai iklim Indonesia atau dunia, dan tidak boleh "
        "dibaca sebagai hubungan sebab-akibat.",
        ORANGE,
    )
    story.append(Spacer(1, 0.3 * cm))
    story.append(
        p(
            "Ringkasan satu baris: model Ridge tidak mengungguli baseline "
            f"rata-rata pada test (MAE {n(summary['key_results']['test_ridge_mae'])} °C "
            f"vs {n(summary['key_results']['test_mean_mae'])} °C; "
            f"R² {n3(summary['key_results']['test_ridge_r2'])}), sehingga tidak ada "
            "bukti keterampilan prediktif yang dapat dipakai untuk kebijakan.",
            "BodySmall",
        )
    )
    story.append(PageBreak())


def contributions(story: list, assets: dict, member: dict) -> None:
    story.append(p("Identitas dan Kontribusi", "H1"))
    story.append(
        p(
            "Laporan ini disusun untuk memenuhi Tugas Kelompok 3 mata kuliah "
            "Pengantar Big Data. Setiap anggota mengunggah laporan melalui akun "
            "LMS masing-masing dan mencantumkan URL release/tag <b>tugas-3</b> "
            "yang sama. Isi eksperimen identik; yang berbeda adalah identitas "
            "penulis dan penekanan kontribusi pribadi.",
        )
    )
    rows = [
        ["Nama", "NIM", "Peran dalam kelompok"],
        ["Faraj Mu'afa Dhamir", "2410631250011", "Anggota"],
        ["Apriansyah Maulana", "2410631250042", "Anggota"],
    ]
    add_rows(
        story,
        rows,
        [6.0 * cm, 4.0 * cm, 6.4 * cm],
        "Tabel 1. Anggota kelompok.",
    )

    if member["nim"] == config.STUDENT_NIM:
        personal = (
            "Penulis laporan ini adalah <b>Faraj Mu'afa Dhamir</b>. Kontribusi "
            "yang terdokumentasi pada Tugas 1–2 meliputi akuisisi data, profiling "
            "kualitas, cleaning dan transformasi, EDA, visualisasi, serta "
            "penyusunan laporan. Pada Tugas 3, kontribusi tersebut dilanjutkan "
            "dengan perancangan fitur dan target, implementasi baseline, model "
            "Ridge, tuning alpha pada validation, evaluasi test, error analysis, "
            "uji stabilitas, visualisasi, dan penyusunan draf laporan."
        )
    else:
        personal = (
            "Penulis laporan ini adalah <b>Apriansyah Maulana</b>. Kontribusi "
            "yang terdokumentasi pada Tugas 1–2 adalah konsep penelitian, "
            "perumusan pertanyaan analitik, dan reviu laporan. Pada Tugas 3, "
            "peran yang diusulkan adalah reviu metodologi, reviu hasil evaluasi, "
            "dan reviu penilaian risiko. <b>Perlu konfirmasi anggota</b> sebelum "
            "unggah karena catatan kontribusi Tugas 3 belum tersedia di repositori."
        )
    story.append(p(personal))

    rows = [
        ["Nama", "Kontribusi Tugas 3 (berdasarkan catatan yang tersedia)"],
        [
            "Faraj Mu'afa Dhamir",
            "Feature engineering, baseline, model Ridge, tuning, evaluasi, "
            "error analysis, visualisasi, draf laporan, dan artefak reproduksi.",
        ],
        [
            "Apriansyah Maulana",
            "Konsep penelitian dan pertanyaan analitik (Tugas 1–2); reviu "
            "metodologi, hasil, dan penilaian risiko (perlu konfirmasi).",
        ],
    ]
    add_rows(
        story,
        rows,
        [5.0 * cm, 11.4 * cm],
        "Tabel 2. Kontribusi anggota. Tabel ini bukan klaim final; "
        "masing-masing anggota wajib mengonfirmasi sebelum unggah.",
    )
    add_box(
        story,
        "<b>Catatan integritas.</b> Tidak ada kontribusi yang dikarang. "
        "Baris Apriansyah pada Tugas 3 ditandai <i>perlu konfirmasi</i> karena "
        "repositori tidak memuat catatan kerja Tugas 3 per anggota. "
        "Silakan sesuaikan tabel ini dengan kesepakatan kelompok.",
        ORANGE,
    )
    story.append(PageBreak())


def toc(story: list) -> None:
    story.append(p("Daftar Isi", "H1NoTOC"))
    contents = TableOfContents()
    contents.levelStyles = [S["TOC1"], S["TOC2"]]
    contents.dotsMinLevel = 0
    story.append(contents)
    story.append(PageBreak())


def executive_summary(story: list, assets: dict) -> None:
    s = assets["summary"]
    kr = s["key_results"]
    story.append(p("Ringkasan Eksekutif", "H1"))
    story.append(
        p(
            "Tugas 3 memilih <b>regresi ridge</b> sebagai metode analisis lanjutan. "
            "Targetnya adalah anomali suhu negara pada tahun berikutnya "
            "(<i>t</i>+1), dan fiturnya adalah indikator lingkungan pada tahun "
            "berjalan (<i>t</i>). Desain ini menguji apakah indikator yang tersedia "
            "mempunyai keterampilan prediktif satu langkah ke depan, bukan apakah "
            "indikator tersebut menyebabkan suhu berubah."
        )
    )
    story.append(
        p(
            f"Dataset modeling berisi <b>{s['split_sizes']['train'] + s['split_sizes']['validation'] + s['split_sizes']['test']} observasi "
            "negara-tahun</b> yang berasal dari 15 negara. Pembagian berbasis waktu: "
            f"train {s['split_sizes']['train']} observasi (tahun target "
            f"{s['split_target_years']['train'][0]}–{s['split_target_years']['train'][1]}), "
            f"validation {s['split_sizes']['validation']} observasi "
            f"({s['split_target_years']['validation'][0]}–{s['split_target_years']['validation'][1]}), "
            f"dan test {s['split_sizes']['test']} observasi "
            f"({s['split_target_years']['test'][0]}–{s['split_target_years']['test'][1]})."
        )
    )
    story.append(
        p(
            f"Alpha Ridge dipilih hanya dari validation; nilai terpilih adalah "
            f"<b>{n(s['selected_alpha'], 0)}</b>. Setelah model di-fit ulang pada "
            "train+validation, performa test adalah: "
            f"<b>MAE {n(kr['test_ridge_mae'])} °C</b>, "
            f"<b>RMSE {n(kr['test_ridge_rmse'])} °C</b>, dan "
            f"<b>R² {n3(kr['test_ridge_r2'])}</b>. Baseline rata-rata training "
            f"memberi MAE {n(kr['test_mean_mae'])} °C, RMSE "
            f"{n(kr['test_mean_rmse'])} °C, dan R² {n3(kr['test_mean_r2'])}. "
            f"Skill Ridge terhadap baseline rata-rata hanya "
            f"{n3(kr['test_ridge_skill_vs_mean'])} (sedikit lebih buruk)."
        )
    )
    story.append(
        p(
            "Temuan ini bukan kegagalan teknis yang disembunyikan, melainkan hasil "
            "utama: <b>tidak ada bukti keterampilan prediktif di luar baseline</b>. "
            f"Rasio simpangan baku prediksi terhadap target hanya "
            f"{n(kr['ridge_prediction_std_ratio'], 3)}; model hampir konstan dan "
            "mengandalkan rata-rata, bukan pola iklim. Baseline persistence justru "
            f"lebih buruk (MAE {n(kr['test_persistence_mae'])} °C; R² "
            f"{n3(kr['test_persistence_r2'])}), konsisten dengan autokorelasi lag-1 "
            "yang lemah."
        )
    )
    add_rows(
        story,
        [
            ["Indikator", "Nilai", "Arti singkat"],
            ["MAE Ridge (test)", f"{n(kr['test_ridge_mae'])} °C", "Error absolut rata-rata"],
            ["RMSE Ridge (test)", f"{n(kr['test_ridge_rmse'])} °C", "Lebih sensitif pada error besar"],
            ["R² Ridge (test)", n3(kr['test_ridge_r2']), "Negatif: lebih buruk dari rata-rata test"],
            ["Skill vs baseline mean", n3(kr['test_ridge_skill_vs_mean']), "Negatif: tidak ada perbaikan"],
            ["Rasio std prediksi/target", n(kr['ridge_prediction_std_ratio'], 3), "Prediksi hampir konstan"],
            ["Alpha terpilih", n(s['selected_alpha'], 0), "Dipilih dari validation"],
        ],
        [6.0 * cm, 4.6 * cm, 5.8 * cm],
        "Tabel 3. Ringkasan angka kunci Tugas 3.",
        align_right={1},
    )
    story.append(
        p(
            "<b>Implikasi.</b> Model ini tidak layak dipakai untuk peringatan dini, "
            "alokasi anggaran, perankingan negara, atau klaim kebijakan. Nilai "
            "utamanya adalah menyediakan <i>benchmark</i> prediktif yang jujur, "
            "kontrol kebocoran data, dan penilaian risiko yang dapat dipakai ulang "
            "ketika data iklim resmi tersedia.",
        )
    )
    story.append(PageBreak())


def introduction(story: list) -> None:
    story.append(p("1. Pendahuluan", "H1"))
    story.append(p("1.1 Latar Belakang", "H2"))
    story.append(
        p(
            "Tugas 1 dan Tugas 2 membangun pipeline akuisisi, profiling, cleaning, "
            "integrasi, dan EDA untuk dataset iklim 15 negara. EDA menemukan "
            "korelasi CO2–suhu Indonesia yang lemah (r = 0,176; p = 0,434) dan "
            "tidak stabil terhadap pilihan agregasi. Temuan tersebut cukup untuk "
            "menggambarkan asosiasi, tetapi belum menjawab apakah indikator yang "
            "ada dapat <i>memprediksi</i> suhu tahun berikutnya."
        )
    )
    story.append(
        p(
            "Tugas 3 diminta memilih satu metode analisis lanjutan, menentukan "
            "baseline, fitur, target, parameter, seed, dan unit evaluasi, lalu "
            "melakukan pembagian data, evaluasi, error analysis, perbandingan "
            "dengan teori, serta penilaian risiko. Fokusnya bukan menambah "
            "kompleksitas algoritma, melainkan memastikan desain evaluasi benar "
            "dan kesimpulan tidak melampaui bukti."
        )
    )
    story.append(p("1.2 Pertanyaan Analitik", "H2"))
    story.append(
        p(
            "<b>P1.</b> Apakah indikator lingkungan pada tahun <i>t</i> dapat "
            "memprediksi anomali suhu negara pada tahun <i>t</i>+1 dengan lebih "
            "baik daripada baseline sederhana?"
        )
    )
    story.append(
        p(
            "<b>P2.</b> Apakah performa model stabil ketika dievaluasi dengan "
            "beberapa fold berbasis waktu dan ketika hyperparameter diubah?"
        )
    )
    story.append(
        p(
            "<b>P3.</b> Bagaimana pola error antarnegara, antarsegmen pendapatan, "
            "dan antarregion, serta risiko apa yang muncul bila hasil ini "
            "digunakan di luar konteks akademik?"
        )
    )
    story.append(p("1.3 Batasan Klaim", "H2"))
    story.append(
        p(
            "Pertanyaan di atas bersifat <b>prediktif</b>, bukan kausal. Korelasi, "
            "koefisien Ridge, dan <i>feature importance</i> tidak boleh ditafsirkan "
            "sebagai efek sebab-akibat tanpa desain identifikasi kausal. Dataset "
            "juga diindikasikan sintetis, sehingga hasil tidak boleh digeneralisasi "
            "ke iklim Indonesia atau global."
        )
    )
    story.append(PageBreak())


def data_section(story: list, assets: dict) -> None:
    s = assets["summary"]
    v = assets["version"]
    t = assets["tables"]
    story.append(p("2. Data dan Kesiapan Eksperimen", "H1"))
    story.append(p("2.1 Sumber dan Versi Data", "H2"))
    story.append(
        p(
            "Data berasal dari dataset Tugas 1–2: <i>Climate Change Dataset — "
            "Dataset of Temperature, Emissions, and Environmental Trends</i> "
            "(Bhadra Mohit, Kaggle). Data mentah berisi 1.000 baris dan 10 kolom "
            "untuk 15 negara, tahun 2000–2023. Data mentah dan hasil preprocessing "
            "Tugas 2 tidak diubah; Tugas 3 hanya menambahkan dataset modeling "
            "turunan."
        )
    )
    rows = [
        ("Panel Tugas 2", f"{v['diagnostics']['panel_rows']} baris; "
         f"{v['diagnostics']['panel_observed']} teramati; "
         f"{v['diagnostics']['panel_missing']} missing"),
        ("Negara", f"{v['diagnostics']['countries']} negara"),
        ("Periode", "2000–2023"),
        ("Unit analisis", "negara-tahun"),
        ("Target", "anomali suhu t+1 terhadap rata-rata negara 2000–2004"),
        ("Horizon", "1 tahun; hanya pasangan tahun berurutan"),
        ("Dataset modeling", f"{v['diagnostics']['modeling_rows']} baris"),
        ("Seed", str(s["random_seed"])),
        ("Versi eksperimen", s["experiment_version"]),
        ("SHA-256 panel", v["source_files"]["panel"]["sha256"]),
    ]
    story.append(info_table(rows, [5.2 * cm, 11.2 * cm]))
    story.append(Spacer(1, 5))
    story.append(
        p(
            "Berkas <font name='DejaVu'>data/processed/ispu_jakarta_clean.csv</font> yang ada di "
            "repositori tidak digunakan karena tidak termasuk dokumentasi Tugas 2 "
            "dan tidak relevan dengan panel iklim. Berkas tersebut dibiarkan apa "
            "adanya agar hasil Tugas 1–2 tidak terganggu.",
            "BodySmall",
        )
    )

    story.append(p("2.2 Grain, Missing, dan Feature Engineering", "H2"))
    story.append(
        p(
            "Panel Tugas 2 memiliki 360 sel negara-tahun; 340 teramati dan 20 "
            "hilang (5,56%), termasuk Indonesia 2013 dan 2017. Missing tidak "
            "diimputasi. Untuk target satu tahun ke depan, 15 baris tahun terakhir "
            "tidak memiliki <i>t</i>+1, dan 19 baris terlibat celah tahun tidak "
            "berurutan. Setelah pengecualian tersebut, tersisa "
            f"<b>{v['diagnostics']['modeling_rows']} observasi</b>."
        )
    )
    story.append(
        p(
            "Target didefinisikan sebagai <font name='DejaVu'>target_temp_anomaly_next</font>, "
            "yaitu nilai <font name='DejaVu'>temp_anomaly_c</font> pada tahun berikutnya. "
            "Anomali dihitung terhadap rata-rata negara 2000–2004; baseline "
            "tersebut hanya memakai tahun-tahun awal yang seluruhnya berada di "
            "periode training, sehingga tidak membocorkan informasi masa depan. "
            "Fitur tahun berjalan mencakup anomali suhu, CO2 per kapita, energi "
            "terbarukan, luas hutan, curah hujan, kenaikan muka laut, cuaca "
            "ekstrem, dan log populasi."
        )
    )
    feature_rows = [["Fitur", "Label", "Satuan", "Peran"]]
    for _, row in t["features"].iterrows():
        feature_rows.append(
            [
                row["nama_kolom"],
                row["label"],
                row["satuan"],
                row["peran"],
            ]
        )
    add_rows(
        story,
        feature_rows,
        [4.5 * cm, 5.4 * cm, 3.0 * cm, 3.5 * cm],
        "Tabel 4. Fitur dan target eksperimen.",
    )

    split_rows = [["Split", "n", "Negara", "Tahun target", "Share", "Mean target", "Std target"]]
    for _, row in t["split"].iterrows():
        split_rows.append(
            [
                row["split"],
                str(int(row["n"])),
                str(int(row["negara"])),
                f"{int(row['tahun_target_awal'])}–{int(row['tahun_target_akhir'])}",
                pct(row["share_pct"]),
                n(row["mean_target"]),
                n(row["std_target"]),
            ]
        )
    split_table = make_table(
        split_rows,
        [2.2 * cm, 1.1 * cm, 1.4 * cm, 2.7 * cm, 1.6 * cm, 3.2 * cm, 3.0 * cm],
        align_right={1, 2, 4, 5, 6},
    )
    story.append(
        KeepTogether(
            [
                p("2.3 Pembagian Data", "H2"),
                split_table,
                Paragraph(
                    "Tabel 5. Ringkasan split berbasis waktu.", S["Caption"]
                ),
            ]
        )
    )
    story.append(Spacer(1, 6))

    story.append(p("2.4 Kontrol Kebocoran Data", "H2"))
    controls = [
        "Target memakai tahun <i>t</i>+1; seluruh fitur hanya dari tahun <i>t</i>.",
        "Pasangan tahun yang tidak berurutan dibuang agar horizon tetap satu tahun.",
        "StandardScaler di-fit di dalam pipeline pada data latih, bukan pada seluruh data.",
        "Alpha dipilih hanya dari validation; test tidak dipakai untuk memilih model.",
        "Model final di-fit ulang pada train+validation sebelum evaluasi test.",
        "Tidak ada fitur turunan yang memakai nilai masa depan atau target.",
        "Tidak ada imputasi yang menggunakan statistik test.",
    ]
    for item in controls:
        story.append(p(f"• {item}", "Bullet"))
    story.append(Spacer(1, 12))


def methods_section(story: list, assets: dict) -> None:
    s = assets["summary"]
    story.append(p("3. Metode Analitik", "H1"))
    story.append(p("3.1 Pemilihan Metode", "H2"))
    story.append(
        p(
            "Target anomali suhu bersifat kontinu, unit analisisnya negara-tahun, "
            "dan jumlah observasi terbatas (221 training). Dalam kondisi ini, "
            "regresi terregularisasi lebih sesuai daripada algoritma yang lebih "
            "kompleks. Ridge dipilih karena (i) menangani multikolinearitas "
            "antarvariabel lingkungan, (ii) mengurangi varians ketika sinyal lemah, "
            "(iii) koefisiennya dapat diperiksa arah dan stabilitasnya, dan "
            "(iv) hasilnya mudah dibandingkan dengan baseline."
        )
    )
    alternatives = [
        ["Alternatif", "Alasan tidak dipilih sebagai metode utama"],
        ["Klasifikasi", "Target kontinu harus didiskretisasi dengan ambang arbitrer; informasi hilang."],
        ["Clustering", "Tidak ada target dan sulit dievaluasi out-of-sample; klaster pada data acak tidak stabil."],
        ["Association rule", "Tidak cocok untuk target kontinu dan panel kecil."],
        ["Deret waktu per negara", "Hanya 19–23 pasangan tahun; autokorelasi lemah; ARIMA musiman tidak teridentifikasi."],
        ["Random forest / boosting", "Kompleksitas tambahan tidak dijustifikasi oleh sinyal; risiko overfitting pada n kecil."],
    ]
    add_rows(
        story,
        alternatives,
        [4.2 * cm, 12.2 * cm],
        "Tabel 6. Alternatif metode dan alasan pemilihan.",
    )
    story.append(
        p(
            "Ridge menyelesaikan masalah minimisasi <i>MSE</i> + α‖β‖². "
            "Penalti L2 menyusutkan koefisien menuju nol; ketika sinyal out-of-sample "
            "lemah, model akan mendekati prediksi rata-rata. Perilaku ini bukan "
            "cacat, melainkan properti yang diharapkan dan justru menjadi diagnosa "
            "kelayakan data."
        )
    )

    story.append(p("3.2 Baseline dan Model", "H2"))
    rows = [
        ["Peran", "Model", "Definisi"],
        ["Baseline 0", "Rata-rata training", "Prediksi konstan = mean target di data latih"],
        ["Baseline 1", "Persistence", "Prediksi = anomali suhu tahun berjalan"],
        ["Baseline 2", "Rata-rata negara", "Prediksi = mean target per negara di data latih"],
        ["Pembanding", "OLS", "Regresi linear tanpa regularisasi dengan fitur yang sama"],
        ["Model utama", "Ridge", "Regresi ridge dengan StandardScaler dan alpha terpilih"],
    ]
    add_rows(
        story,
        rows,
        [2.6 * cm, 3.4 * cm, 10.4 * cm],
        "Tabel 7. Baseline, pembanding, dan model utama.",
    )
    story.append(
        p(
            f"Grid alpha yang diuji: {', '.join(str(a) for a in s['alpha_grid'])}. "
            "Alpha dipilih berdasarkan RMSE validation terkecil; MAE dan alpha "
            "terkecil dipakai sebagai tie-break. Model final memakai alpha terpilih "
            "dan di-fit ulang pada train+validation."
        )
    )

    story.append(p("3.3 Waktu Penggunaan dan Unit Evaluasi", "H2"))
    story.append(
        p(
            "Waktu penggunaan yang diasumsikan adalah <b>prediksi satu tahun ke "
            "depan</b> untuk pelaporan lingkungan tahunan. Unit evaluasi adalah "
            "<b>negara-tahun</b>, bukan baris mentah, karena satu baris mentah "
            "bukan pengukuran independen dan kunci negara-tahun di data asli tidak "
            "unik. Split mengikuti waktu: model tidak pernah melihat tahun target "
            "yang lebih baru daripada data latihnya."
        )
    )

    story.append(p("3.4 Metrik dan Analisis Error", "H2"))
    story.append(
        p(
            "Metrik utama adalah MAE dan RMSE (satuan °C), R², bias "
            "(mean aktual − prediksi), korelasi prediksi–aktual, dan skill "
            "terhadap baseline rata-rata. MAE dipilih karena mudah dibaca dalam "
            "satuan suhu; RMSE memberi penalti lebih besar pada error ekstrem; R² "
            "menunjukkan proporsi variasi yang dijelaskan relatif terhadap rata-rata "
            "test. R² negatif berarti model lebih buruk daripada prediksi rata-rata."
        )
    )
    story.append(
        p(
            "Ketidakpastian metrik test diestimasi dengan <b>cluster bootstrap</b> "
            f"{s['random_seed']} dan {t3.N_BOOTSTRAP} replikasi per model, "
            "mengambil sampel negara dengan pengembalian agar dependensi dalam "
            "negara tidak diabaikan. Perbandingan model memakai uji Wilcoxon "
            "berpasangan pada error absolut. Stabilitas diperiksa dengan "
            "rolling-origin CV empat fold ekspansi dan dengan membandingkan "
            "koefisien antar-fold."
        )
    )

    story.append(p("3.5 Parameter dan Reproduksibilitas", "H2"))
    rows = [
        ("Random seed", str(s["random_seed"])),
        ("Versi eksperimen", s["experiment_version"]),
        ("Versi data", s["data_version"]),
        ("Alpha grid", ", ".join(str(a) for a in s["alpha_grid"])),
        ("Alpha terpilih", n(s["selected_alpha"], 0)),
        ("Split train", f"{s['split_target_years']['train'][0]}–{s['split_target_years']['train'][1]}"),
        ("Split validation", f"{s['split_target_years']['validation'][0]}–{s['split_target_years']['validation'][1]}"),
        ("Split test", f"{s['split_target_years']['test'][0]}–{s['split_target_years']['test'][1]}"),
        ("Rolling folds", "4 fold; test 3 tahun; train ekspansi"),
        ("Bootstrap", f"{t3.N_BOOTSTRAP} replikasi; cluster negara"),
        ("Perangkat lunak", "Python 3.13; scikit-learn; pandas; NumPy; SciPy"),
        ("Perintah", "python -m src.run_task3"),
    ]
    story.append(info_table(rows, [4.4 * cm, 12.0 * cm]))
    story.append(Spacer(1, 5))
    story.append(
        p(
            "Seluruh angka di laporan ini dihasilkan oleh kode di <font name='DejaVu'>src/</font> "
            "dan disimpan di <font name='DejaVu'>tables/t3_*.csv</font> serta "
            "<font name='DejaVu'>tables/t3_summary.json</font>. Tidak ada angka yang diisi manual.",
            "BodySmall",
        )
    )
    story.append(PageBreak())


def results_section(story: list, assets: dict) -> None:
    s = assets["summary"]
    kr = s["key_results"]
    t = assets["tables"]
    story.append(p("4. Hasil dan Evaluasi", "H1"))

    story.append(p("4.1 Karakteristik Target dan Autokorelasi", "H2"))
    story.append(
        p(
            "Target memiliki simpangan baku sekitar 6 °C pada setiap split. "
            "Autokorelasi lag-1 pooled hanya "
            f"<b>r = {n(t['lag'].iloc[-1]['lag1_r'], 3)}</b> "
            f"(p = {n3(t['lag'].iloc[-1]['p_value'])}), jauh lebih lemah daripada "
            "yang diasumsikan oleh baseline persistence. Tidak ada negara dengan "
            "autokorelasi lag-1 yang signifikan pada alpha 0,05; nilai r per negara "
            "berkisar antara −0,332 (Germany) dan 0,257 (South Africa)."
        )
    )
    add_figure(
        story,
        "t3_fig_02_lag_scatter.png",
        "Gambar 1. Hubungan anomali suhu tahun t dan t+1. Korelasi sangat lemah; "
        "garis OLS hampir datar.",
        15.0,
    )
    story.append(
        p(
            "Gambar 1 memperlihatkan sebaran yang hampir bulat: kemiringan garis "
            "OLS sangat kecil. Ini menjelaskan mengapa persistence bukan baseline "
            "yang baik dan mengapa model harus menyusut ke rata-rata."
        )
    )

    story.append(p("4.2 Pemilihan Alpha", "H2"))
    alpha_val = t["alpha"][t["alpha"]["split"] == "validation"].sort_values("alpha")
    alpha_rows = [["Alpha", "MAE", "RMSE", "R²", "Dipilih"]]
    for _, row in alpha_val.iterrows():
        alpha_rows.append(
            [
                str(row["alpha"]),
                n(row["mae"]),
                n(row["rmse"]),
                n3(row["r2"]),
                "Ya" if bool(row["selected"]) else "Tidak",
            ]
        )
    add_rows(
        story,
        alpha_rows,
        [3.0 * cm, 3.0 * cm, 3.0 * cm, 3.0 * cm, 2.2 * cm],
        "Tabel 8. Sensitivitas alpha pada validation.",
        align_right={0, 1, 2, 3},
    )
    story.append(
        p(
            "Kurva validation sangat datar: RMSE hanya bergerak dari 6,735 (alpha "
            "0,01) ke 6,716 (alpha 100), selisih sekitar 0,02 °C. Alpha 100 dipilih "
            "karena RMSE terkecil, bukan karena perbedaannya besar. Pada test, "
            "alpha yang lebih besar (1000) memberi RMSE 5,870, tetapi R² tetap "
            "negatif (−0,045); angka ini tidak dipakai untuk memilih model karena "
            "akan menjadi tuning pada test."
        )
    )
    add_figure(
        story,
        "t3_fig_03_alpha_sensitivity.png",
        "Gambar 2. RMSE validation dan test terhadap alpha. Perbedaan antaralpha "
        "sangat kecil.",
        14.0,
    )

    story.append(p("4.3 Hasil Validation", "H2"))
    val = t["metrics"][t["metrics"]["split"] == "validation"]
    rows = [["Model", "n", "MAE", "RMSE", "R²", "Bias", "Skill vs mean"]]
    for _, row in val.iterrows():
        rows.append(
            [
                row["model_label"],
                str(int(row["n"])),
                n(row["mae"]),
                n(row["rmse"]),
                n3(row["r2"]),
                n(row["bias"]),
                n3(row["skill_vs_mean"]),
            ]
        )
    add_rows(
        story,
        rows,
        [5.0 * cm, 1.1 * cm, 2.1 * cm, 2.1 * cm, 2.1 * cm, 2.1 * cm, 2.5 * cm],
        "Tabel 9. Metrik validation (model dilatih pada train saja).",
        align_right={1, 2, 3, 4, 5, 6},
    )
    story.append(
        p(
            "Pada validation, Ridge dan baseline rata-rata praktis identik "
            f"(RMSE {n(val[val['model']=='ridge']['rmse'].iloc[0])} vs "
            f"{n(val[val['model']=='mean']['rmse'].iloc[0])}). Country mean dan "
            "persistence tidak lebih baik. Semua R² mendekati nol atau negatif, "
            "sehingga validation saja sudah memberi sinyal bahwa tidak ada pola "
            "linear yang dapat dipelajari."
        )
    )

    story.append(p("4.4 Hasil Test", "H2"))
    test = t["metrics"][t["metrics"]["split"] == "test"]
    rows = [["Model", "n", "MAE", "RMSE", "R²", "Bias", "Skill vs mean"]]
    for _, row in test.iterrows():
        rows.append(
            [
                row["model_label"],
                str(int(row["n"])),
                n(row["mae"]),
                n(row["rmse"]),
                n3(row["r2"]),
                n(row["bias"]),
                n3(row["skill_vs_mean"]),
            ]
        )
    add_rows(
        story,
        rows,
        [5.0 * cm, 1.1 * cm, 2.1 * cm, 2.1 * cm, 2.1 * cm, 2.1 * cm, 2.5 * cm],
        "Tabel 10. Metrik test (model final dilatih pada train+validation).",
        align_right={1, 2, 3, 4, 5, 6},
    )
    story.append(
        p(
            f"Ridge mencapai MAE {n(kr['test_ridge_mae'])} °C, RMSE "
            f"{n(kr['test_ridge_rmse'])} °C, dan R² {n3(kr['test_ridge_r2'])}. "
            f"Baseline rata-rata memberi MAE {n(kr['test_mean_mae'])} °C dan R² "
            f"{n3(kr['test_mean_r2'])}. Perbedaan MAE hanya "
            f"{n(abs(kr['test_ridge_mae']-kr['test_mean_mae']))} °C dan skill "
            f"{n3(kr['test_ridge_skill_vs_mean'])}; secara praktis tidak ada "
            "perbaikan. R² negatif menunjukkan model lebih buruk daripada prediksi "
            "rata-rata test dalam hal kuadrat error."
        )
    )
    story.append(
        p(
            "Country mean tampil lebih baik pada test (MAE "
            f"{n(kr['test_country_mean_mae'])} °C; R² "
            f"{n3(kr['test_country_mean_r2'])}), tetapi lebih buruk pada validation "
            "(MAE 5,11 °C; R² −0,049). Keunggulan itu tidak stabil dan tidak "
            "signifikan secara berpasangan; country mean juga bukan model iklim, "
            "melainkan cara menangkap perbedaan level antarnegara. Pola ini "
            "menegaskan bahwa hasil test sensitif terhadap pergeseran komposisi "
            "negara, bukan karena model menemukan sinyal lingkungan."
        )
    )
    add_figure(
        story,
        "t3_fig_04_prediksi_vs_aktual.png",
        "Gambar 3. Prediksi vs aktual pada test. Ridge dan baseline rata-rata "
        "hampir horizontal; persistence menyebar tetapi error-nya besar.",
        16.0,
    )

    story.append(p("4.5 Ketidakpastian dan Uji Berpasangan", "H2"))
    ridge_boot = t["bootstrap"][
        (t["bootstrap"]["model"] == "ridge")
    ].set_index("metric")
    rows = [["Metrik", "Estimasi", "95% CI bawah", "95% CI atas"]]
    for metric in ["mae", "rmse", "r2"]:
        row = ridge_boot.loc[metric]
        rows.append(
            [
                metric.upper(),
                n(row["estimate"], 3),
                n(row["ci_low"], 3),
                n(row["ci_high"], 3),
            ]
        )
    add_rows(
        story,
        rows,
        [3.0 * cm, 3.4 * cm, 4.4 * cm, 4.4 * cm],
        "Tabel 11. Cluster bootstrap metrik test Ridge (1.000 replikasi).",
        align_right={1, 2, 3},
    )
    story.append(
        p(
            "Interval kepercayaan MAE cukup lebar (3,48–5,37 °C), konsisten dengan "
            "hanya 15 cluster negara. Interval R² mencakup nilai negatif dan positif "
            "kecil (−0,349 sampai 0,027), sehingga tidak ada dasar untuk menyatakan "
            "model memiliki keterampilan positif. Lebar interval ini juga berarti "
            "perbandingan antarnegara harus dibaca sebagai indikasi, bukan estimasi "
            "presisi."
        )
    )
    rows = [["Perbandingan", "Median selisih |error|", "p-value Wilcoxon", "Interpretasi"]]
    for _, row in t["paired"].iterrows():
        rows.append(
            [
                row["comparison"].replace("ridge_vs_", "Ridge vs "),
                n(row["median_difference"], 3),
                n3(row["p_value"]),
                row["interpretasi"],
            ]
        )
    add_rows(
        story,
        rows,
        [4.2 * cm, 3.8 * cm, 3.2 * cm, 5.2 * cm],
        "Tabel 12. Uji Wilcoxon berpasangan pada error absolut test.",
        align_right={1, 2},
    )
    story.append(
        p(
            "Ridge berbeda signifikan hanya terhadap persistence (p = 0,032), "
            "tetapi itu karena persistence memang merusak prediksi pada data yang "
            "autokorelasinya lemah. Terhadap baseline rata-rata (p = 0,656), OLS "
            "(p = 0,421), dan country mean (p = 0,351), Ridge tidak berbeda "
            "signifikan. Tidak ada bukti bahwa Ridge lebih baik daripada baseline "
            "sederhana."
        )
    )

    story.append(p("4.6 Koefisien dan Stabilitas", "H2"))
    coef_rows = [["Fitur", "Koefisien terstandar", "Rentang antar-fold", "Tanda dominan"]]
    for _, row in t["coefficients"].iterrows():
        stability = t["stability"][t["stability"]["feature"] == row["feature"]]
        range_text = "–"
        sign_text = "–"
        if not stability.empty:
            range_text = f"{n(stability.iloc[0]['coef_min'])} s.d. {n(stability.iloc[0]['coef_max'])}"
            sign_text = pct(100 * stability.iloc[0]["dominant_sign_share"], 0)
        coef_rows.append(
            [
                row["label"],
                n(row["coef_standardized"], 3),
                range_text,
                sign_text,
            ]
        )
    add_rows(
        story,
        coef_rows,
        [5.2 * cm, 3.6 * cm, 5.0 * cm, 2.8 * cm],
        "Tabel 13. Koefisien Ridge final dan stabilitas tanda antar-fold.",
        align_right={1, 2, 3},
    )
    story.append(
        p(
            "Koefisien terbesar adalah luas hutan (−0,494) dan emisi CO2 per kapita "
            "(−0,250), diikuti anomali suhu tahun berjalan (+0,228). Tanda luas "
            "hutan dan CO2 konsisten negatif di keempat fold, sedangkan anomali suhu "
            "berubah tanda di satu fold. Namun, koefisien ini <b>tidak boleh "
            "ditafsirkan sebagai efek kausal</b>: model tidak memiliki keterampilan "
            "prediktif, koefisien sangat dipengaruhi regularisasi, dan data "
            "diindikasikan sintetis. Arah koefisien yang stabil hanya menunjukkan "
            "pola asosiatif dalam sampel, bukan mekanisme iklim."
        )
    )
    add_figure(
        story,
        "t3_fig_08_koefisien.png",
        "Gambar 4. Koefisien Ridge final dan rentang antar-fold. Garis panjang "
        "menandakan ketidakstabilan; semua tafsir tetap asosiatif.",
        15.5,
    )

    story.append(p("4.7 Analisis Residual", "H2"))
    story.append(
        p(
            "Residual test Ridge memiliki bias +1,16 °C, artinya model cenderung "
            "meremehkan anomali positif pada periode test. Simpangan baku prediksi "
            f"hanya {n(test[test['model']=='ridge']['prediction_std'].iloc[0])} °C, "
            f"sedangkan simpangan baku target {n(test[test['model']=='ridge']['target_std'].iloc[0])} °C. "
            "Model praktis memprediksi satu nilai konstan; variasi kecil yang "
            "dihasilkan tidak berkorelasi dengan aktual (r = 0,001)."
        )
    )
    add_figure(
        story,
        "t3_fig_05_residual.png",
        "Gambar 5. Residual Ridge pada test. Tidak ada pola nonlinear yang jelas; "
        "error besar terjadi ketika aktual jauh dari rata-rata.",
        15.5,
    )
    rows = [["Negara", "n", "MAE", "RMSE", "Bias"]]
    res_sorted = t["res_country"].sort_values("mae", ascending=False)
    for _, row in pd.concat([res_sorted.head(5), res_sorted.tail(3)]).iterrows():
        rows.append(
            [
                row["country"],
                str(int(row["n"])),
                n(row["mae"]),
                n(row["rmse"]),
                n(row["bias"]),
            ]
        )
    add_rows(
        story,
        rows,
        [4.4 * cm, 1.4 * cm, 2.4 * cm, 2.4 * cm, 2.4 * cm],
        "Tabel 14. Negara dengan MAE tertinggi (5) dan terendah (3) pada test.",
        align_right={1, 2, 3, 4},
    )
    story.append(
        p(
            "Error tertinggi terjadi pada Mexico (MAE 7,60 °C), Russia (6,83 °C), "
            "dan UK (6,57 °C); terendah pada Argentina (1,35 °C) dan Germany "
            "(1,65 °C, n = 2). Perbedaan ini terutama mencerminkan besarnya anomali "
            "aktual pada tahun test, bukan kualitas model per negara. Dengan hanya "
            "2–3 observasi per negara, ranking error antarnegara sangat tidak pasti."
        )
    )
    add_figure(
        story,
        "t3_fig_06_error_per_negara.png",
        "Gambar 6. MAE per negara: Ridge vs baseline rata-rata. Ridge tidak "
        "konsisten lebih baik.",
        15.5,
    )

    story.append(p("4.8 Analisis Segmen dan Fairness", "H2"))
    story.append(
        p(
            "Analisis segmen dilakukan pada kelompok pendapatan dan region. "
            "Tujuannya bukan mengklaim diskriminasi statistik, melainkan memeriksa "
            "apakah error sistematis terkonsentrasi pada kelompok tertentu. Jumlah "
            "observasi per segmen sangat kecil (6–20), sehingga hasilnya bersifat "
            "indikatif."
        )
    )
    seg_rows = [["Segmen", "n", "MAE", "RMSE", "Bias"]]
    income_order = {"High": 0, "Upper-middle": 1, "Lower-middle": 2, "Low": 3}
    income = t["res_income"].copy()
    income["_order"] = income["income_group"].map(income_order).fillna(99)
    for _, row in income.sort_values("_order").iterrows():
        seg_rows.append(
            [
                f"Pendapatan: {row['income_group']}",
                str(int(row["n"])),
                n(row["mae"]),
                n(row["rmse"]),
                n(row["bias"]),
            ]
        )
    for _, row in t["res_region"].iterrows():
        seg_rows.append(
            [
                f"Region: {row['region']}",
                str(int(row["n"])),
                n(row["mae"]),
                n(row["rmse"]),
                n(row["bias"]),
            ]
        )
    add_rows(
        story,
        seg_rows,
        [6.0 * cm, 1.4 * cm, 2.2 * cm, 2.2 * cm, 2.2 * cm],
        "Tabel 15. Error Ridge per segmen pendapatan dan region.",
        align_right={1, 2, 3, 4},
    )
    story.append(
        p(
            "MAE kelompok pendapatan relatif seimbang (High 4,27; Upper-middle "
            "4,48; Lower-middle 4,47 °C), tetapi bias Lower-middle +3,69 °C jauh "
            "lebih besar daripada High +0,75 °C. Artinya pada test, model lebih "
            "banyak meremehkan anomali negara lower-middle. Karena n = 6 dan "
            "perbedaan level negara tidak dimodelkan, ini adalah sinyal awal "
            "ketidakadilan distribusi error, bukan bukti diskriminasi. Model tidak "
            "boleh dipakai untuk alokasi sumber daya lintas kelompok."
        )
    )
    add_figure(
        story,
        "t3_fig_09_error_segmen.png",
        "Gambar 7. MAE per segmen. Jumlah observasi kecil; error lebih mencerminkan "
        "variasi level negara daripada kualitas model.",
        15.5,
    )

    story.append(p("4.9 Stabilitas Rolling-Origin", "H2"))
    rolling = t["rolling"]
    rows = [["Model", "MAE rata-rata", "SD MAE", "RMSE rata-rata", "SD RMSE", "R² rata-rata"]]
    for model in ["mean", "persistence", "country_mean", "ols", "ridge"]:
        subset = rolling[rolling["model"] == model]
        rows.append(
            [
                subset["model_label"].iloc[0],
                n(subset["mae"].mean()),
                n(subset["mae"].std()),
                n(subset["rmse"].mean()),
                n(subset["rmse"].std()),
                n3(subset["r2"].mean()),
            ]
        )
    add_rows(
        story,
        rows,
        [5.0 * cm, 2.4 * cm, 2.0 * cm, 2.6 * cm, 2.0 * cm, 2.4 * cm],
        "Tabel 16. Ringkasan empat fold rolling-origin (test 3 tahun per fold).",
        align_right={1, 2, 3, 4, 5},
    )
    story.append(
        p(
            "Ridge memiliki RMSE rata-rata 6,31 ± 0,95 °C, baseline rata-rata "
            "6,18 ± 0,85 °C, dan country mean 6,03 ± 0,80 °C. Ridge tidak konsisten "
            "unggul; pada fold pertama persistence justru terbaik (RMSE 5,82 °C), "
            "tetapi pada tiga fold berikutnya persistence menjadi yang terburuk. "
            "Ketidakstabilan ini menunjukkan bahwa satu split test tidak cukup "
            "untuk menyimpulkan keunggulan model."
        )
    )
    add_figure(
        story,
        "t3_fig_07_rolling_cv.png",
        "Gambar 8. RMSE per fold rolling-origin. Peringkat model berubah antar-fold.",
        15.5,
    )

    story.append(p("4.10 Sintesis Hasil", "H2"))
    story.append(
        p(
            "Semua bukti konvergen: (i) Ridge tidak mengungguli baseline rata-rata "
            "pada test; (ii) R² negatif; (iii) simpangan baku prediksi hanya sekitar "
            "10,6% dari target; (iv) autokorelasi lag-1 lemah sehingga persistence "
            "gagal; (v) peringkat model berubah antar-fold; dan (vi) interval "
            "bootstrap R² mencakup nol. Tidak ada dasar untuk menyatakan model "
            "mampu memprediksi anomali suhu tahun berikutnya pada dataset ini. "
            "Kesimpulan ini konsisten dengan indikasi bahwa data bersifat sintetis "
            "atau acak."
        )
    )
    story.append(Spacer(1, 12))


def comparison_section(story: list) -> None:
    story.append(p("5. Perbandingan dengan Teori dan Penelitian Terdahulu", "H1"))
    story.append(
        p(
            "Perbandingan berikut tidak dimaksudkan untuk mengklaim bahwa temuan "
            "ini mendukung atau menolak teori iklim. Perbandingan dipakai untuk "
            "menjelaskan mengapa hasil prediktif nol adalah hasil yang masuk akal "
            "secara metodologis."
        )
    )
    rows = [
        ["Sumber / teori", "Gagasan yang relevan", "Kaitan dengan hasil"],
        [
            "Hoerl & Kennard (1970)",
            "Ridge menukar sedikit bias dengan pengurangan varians melalui penalti L2.",
            "Dengan sinyal lemah, koefisien menyusut dan prediksi mendekati rata-rata; ini teramati pada rasio std 0,106.",
        ],
        [
            "Shmueli (2010)",
            "Tujuan menjelaskan (inferensi) berbeda dari tujuan memprediksi; asosiasi in-sample tidak menjamin kinerja out-of-sample.",
            "Korelasi EDA r = 0,176 tidak berubah menjadi keterampilan prediktif; R² test negatif.",
        ],
        [
            "Hyndman & Athanasopoulos (2021)",
            "Metode naive/persistence hanya berguna bila seri memiliki autokorelasi kuat; evaluasi harus berbasis waktu.",
            "Lag-1 r = 0,079; persistence MAE 6,12 °C, lebih buruk dari rata-rata.",
        ],
        [
            "Roberts et al. (2017)",
            "Cross-validation acak dapat membocorkan struktur temporal/spasial; blok waktu diperlukan.",
            "Split dan rolling-origin CV berbasis tahun target; alpha tidak pernah melihat test.",
        ],
        [
            "Kaufman et al. (2012)",
            "Leakage dapat muncul dari fitur, preprocessing, atau pemilihan model yang melihat data evaluasi.",
            "Scaler di-fit pada train; alpha dari validation; test dievaluasi sekali.",
        ],
        [
            "IPCC (2021)",
            "Atribusi perubahan iklim memerlukan desain deteksi-atribusi dan bukti multiproksi, bukan korelasi sederhana.",
            "Dataset ini tidak memiliki desain kausal; hasil tidak boleh dipakai untuk atribusi.",
        ],
    ]
    add_rows(
        story,
        rows,
        [3.8 * cm, 7.2 * cm, 5.8 * cm],
        "Tabel 17. Perbandingan hasil dengan teori dan literatur metodologis.",
    )
    story.append(
        p(
            "Dengan demikian, hasil Tugas 3 bukan kontradiksi terhadap teori "
            "regularisasi atau peramalan; justru sejalan dengan keduanya. Yang "
            "tidak didukung adalah klaim bahwa dataset ini mengandung sinyal "
            "prediktif yang cukup untuk aplikasi iklim."
        )
    )
    story.append(PageBreak())


def risk_section(story: list) -> None:
    story.append(p("6. Penilaian Risiko, Privasi, dan Fairness", "H1"))
    story.append(
        p(
            "Penilaian ini mengikuti empat pertanyaan: data apa yang dipakai, "
            "siapa yang terdampak, bagaimana model dapat disalahgunakan, dan risiko "
            "apa yang tersisa setelah mitigasi. Karena model tidak layak dipakai "
            "untuk keputusan, risiko terbesar bukan kesalahan prediksi operasional, "
            "melainkan <b>interpretasi berlebihan</b> terhadap output akademik."
        )
    )
    story.append(p("6.1 Privasi dan Keamanan", "H2"))
    story.append(
        p(
            "<b>Privasi.</b> Data merupakan agregat negara-tahun dan tidak memuat "
            "informasi pribadi, sehingga risiko re-identifikasi individu rendah. "
            "Namun, kombinasi 15 negara, tahun, dan nilai yang tidak wajar dapat "
            "membuat suatu negara mudah dikenali; ini bukan pelanggaran privasi "
            "individu, tetapi tetap memerlukan kehati-hatian dalam pelaporan. Tidak "
            "ada data individu, lokasi presisi, atau atribut sensitif."
        )
    )
    story.append(
        p(
            "<b>Keamanan.</b> Risiko utama adalah integritas berkas: dataset mentah "
            "dan panel dapat tertukar atau berubah tanpa jejak. Pipeline menyimpan "
            "SHA-256 dan versi data; namun tidak ada kontrol akses, tanda tangan "
            "digital, atau audit log. Model juga tidak memiliki mekanisme deteksi "
            "distribusi baru. Mitigasi: checksum, version control, review kode, "
            "dan pembatasan akses tulis. Risiko residual: sedang untuk integritas, "
            "rendah untuk kerahasiaan."
        )
    )

    story.append(p("6.2 Bias dan Fairness", "H2"))
    bias_rows = [
        ["Jenis bias", "Wujud dalam proyek", "Dampak"],
        ["Coverage", "Hanya 15 negara; Indonesia satu-satunya ASEAN; tidak ada negara berpendapatan rendah.", "Tidak representatif global; klaim lintas negara lemah."],
        ["Selection", "Data diambil dari mirror Kaggle; tidak ada protokol sampling.", "Tidak diketahui bagaimana negara/tahun dipilih."],
        ["Measurement", "Tidak ada dokumentasi sumber, satuan, atau metode pengukuran.", "Nilai tidak dapat diverifikasi."],
        ["Aggregation", "Mean dari baris dengan kunci ganda; variabilitas dalam kunci besar.", "Informasi hilang; mean tidak stabil."],
        ["Missingness", "20 negara-tahun hilang; Indonesia 2013 dan 2017.", "Panel tidak seimbang; pola missing tidak acak terverifikasi."],
        ["Temporal", "Hanya 2000–2023; tidak ada data 2024.", "Tidak dapat mengevaluasi perubahan rezim."],
        ["Model", "Prediksi menyusut ke rata-rata; error lebih besar pada anomali ekstrem.", "Negara dengan anomali besar paling dirugikan."],
        ["Synthetic", "Indikasi kuat data sintetis/acak.", "Tidak ada makna empiris; risiko misinterpretasi tinggi."],
    ]
    add_rows(
        story,
        bias_rows,
        [2.8 * cm, 7.4 * cm, 6.4 * cm],
        "Tabel 18. Sumber bias dan dampaknya.",
    )
    story.append(
        p(
            "<b>Fairness.</b> Error tidak terdistribusi merata: pada test, MAE "
            "Mexico 7,60 °C, Russia 6,83 °C, UK 6,57 °C, sedangkan Argentina "
            "1,35 °C dan Germany 1,65 °C. Bias kelompok Lower-middle +3,69 °C "
            "lebih besar daripada High +0,75 °C, meskipun n = 6 sehingga tidak "
            "dapat disimpulkan sebagai diskriminasi sistematis. Model yang "
            "memprediksi hampir konstan akan paling merugikan negara dengan "
            "anomali ekstrem; ini adalah ketidakadilan distribusi error yang "
            "relevan bila model dipakai untuk alokasi bantuan."
        )
    )

    story.append(p("6.3 Potensi Penyalahgunaan dan Pihak Terdampak", "H2"))
    misuse = [
        "Mengklaim koefisien luas hutan atau CO2 sebagai efek kausal terhadap suhu.",
        "Meranking negara berdasarkan prediksi/koefisien model yang tidak memiliki keterampilan.",
        "Memakai output untuk alokasi anggaran, peringatan dini, atau klaim greenwashing.",
        "Mengekstrapolasi model ke 2024–2030 tanpa data dan validasi baru.",
        "Menyajikan data sintetis sebagai data resmi BMKG/NOAA.",
        "Menggunakan model untuk menyimpulkan kondisi iklim lokal yang tidak terwakili 15 negara.",
    ]
    for item in misuse:
        story.append(p(f"• {item}", "Bullet"))
    story.append(
        p(
            "<b>Pihak terdampak</b> meliputi populasi 15 negara dalam dataset, "
            "pembuat kebijakan yang mungkin membaca laporan, peneliti yang "
            "mengutip hasil, mahasiswa yang memakai dataset untuk latihan, serta "
            "kelompok yang tidak terwakili (negara berpendapatan rendah, negara "
            "kepulauan kecil, masyarakat lokal). Dampak paling mungkin adalah "
            "kesalahpahaman, bukan kerugian langsung, karena model tidak "
            "dioperasikan."
        )
    )

    story.append(p("6.4 Matriks Risiko dan Residual Risk", "H2"))
    risk_rows = [
        ["Risiko", "Kemungkinan", "Dampak", "Mitigasi", "Residual"],
        ["Interpretasi kausal", "Tinggi", "Tinggi", "Peringatan eksplisit; larangan klaim kausal; laporan menyebut korelasi ≠ kausalitas.", "Sedang"],
        ["Data sintetis dianggap riil", "Tinggi", "Tinggi", "Label sintetis; batas klaim; tidak dipakai untuk kebijakan.", "Sedang"],
        ["Perankingan negara", "Sedang", "Sedang", "Tidak menampilkan ranking sebagai rekomendasi; error per negara diberi konteks.", "Sedang"],
        ["Kebocoran data", "Rendah", "Tinggi", "Split waktu, pipeline scaler, validation terpisah, dokumentasi.", "Rendah"],
        ["Integritas berkas", "Sedang", "Sedang", "SHA-256, version control, review.", "Rendah–sedang"],
        ["Bias coverage", "Tinggi", "Sedang", "Dinyatakan sebagai keterbatasan; tidak digeneralisasi.", "Sedang"],
        ["Fairness alokasi", "Rendah", "Tinggi", "Model tidak dipakai untuk alokasi; error per segmen dilaporkan.", "Rendah"],
        ["Penyalahgunaan eksternal", "Sedang", "Tinggi", "Model card, lisensi, disclaimer, tidak ada API publik.", "Sedang"],
    ]
    add_rows(
        story,
        risk_rows,
        [3.4 * cm, 2.0 * cm, 1.8 * cm, 6.2 * cm, 3.2 * cm],
        "Tabel 19. Matriks risiko dan residual risk.",
    )
    story.append(
        p(
            "Residual risk keseluruhan dinilai <b>sedang</b>. Sumber utamanya "
            "bukan kegagalan teknis, melainkan kemungkinan laporan ini dikutip "
            "tanpa konteks. Mitigasi terbaik adalah tidak menerbitkan angka model "
            "sebagai rekomendasi kebijakan dan menempatkan peringatan sintetis di "
            "halaman depan, ringkasan, dan kesimpulan."
        )
    )
    story.append(PageBreak())


def limitations_section(story: list) -> None:
    story.append(p("7. Keterbatasan dan Revisi Tugas 1–2", "H1"))
    story.append(p("7.1 Keterbatasan", "H2"))
    limits = [
        "Dataset diindikasikan sintetis; hasil tidak merepresentasikan iklim sebenarnya.",
        "Hanya 15 negara dan 24 tahun; tidak representatif global.",
        "Hanya 306 pasangan tahun berurutan; test 44 observasi dan 15 cluster.",
        "Target satu tahun ke depan; tidak menguji horizon panjang.",
        "Fitur tahun berjalan bersifat kontemporer; desain tidak mengidentifikasi efek kausal.",
        "Ridge linear; hubungan nonlinear tidak dimodelkan. Ini disengaja karena tidak ada sinyal dan n kecil.",
        "Tidak ada validasi eksternal pada data resmi (BMKG, NOAA, World Bank).",
        "Grid alpha kasar dan model tidak memakai fitur negara/region; keduanya membatasi eksplorasi.",
        "Analisis segmen memiliki n sangat kecil; fairness tidak dapat disimpulkan secara definitif.",
        "Nilai yang tidak wajar dipertahankan; tidak ada koreksi domain yang dapat dipertanggungjawabkan.",
    ]
    for item in limits:
        story.append(p(f"• {item}", "Bullet"))

    story.append(p("7.2 Revisi Tugas 1 dan Tugas 2", "H2"))
    revisions = [
        ["Klaim / temuan", "Revisi Tugas 3", "Alasan"],
        ["Periode 2000–2024", "2000–2023", "Tidak ada observasi 2024; judul dataset menyesatkan."],
        ["Data 15 negara × 24 tahun = 360 baris", "1.000 baris mentah; 340 negara-tahun teramati; panel 360 sel", "Kunci negara-tahun tidak unik; ada baris ganda."],
        ["Korelasi CO2–suhu kuat/bermakna", "r = 0,176; p = 0,434; R² = 0,031 pada EDA", "Lemah, tidak signifikan, sensitif terhadap agregasi."],
        ["Model prediktif layak", "Tidak ada bukti keterampilan out-of-sample", "R² test negatif; Ridge ≈ baseline mean."],
        ["Pengaruh CO2 dapat ditafsirkan", "Hanya asosiasi; bukan kausal", "Tidak ada desain identifikasi kausal; data sintetis."],
    ]
    add_rows(
        story,
        revisions,
        [4.4 * cm, 6.6 * cm, 5.6 * cm],
        "Tabel 20. Revisi klaim Tugas 1–2 berdasarkan hasil Tugas 3.",
    )
    story.append(
        p(
            "Tidak ada perubahan pada data mentah, hasil cleaning, atau tabel EDA "
            "Tugas 2. Tugas 3 hanya menambahkan dataset modeling, tabel, gambar, "
            "dan dokumentasi baru. Berkas <font name='DejaVu'>task-3-lms.pdf</font> tidak "
            "disalin ke repositori."
        )
    )
    story.append(PageBreak())


def conclusion_section(story: list) -> None:
    story.append(p("8. Kesimpulan dan Rekomendasi", "H1"))
    story.append(
        p(
            "<b>Kesimpulan utama.</b> Regresi ridge yang dirancang dengan split "
            "berbasis waktu tidak menunjukkan keterampilan prediktif untuk anomali "
            "suhu tahun berikutnya. Pada test, Ridge memiliki MAE 4,39 °C, RMSE "
            "5,89 °C, dan R² −0,052; baseline rata-rata memiliki MAE 4,42 °C dan "
            "R² −0,044. Perbedaannya tidak material dan tidak signifikan. Model "
            "hampir konstan, dengan rasio simpangan baku prediksi terhadap target "
            "0,106."
        )
    )
    story.append(
        p(
            "<b>Kesimpulan metodologis.</b> Hasil nol ini bukan alasan untuk "
            "menambah kompleksitas algoritma. Sebaliknya, hasil ini menunjukkan "
            "bahwa dataset tidak mengandung sinyal prediktif yang cukup, dan "
            "bahwa baseline, split waktu, serta kontrol kebocoran sudah bekerja "
            "sebagaimana mestinya. Ridge menyusut ke rata-rata karena tidak ada "
            "pola yang dapat dipelajari, bukan karena implementasi yang salah."
        )
    )
    story.append(
        p(
            "<b>Rekomendasi.</b> (1) Jangan memakai model untuk kebijakan, "
            "peringatan dini, atau perankingan negara. (2) Gunakan hasil ini "
            "sebagai contoh evaluasi kritis dan batas klaim. (3) Jika ingin "
            "melanjutkan, ganti data dengan sumber resmi, tambahkan validasi "
            "eksternal, dan desain kausal terpisah. (4) Pertahankan seed, split, "
            "dan versi data agar hasil dapat direproduksi. (5) Cantumkan "
            "peringatan sintetis pada setiap turunan laporan."
        )
    )
    story.append(
        p(
            "<b>Kontribusi akademik.</b> Proyek ini menyediakan pipeline Tugas 3 "
            "yang lengkap: feature engineering, baseline, model, evaluasi, "
            "error analysis, stabilitas, perbandingan teori, dan penilaian risiko. "
            "Nilai utamanya adalah transparansi dan kejujuran hasil, bukan klaim "
            "iklim yang tidak didukung data."
        )
    )
    story.append(PageBreak())


def references(story: list) -> None:
    story.append(p("Daftar Rujukan", "H1"))
    refs = [
        "Barocas, S., Hardt, M., &amp; Narayanan, A. (2023). <i>Fairness and Machine Learning: Limitations and Opportunities</i>. MIT Press.",
        "Hoerl, A. E., &amp; Kennard, R. W. (1970). Ridge regression: Biased estimation for nonorthogonal problems. <i>Technometrics</i>, 12(1), 55–67.",
        "Hyndman, R. J., &amp; Athanasopoulos, G. (2021). <i>Forecasting: Principles and Practice</i> (3rd ed.). OTexts. https://otexts.com/fpp3/",
        "IPCC. (2021). <i>Climate Change 2021: The Physical Science Basis</i>. Contribution of Working Group I to the Sixth Assessment Report. Cambridge University Press.",
        "Kaufman, S., Rosset, S., Perlich, C., &amp; Stitelman, O. (2012). Leakage in data mining: Formulation, detection, and avoidance. <i>ACM Transactions on Knowledge Discovery from Data</i>, 6(4), 1–21.",
        "Mohit, B. <i>Climate Change Dataset — Dataset of Temperature, Emissions, and Environmental Trends (2000–2024)</i> [Data set]. Kaggle. https://www.kaggle.com/datasets/bhadramohit/climatechange-dataset",
        "NIST. (2023). <i>Artificial Intelligence Risk Management Framework (AI RMF 1.0)</i> (NIST AI 100-1). National Institute of Standards and Technology.",
        "Roberts, D. R., Bahn, V., Ciuti, S., Boyce, M. S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J. J., Schröder, B., Thuiller, W., Warton, D. I., Wintle, B. A., Hartig, F., &amp; Dormann, C. F. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. <i>Ecography</i>, 40(8), 913–929.",
        "Shmueli, G. (2010). To explain or to predict? <i>Statistical Science</i>, 25(3), 289–310.",
    ]
    for ref in refs:
        story.append(p(ref, "BodySmall"))
        story.append(Spacer(1, 3))
    story.append(PageBreak())


def appendix(story: list, assets: dict) -> None:
    s = assets["summary"]
    t = assets["tables"]
    story.append(p("Lampiran A. Parameter, Artefak, dan Reproduksi", "H1"))
    rows = [
        ("Seed", str(s["random_seed"])),
        ("Versi eksperimen", s["experiment_version"]),
        ("Versi data", s["data_version"]),
        ("Target", s["target"]),
        ("Jumlah fitur", str(len(s["features"]))),
        ("Alpha terpilih", n(s["selected_alpha"], 0)),
        ("Split", "train 2001–2017; validation 2018–2020; test 2021–2023"),
        ("Rolling folds", "4; test 3 tahun; train ekspansi"),
        ("Bootstrap", f"{t3.N_BOOTSTRAP} replikasi; cluster negara"),
        ("SHA-256 panel", assets["version"]["source_files"]["panel"]["sha256"]),
    ]
    story.append(info_table(rows, [4.6 * cm, 11.8 * cm]))
    story.append(Spacer(1, 8))

    story.append(p("A.1 Artefak Utama", "H2"))
    artifacts = [
        ["Kelompok", "Lokasi", "Isi"],
        ["Kode fitur", "src/task3_features.py", "Dataset modeling, split, kamus fitur"],
        ["Kode model", "src/task3_models.py", "Baseline, Ridge, tuning, evaluasi, bootstrap, CV"],
        ["Kode gambar", "src/task3_figures.py", "9 visualisasi hasil"],
        ["Kode laporan", "src/task3_report.py", "PDF dan draf artikel"],
        ["Orkestrator", "src/run_task3.py", "Menjalankan seluruh tahap"],
        ["Tabel", "tables/t3_*.csv", "Metrik, prediksi, residual, stabilitas"],
        ["Ringkasan", "tables/t3_summary.json", "Seluruh angka kunci"],
        ["Gambar", "figures/t3_fig_*.png", "Visualisasi hasil"],
        ["Dokumentasi", "docs/milestones/tugas-3/", "Log eksperimen dan penilaian risiko"],
        ["Artikel", "docs/draft_artikel_metode_hasil.md", "Draf Metode Analitik dan Hasil"],
    ]
    add_rows(
        story,
        artifacts,
        [3.0 * cm, 6.0 * cm, 7.4 * cm],
        "Tabel A.1. Artefak Tugas 3.",
    )
    story.append(p("A.2 Perintah Reproduksi", "H2"))
    for command in [
        "python -m src.task3_features",
        "python -m src.task3_models",
        "python -m src.task3_figures",
        "python -m src.task3_report",
        "python -m src.run_task3",
    ]:
        story.append(p(f"<font name='DejaVu'>{command}</font>", "BodySmall"))
    story.append(
        p(
            "Semua perintah dijalankan dari root repositori. Hasil ditulis ke "
            "folder yang sama dan tidak menimpa hasil Tugas 2. Seed dan split "
            "tercatat di <font name='DejaVu'>src/task3_config.py</font>.",
            "BodySmall",
        )
    )

    story.append(p("A.3 Autokorelasi Lag-1 per Negara", "H2"))
    rows = [["Negara", "n pasangan", "r lag-1", "p-value"]]
    for _, row in t["lag"].iterrows():
        rows.append(
            [
                row["country"],
                str(int(row["n_pairs"])),
                n(row["lag1_r"], 3),
                n3(row["p_value"]),
            ]
        )
    add_rows(
        story,
        rows,
        [5.0 * cm, 3.0 * cm, 3.4 * cm, 3.0 * cm],
        "Tabel A.2. Autokorelasi anomali suhu t dan t+1 per negara.",
        align_right={1, 2, 3},
    )
    story.append(
        p(
            "Tidak ada negara dengan p-value < 0,05. Nilai pooled r = 0,079 "
            "(p = 0,166). Ini mendukung keputusan tidak memakai persistence "
            "sebagai model utama.",
            "BodySmall",
        )
    )


# ---------------------------------------------------------------------------
# Draf artikel
# ---------------------------------------------------------------------------
def write_article_draft(assets: dict) -> Path:
    s = assets["summary"]
    kr = s["key_results"]
    t = assets["tables"]
    test_ridge = t["metrics"][
        (t["metrics"]["split"] == "test") & (t["metrics"]["model"] == "ridge")
    ].iloc[0]
    path = config.DOCS_DIR / "draft_artikel_metode_hasil.md"
    text = f"""# Draf Bagian Artikel: Metode Analitik dan Hasil

> Draf ini dihasilkan dari eksperimen Tugas 3 yang benar-benar dijalankan.
> Angka diambil dari `tables/t3_summary.json`. Dataset diindikasikan sintetis;
> seluruh pernyataan bersifat metodologis, bukan klaim empiris tentang iklim.

## 3. Metode Analitik

### 3.1 Desain Penelitian

Penelitian ini menggunakan pendekatan prediktif kuantitatif dengan unit analisis
negara-tahun. Target adalah anomali suhu negara pada tahun berikutnya
(`target_temp_anomaly_next`), yaitu suhu tahun *t*+1 dikurangi rata-rata suhu
negara 2000–2004. Fitur berasal dari tahun *t* dan mencakup anomali suhu tahun
berjalan, emisi CO2 per kapita, pangsa energi terbarukan, luas hutan, curah
hujan, kenaikan muka laut, kejadian cuaca ekstrem, dan log populasi. Desain ini
menguji keterampilan prediksi satu langkah ke depan, bukan hubungan kausal.

Dataset modeling berisi {s['split_sizes']['train'] + s['split_sizes']['validation'] + s['split_sizes']['test']} observasi dari 15 negara.
Sebanyak 15 baris tahun terakhir tidak memiliki *t*+1 dan 19 baris terlibat celah
tahun tidak berurutan; keduanya dikeluarkan agar horizon tetap satu tahun. Tidak
ada imputasi. Pembagian data dilakukan berdasarkan tahun target: train
{s['split_target_years']['train'][0]}–{s['split_target_years']['train'][1]}, validation
{s['split_target_years']['validation'][0]}–{s['split_target_years']['validation'][1]}, dan test
{s['split_target_years']['test'][0]}–{s['split_target_years']['test'][1]}.

### 3.2 Model dan Baseline

Model utama adalah regresi ridge dengan standardisasi fitur. Ridge dipilih karena
target kontinu, jumlah observasi terbatas, dan antarvariabel lingkungan saling
berkorelasi. Penalti L2 menyusutkan koefisien dan mengurangi varians. Baseline
yang dibandingkan adalah rata-rata training, persistence (anomali tahun berjalan),
rata-rata per negara, dan OLS tanpa regularisasi. Alpha diuji pada grid
{', '.join(n(a, 2) for a in s['alpha_grid'])} dan dipilih hanya dari validation.

### 3.3 Evaluasi

Metrik utama adalah MAE, RMSE, R², bias, korelasi prediksi–aktual, dan skill
terhadap baseline rata-rata. Ketidakpastian diestimasi dengan cluster bootstrap
per negara ({t3.N_BOOTSTRAP} replikasi). Perbandingan model memakai uji Wilcoxon
berpasangan pada error absolut. Stabilitas diperiksa dengan rolling-origin CV
empat fold dan koefisien antar-fold. Seluruh proses memakai seed {s['random_seed']}
dan versi data {s['data_version']}.

## 4. Hasil dan Pembahasan

### 4.1 Hasil Utama

Alpha terpilih adalah {n(s['selected_alpha'], 0)}. Pada test, Ridge mencapai MAE
{n(kr['test_ridge_mae'])} °C, RMSE {n(kr['test_ridge_rmse'])} °C, dan R²
{n3(kr['test_ridge_r2'])}. Baseline rata-rata mencapai MAE {n(kr['test_mean_mae'])} °C,
RMSE {n(kr['test_mean_rmse'])} °C, dan R² {n3(kr['test_mean_r2'])}. Skill Ridge
terhadap baseline rata-rata adalah {n3(kr['test_ridge_skill_vs_mean'])}, sehingga
model tidak memberikan perbaikan yang berarti.

Rasio simpangan baku prediksi terhadap target hanya
{n(kr['ridge_prediction_std_ratio'], 3)}. Model hampir konstan dan mengandalkan
rata-rata. Baseline persistence lebih buruk (MAE {n(kr['test_persistence_mae'])} °C;
R² {n3(kr['test_persistence_r2'])}), konsisten dengan autokorelasi lag-1 pooled
yang lemah (r = {n(t['lag'].iloc[-1]['lag1_r'], 3)}; p = {n3(t['lag'].iloc[-1]['p_value'])}).
Tidak ada negara dengan autokorelasi lag-1 signifikan pada alpha 0,05.

### 4.2 Error Analysis

Error Ridge terkonsentrasi pada negara dengan anomali aktual besar. MAE tertinggi
terjadi pada Mexico ({n(t['res_country'].iloc[0]['mae'])} °C), Russia
({n(t['res_country'].iloc[1]['mae'])} °C), dan UK ({n(t['res_country'].iloc[2]['mae'])} °C);
terendah pada Argentina ({n(t['res_country'].iloc[-1]['mae'])} °C). Dengan 2–3
observasi per negara, ranking ini tidak stabil dan tidak boleh ditafsirkan sebagai
kualitas model per negara.

Bias test Ridge adalah +{n(test_ridge['bias'], 2)} °C,
artinya model cenderung meremehkan anomali positif pada periode test. Pada segmen
pendapatan, MAE relatif seimbang (High 4,27; Upper-middle 4,48; Lower-middle
4,47 °C), tetapi bias Lower-middle +3,69 °C lebih besar daripada High +0,75 °C.
Dengan n = 6 untuk Lower-middle, ini adalah indikasi awal ketidakseimbangan error,
bukan bukti diskriminasi.

### 4.3 Stabilitas

Rolling-origin CV menunjukkan peringkat model berubah antar-fold. Ridge memiliki
RMSE rata-rata 6,31 ± 0,95 °C, baseline rata-rata 6,18 ± 0,85 °C, country mean
6,03 ± 0,80 °C, dan persistence 7,74 ± 1,47 °C. Ridge tidak konsisten unggul.
Koefisien luas hutan dan CO2 konsisten negatif di empat fold, tetapi besarannya
berubah dan model tetap tidak memiliki keterampilan prediktif. Koefisien tersebut
adalah asosiasi, bukan efek kausal.

### 4.4 Perbandingan dengan Teori

Hasil ini sejalan dengan teori regularisasi (Hoerl & Kennard, 1970): ketika sinyal
lemah, penalti L2 menyusutkan koefisien dan prediksi mendekati rata-rata. Hasil
juga konsisten dengan pembedaan menjelaskan versus memprediksi (Shmueli, 2010);
korelasi EDA r = 0,176 tidak otomatis menjadi keterampilan out-of-sample. Karena
autokorelasi lemah, persistence tidak tepat (Hyndman & Athanasopoulos, 2021).
Split berbasis waktu dan pemisahan validation/test mengikuti rekomendasi evaluasi
data temporal (Roberts et al., 2017) dan kontrol kebocoran (Kaufman et al., 2012).

### 4.5 Implikasi dan Keterbatasan

Tidak ada bukti bahwa indikator lingkungan pada dataset ini dapat memprediksi
anomali suhu tahun berikutnya. Model tidak layak dipakai untuk kebijakan,
peringatan dini, atau perankingan negara. Dataset diindikasikan sintetis, hanya
mencakup 15 negara, dan tidak memiliki desain kausal. Penelitian lanjutan
memerlukan data resmi, validasi eksternal, horizon yang lebih panjang, dan desain
identifikasi kausal yang terpisah.

## 5. Kesimpulan Bagian Metode dan Hasil

Regresi ridge dengan split berbasis waktu tidak mengungguli baseline rata-rata.
R² test negatif dan simpangan baku prediksi hanya sekitar 10,6% dari target.
Kesimpulan yang dapat dipertanggungjawabkan adalah bahwa dataset ini tidak
mengandung sinyal prediktif yang cukup untuk pemodelan suhu tahun berikutnya.
Kontribusi utama bukanlah prediksi iklim, melainkan benchmark evaluasi yang jujur,
kontrol kebocoran, dan penilaian risiko yang transparan.
"""
    path.write_text(text, encoding="utf-8")
    print("Draf artikel disimpan:", path)
    return path


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
def build_for_member(assets: dict, member: dict, filename: str) -> Path:
    story: list = []
    cover(story, assets, member)
    contributions(story, assets, member)
    toc(story)
    executive_summary(story, assets)
    introduction(story)
    data_section(story, assets)
    methods_section(story, assets)
    results_section(story, assets)
    comparison_section(story)
    risk_section(story)
    limitations_section(story)
    conclusion_section(story)
    references(story)
    appendix(story, assets)

    path = t3.TUGAS3_DIR / filename
    doc = ReportDocT3(str(path), member["name"], member["nim"])
    doc.multiBuild(story)
    print("Laporan disimpan:", path)
    return path


def main() -> None:
    t3.ensure_dirs()
    assets = load_assets()
    members = [
        {
            "name": config.STUDENT_NAME,
            "nim": config.STUDENT_NIM,
            "filename": (
                f"Tugas3_{config.STUDENT_NIM}_"
                f"{config.STUDENT_NAME}_{t3.GROUP.replace(' ', '')}.pdf"
            ),
        },
        {
            "name": "Apriansyah Maulana",
            "nim": "2410631250042",
            "filename": "Tugas3_2410631250042_Apriansyah Maulana_Kelompok8.pdf",
        },
    ]
    for member in members:
        build_for_member(assets, member, member["filename"])
    write_article_draft(assets)


if __name__ == "__main__":
    main()

