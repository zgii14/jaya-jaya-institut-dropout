"""Prototype sistem peringatan dini dropout Jaya Jaya Institut.

Jalankan secara lokal dengan:
    streamlit run app.py
"""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

from label_mapping import APPLICATION_MODE, COURSE, MARITAL_STATUS

BASE_DIR = Path(__file__).parent
MODEL_DIR = BASE_DIR / "model"

TAHAP = {
    "Saat pendaftaran": "pendaftaran",
    "Akhir semester 1": "semester_1",
    "Akhir semester 2": "semester_2",
}
WARNA_RISIKO = {"Tinggi": "#d9480f", "Sedang": "#c28a00", "Rendah": "#2b8a3e"}

st.set_page_config(page_title="Peringatan Dini Dropout", page_icon="🎓", layout="wide")


@st.cache_resource
def muat_model(tahap):
    return joblib.load(MODEL_DIR / f"model_{tahap}.joblib")


def tambah_fitur(data):
    """Fitur turunan yang sama persis dengan di notebook."""
    data = data.copy()
    for sem in ["1st", "2nd"]:
        diambil = data.get(f"Curricular_units_{sem}_sem_enrolled")
        lulus = data.get(f"Curricular_units_{sem}_sem_approved")
        if diambil is None or lulus is None:
            continue
        data[f"Approval_rate_{sem}_sem"] = np.where(diambil > 0, lulus / diambil.where(diambil > 0, 1), 0.0)
    return data


def kategori_risiko(proba, threshold):
    if proba >= threshold:
        return "Tinggi"
    if proba >= threshold / 2:
        return "Sedang"
    return "Rendah"


def pilih_kode(label, mapping, default, help_text=None):
    kode = list(mapping.keys())
    return st.selectbox(label, kode, index=kode.index(default),
                        format_func=lambda k: mapping[k], help=help_text)


def ya_tidak(label, default=False, help_text=None):
    return int(st.toggle(label, value=default, help=help_text))


def input_semester(sem, label):
    st.markdown(f"**{label}**")
    c1, c2, c3 = st.columns(3)
    enrolled = c1.number_input("Mata kuliah diambil", 0, 30, 6, key=f"enr_{sem}")
    approved = c2.number_input("Mata kuliah lulus", 0, 30, 5, key=f"app_{sem}")
    grade = c3.number_input("Nilai rata-rata (0-20)", 0.0, 20.0, 12.5, step=0.1, key=f"grd_{sem}")
    c4, c5, c6 = st.columns(3)
    evaluations = c4.number_input("Jumlah evaluasi/ujian", 0, 50, 8, key=f"eva_{sem}")
    credited = c5.number_input("Mata kuliah dikonversi", 0, 30, 0, key=f"cre_{sem}",
                               help="Mata kuliah yang diakui dari studi sebelumnya")
    without_eval = c6.number_input("Mata kuliah tanpa evaluasi", 0, 30, 0, key=f"woe_{sem}")
    return {
        f"Curricular_units_{sem}_sem_enrolled": enrolled,
        f"Curricular_units_{sem}_sem_approved": approved,
        f"Curricular_units_{sem}_sem_grade": grade,
        f"Curricular_units_{sem}_sem_evaluations": evaluations,
        f"Curricular_units_{sem}_sem_credited": credited,
        f"Curricular_units_{sem}_sem_without_evaluations": without_eval,
    }


def saran_tindakan(data, risiko):
    saran = []
    if data.get("Tuition_fees_up_to_date", 1) == 0 or data.get("Debtor", 0) == 1:
        saran.append("Hubungkan dengan bagian keuangan untuk membahas keringanan atau cicilan uang kuliah.")
    for sem, nama in [("1st", "semester 1"), ("2nd", "semester 2")]:
        rate = data.get(f"Approval_rate_{sem}_sem")
        if rate is not None and rate < 0.5:
            saran.append(f"Hanya {rate:.0%} mata kuliah {nama} yang lulus. Jadwalkan bimbingan "
                         "akademik dan pertimbangkan program remedial atau tutor sebaya.")
    if data.get("Scholarship_holder", 1) == 0 and risiko != "Rendah":
        saran.append("Periksa kelayakan mahasiswa untuk program beasiswa atau bantuan biaya.")
    if data.get("Age_at_enrollment", 0) >= 23 and risiko != "Rendah":
        saran.append("Mahasiswa dewasa sering terbentur pekerjaan atau keluarga. Tawarkan jadwal "
                     "yang lebih fleksibel atau kelas malam.")
    if not saran:
        saran.append("Tidak ada faktor risiko menonjol. Cukup dipantau lewat evaluasi rutin.")
    return saran


# ---------------------------------------------------------------------------
st.title("🎓 Sistem Peringatan Dini Dropout")
st.caption("Prototype untuk Jaya Jaya Institut. Memperkirakan risiko dropout mahasiswa berdasarkan "
           "data pendaftaran, kondisi keuangan, dan hasil akademik.")

with st.sidebar:
    st.header("Pengaturan")
    label_tahap = st.radio(
        "Tahap prediksi", list(TAHAP.keys()), index=2,
        help="Semakin banyak data semester yang tersedia, semakin akurat prediksinya.")
    tahap = TAHAP[label_tahap]
    artefak = muat_model(tahap)
    st.metric("Threshold risiko tinggi", f"{artefak['threshold']:.2f}")
    st.caption(f"Model: {artefak['model_name']}")
    st.divider()
    st.markdown(
        "**Kategori risiko**\n\n"
        "- **Tinggi**: probabilitas di atas threshold\n"
        "- **Sedang**: setengah threshold sampai threshold\n"
        "- **Rendah**: di bawah setengah threshold\n\n"
        "Probabilitas dibaca sebagai urutan prioritas, bukan peluang pasti."
    )

tab_satu, tab_banyak = st.tabs(["Prediksi satu mahasiswa", "Prediksi banyak mahasiswa (CSV)"])

with tab_satu:
    data = {}
    with st.form("form_mahasiswa"):
        st.subheader("Profil dan pendaftaran")
        c1, c2, c3 = st.columns(3)
        with c1:
            data["Course"] = pilih_kode("Program studi", COURSE, 9500)
            data["Application_mode"] = pilih_kode("Jalur masuk", APPLICATION_MODE, 1)
            data["Application_order"] = st.slider("Urutan pilihan prodi", 0, 9, 1,
                                                  help="0 = pilihan pertama, 9 = pilihan terakhir")
        with c2:
            data["Age_at_enrollment"] = st.number_input("Usia saat mendaftar", 17, 70, 19)
            data["Gender"] = st.radio("Gender", [0, 1], horizontal=True,
                                      format_func=lambda k: "Perempuan" if k == 0 else "Laki-laki")
            data["Marital_status"] = pilih_kode("Status pernikahan", MARITAL_STATUS, 1)
        with c3:
            data["Previous_qualification_grade"] = st.number_input(
                "Nilai pendidikan sebelumnya (0-200)", 0.0, 200.0, 133.0, step=0.5)
            data["Admission_grade"] = st.number_input("Nilai masuk (0-200)", 0.0, 200.0, 127.0, step=0.5)
            data["Daytime_evening_attendance"] = st.radio(
                "Waktu kuliah", [1, 0], horizontal=True,
                format_func=lambda k: "Siang" if k == 1 else "Malam")
            data["Displaced"] = ya_tidak("Merantau (tinggal jauh dari rumah)", True)

        st.subheader("Kondisi keuangan")
        k1, k2, k3 = st.columns(3)
        with k1:
            data["Tuition_fees_up_to_date"] = ya_tidak("Uang kuliah dibayar tepat waktu", True)
        with k2:
            data["Debtor"] = ya_tidak("Memiliki tunggakan", False)
        with k3:
            data["Scholarship_holder"] = ya_tidak("Penerima beasiswa", False)

        if tahap in ("semester_1", "semester_2"):
            st.subheader("Hasil akademik")
            data.update(input_semester("1st", "Semester 1"))
        if tahap == "semester_2":
            data.update(input_semester("2nd", "Semester 2"))

        kirim = st.form_submit_button("Prediksi risiko", type="primary", use_container_width=True)

    if kirim:
        galat = [
            f"Mata kuliah lulus di {nama} tidak boleh lebih banyak dari yang diambil."
            for sem, nama in [("1st", "semester 1"), ("2nd", "semester 2")]
            if f"Curricular_units_{sem}_sem_approved" in data
            and data[f"Curricular_units_{sem}_sem_approved"] > data[f"Curricular_units_{sem}_sem_enrolled"]
        ]
        if galat:
            for g in galat:
                st.error(g)
        else:
            baris = tambah_fitur(pd.DataFrame([data]))
            proba = float(artefak["pipeline"].predict_proba(baris[artefak["features"]])[:, 1][0])
            risiko = kategori_risiko(proba, artefak["threshold"])
            data.update(baris.iloc[0].to_dict())

            h1, h2 = st.columns([1, 2])
            with h1:
                st.metric("Skor risiko dropout", f"{proba:.0%}")
                st.markdown(
                    f"<div style='padding:10px 14px;border-radius:8px;background:{WARNA_RISIKO[risiko]};"
                    f"color:white;font-weight:600;text-align:center'>Risiko {risiko}</div>",
                    unsafe_allow_html=True)
                st.progress(min(proba, 1.0))
            with h2:
                st.markdown("**Saran tindak lanjut**")
                for s in saran_tindakan(data, risiko):
                    st.markdown(f"- {s}")

with tab_banyak:
    st.markdown(
        "Unggah file CSV dengan kolom yang sama seperti `data.csv` dari Dicoding "
        "(pemisah titik koma atau koma). Kolom `Status` boleh ada atau tidak. "
        "Hasil prediksi bisa diunduh kembali dan diurutkan dari risiko tertinggi.")
    berkas = st.file_uploader("File CSV mahasiswa", type="csv")
    if berkas is not None:
        mentah = pd.read_csv(berkas, sep=None, engine="python")
        mentah.columns = [c.replace("\ufeff", "") for c in mentah.columns]
        data_batch = tambah_fitur(mentah)
        hilang = [k for k in artefak["features"] if k not in data_batch.columns]
        if hilang:
            st.error("Kolom berikut tidak ditemukan: " + ", ".join(hilang))
        else:
            proba = artefak["pipeline"].predict_proba(data_batch[artefak["features"]])[:, 1]
            hasil = pd.DataFrame({
                "Baris": np.arange(1, len(mentah) + 1),
                "Program studi": mentah["Course"].map(COURSE).fillna("Tidak diketahui"),
                "Skor risiko": proba.round(3),
                "Kategori risiko": [kategori_risiko(p, artefak["threshold"]) for p in proba],
            })
            if "Status" in mentah.columns:
                hasil["Status di data"] = mentah["Status"].values
            hasil = hasil.sort_values("Skor risiko", ascending=False)

            r1, r2, r3 = st.columns(3)
            for kol, level in zip((r1, r2, r3), ("Tinggi", "Sedang", "Rendah")):
                kol.metric(f"Risiko {level}", int((hasil["Kategori risiko"] == level).sum()))
            st.dataframe(hasil, use_container_width=True, hide_index=True)
            st.download_button("Unduh hasil prediksi", hasil.to_csv(index=False).encode("utf-8"),
                               file_name="hasil_prediksi_dropout.csv", mime="text/csv")
