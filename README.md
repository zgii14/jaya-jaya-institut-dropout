# Proyek Akhir: Menyelesaikan Permasalahan Institusi Pendidikan

- Nama: Muhammad Rozagi
- Email: muhammadrozagi09@gmail.com
- Id Dicoding: rzgiii09

## Business Understanding

Jaya Jaya Institut adalah institusi pendidikan tinggi yang berdiri sejak tahun 2000 dan sudah mencetak banyak lulusan dengan reputasi baik. Di balik itu, institusi ini menghadapi masalah serius: banyak mahasiswa yang tidak menyelesaikan studinya alias dropout. Dari 4.424 mahasiswa dalam data, 1.421 orang (32,1%) berstatus dropout. Jika dihitung hanya dari mahasiswa yang hasil studinya sudah diketahui (Graduate dan Dropout), dropout rate mencapai 39,1%.

Dropout yang tinggi merugikan institusi dari sisi reputasi, akreditasi, dan pendapatan, sekaligus merugikan mahasiswa yang sudah menginvestasikan waktu dan biaya. Karena itu, Jaya Jaya Institut ingin mendeteksi mahasiswa yang berpotensi dropout sedini mungkin agar bisa diberi bimbingan khusus.

### Permasalahan Bisnis

1. Faktor apa saja yang paling berkaitan dengan mahasiswa dropout di Jaya Jaya Institut?
2. Bagaimana memprediksi mahasiswa yang berisiko dropout sedini mungkin, mulai dari saat pendaftaran hingga akhir semester 2?
3. Mahasiswa aktif (Enrolled) mana saja yang perlu diprioritaskan untuk mendapat bimbingan?
4. Bagaimana pihak institusi dapat memantau kondisi dropout dan faktor-faktornya secara berkala?

### Cakupan Proyek

1. Eksplorasi data untuk menemukan faktor yang berkaitan dengan dropout, termasuk uji statistik (chi-square dan Mann-Whitney) untuk memastikan perbedaannya bermakna.
2. Membangun model klasifikasi Dropout vs Graduate untuk tiga tahap waktu, yaitu saat pendaftaran, akhir semester 1, dan akhir semester 2, sehingga institusi bisa bertindak lebih awal.
3. Memberikan skor risiko dropout untuk 794 mahasiswa Enrolled menggunakan model akhir semester 2.
4. Membuat business dashboard di Metabase untuk memantau dropout rate, faktor-faktornya, dan daftar mahasiswa prioritas.
5. Membuat prototype sistem machine learning dengan Streamlit yang bisa memprediksi satu mahasiswa maupun banyak mahasiswa sekaligus lewat file CSV.

### Persiapan

Sumber data: [Students' Performance dataset dari Dicoding](https://github.com/dicodingacademy/dicoding_dataset/tree/main/students_performance), berisi 4.424 mahasiswa dengan 37 kolom (data pendaftaran, demografi, sosial ekonomi, dan nilai akademik semester 1 dan 2). Penjelasan setiap kolom ada di `data_description.md`.

Setup environment (Python 3.13):

```bash
# Dengan conda
conda create --name jji-dropout python=3.13
conda activate jji-dropout
pip install -r requirements.txt

# Atau dengan venv
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Linux / macOS
pip install -r requirements.txt
```

Versi library di `requirements.txt` sama dengan versi yang dipakai saat melatih model, jadi file model di folder `model/` bisa dimuat tanpa error.

Struktur folder:

| File | Keterangan |
|---|---|
| `notebook.ipynb` | Seluruh proses: data understanding, EDA, modeling, evaluasi, dan skor risiko Enrolled |
| `app.py` | Prototype Streamlit |
| `label_mapping.py` | Kamus kode ke label (program studi, jalur masuk, dan lain-lain) yang dipakai notebook dan aplikasi |
| `model/` | Tiga model: `model_pendaftaran.joblib`, `model_semester_1.joblib`, `model_semester_2.joblib` |
| `student_dashboard.csv`, `faktor_dropout.csv` | Data hasil notebook untuk dashboard |
| `upload_ke_supabase.py` | Script upload data dashboard ke Supabase (PostgreSQL) |
| `dashboard_queries.sql` | Query SQL setiap kartu dashboard |
| `metabase.db.mv.db` | Database Metabase berisi dashboard |
| `rzgiii09-dashboard.png` | Screenshot dashboard |

## Business Dashboard

Dashboard **Student Dropout Monitoring - Jaya Jaya Institut** dibuat dengan Metabase dan terhubung ke database PostgreSQL di Supabase. Dashboard dibagi menjadi beberapa bagian:

1. **Ringkasan**: total mahasiswa (4.424), dropout rate (39,1%), jumlah mahasiswa dropout (1.421), jumlah mahasiswa Enrolled berisiko tinggi (432), komposisi status mahasiswa, dan dropout rate per program studi.
2. **Faktor akademik**: dropout rate berdasarkan persentase mata kuliah yang lulus di semester 1 dan semester 2.
3. **Faktor keuangan**: dropout rate berdasarkan pembayaran uang kuliah, tunggakan, dan beasiswa.
4. **Profil saat mendaftar**: dropout rate berdasarkan usia, jalur masuk, gender, dan waktu kuliah.
5. **Model dan mahasiswa berisiko**: faktor paling berpengaruh menurut model, sebaran tingkat risiko mahasiswa Enrolled, dan daftar 20 mahasiswa prioritas.
6. **Analisis dan rekomendasi**: ringkasan temuan dan tindakan yang disarankan.

Setiap grafik dropout rate diberi garis rata-rata 39,1% agar kelompok yang berada di atas rata-rata mudah dikenali.

Cara membuka dashboard:

```bash
docker pull metabase/metabase:latest
docker run -d -p 3000:3000 --name metabase metabase/metabase
docker cp metabase.db.mv.db metabase:/metabase.db/metabase.db.mv.db
docker restart metabase
```

Buka `http://localhost:3000` dan login dengan:

- Email: root@mail.com
- Password: root123

## Menjalankan Sistem Machine Learning

Prototype dibuat dengan Streamlit dan bisa diakses di: **https://jji-dropout-rzgiii09.streamlit.app/**

Untuk menjalankan secara lokal setelah setup environment:

```bash
streamlit run app.py
```

Cara memakai aplikasi:

1. Pilih tahap prediksi di sidebar: **Saat pendaftaran**, **Akhir semester 1**, atau **Akhir semester 2**. Semakin lanjut tahapnya, semakin banyak data akademik yang dipakai dan semakin akurat prediksinya.
2. Tab **Prediksi satu mahasiswa**: isi data mahasiswa di form, lalu klik tombol prediksi. Aplikasi menampilkan probabilitas dropout, tingkat risiko (Rendah, Sedang, atau Tinggi), dan saran tindakan sesuai kondisi mahasiswa.
3. Tab **Prediksi banyak mahasiswa (CSV)**: upload file CSV dengan format kolom yang sama seperti `data.csv` (pemisah `;` atau `,` keduanya bisa). Hasil prediksi bisa diunduh sebagai CSV.

Model yang dipakai adalah Logistic Regression di ketiga tahap. Model ini dipilih karena performanya setara dengan Random Forest dan Hist Gradient Boosting (selisih ROC-AUC saat cross-validation kurang dari 0,005), tetapi lebih sederhana dan lebih mudah dijelaskan. Hasil pada data uji (726 mahasiswa):

| Tahap | ROC-AUC | Recall dropout | F1 dropout | Akurasi |
|---|---|---|---|---|
| Saat pendaftaran | 0,848 | 0,718 | 0,712 | 0,773 |
| Akhir semester 1 | 0,950 | 0,905 | 0,860 | 0,884 |
| Akhir semester 2 | 0,975 | 0,930 | 0,898 | 0,917 |

## Conclusion

Dropout di Jaya Jaya Institut paling kuat berkaitan dengan **performa akademik di tahun pertama**. Mahasiswa yang hanya lulus 0-50% mata kuliah di semester 1 memiliki dropout rate 88-95%, sedangkan mahasiswa yang lulus semua mata kuliah hanya 9,8%. Pola yang sama terlihat di semester 2 (6,4% untuk yang lulus semua). Model juga menempatkan jumlah mata kuliah lulus semester 2 dan semester 1 sebagai dua faktor paling berpengaruh.

Faktor kedua adalah **kondisi keuangan**. Mahasiswa yang menunggak uang kuliah memiliki dropout rate 94,0% dibanding 30,7% untuk yang membayar tepat waktu. Mahasiswa dengan tunggakan mencapai 75,5%, sedangkan penerima beasiswa hanya 13,8% (bukan penerima 48,4%).

Faktor ketiga adalah **profil mahasiswa non-tradisional**. Mahasiswa yang mendaftar di usia 23 tahun ke atas memiliki dropout rate sekitar 62-64%, jauh di atas usia 17-19 tahun (25,2%). Jalur masuk usia di atas 23 tahun (65,5%), mahasiswa kelas malam (50,7%), dan program studi seperti Informatics Engineering (86,8%) juga berada jauh di atas rata-rata. Faktor-faktor ini saling berkaitan, sehingga perlu dibaca sebagai penanda risiko, bukan sebagai penyebab langsung.

Model yang dibangun mampu mendeteksi risiko sejak awal. Saat pendaftaran saja, model sudah mencapai ROC-AUC 0,848, dan setelah semester 2 meningkat menjadi 0,975 dengan recall dropout 93%. Dengan model akhir semester 2, **432 dari 794 mahasiswa Enrolled berisiko tinggi**. Perlu dicatat, status Enrolled berarti mahasiswa belum lulus tepat waktu, dan rata-rata persentase mata kuliah lulus mereka di semester 2 hanya 65% (Graduate 90%, Dropout 29%), sehingga banyaknya mahasiswa berisiko tinggi di kelompok ini memang sesuai dengan kondisi akademiknya.

### Rekomendasi Action Items

- **Jalankan sistem peringatan dini setelah semester 1.** Mahasiswa yang lulus 50% mata kuliah atau kurang langsung dijadwalkan bertemu dosen pembimbing akademik dan diberi program remedial atau tutor sebaya sebelum semester 2 dimulai.
- **Pantau pembayaran uang kuliah setiap bulan.** Mahasiswa yang mulai menunggak dihubungi bagian keuangan untuk ditawarkan skema cicilan, keringanan, atau bantuan dana darurat sebelum tunggakannya menumpuk.
- **Perluas beasiswa berbasis kebutuhan.** Penerima beasiswa memiliki dropout rate paling rendah, sehingga beasiswa dapat diprioritaskan bagi mahasiswa dengan skor risiko tinggi dan kendala finansial.
- **Sediakan dukungan untuk mahasiswa non-tradisional.** Mahasiswa usia 23 tahun ke atas dan kelas malam membutuhkan jadwal yang lebih fleksibel, materi daring, dan mentoring yang menyesuaikan dengan kesibukan kerja atau keluarga.
- **Evaluasi program studi dengan dropout tertinggi.** Tinjau kurikulum dan beban mata kuliah tahun pertama di Informatics Engineering, Equinculture, dan Management kelas malam.
- **Tindak lanjuti daftar prioritas setiap semester.** Mulai dari 432 mahasiswa Enrolled berisiko tinggi, gunakan prototype prediksi di setiap akhir semester untuk memperbarui daftar dan memantau hasil intervensi.
