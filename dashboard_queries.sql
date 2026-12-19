-- Query untuk setiap kartu dashboard Metabase "Student Dropout Monitoring - Jaya Jaya Institut".
-- Dropout rate dihitung dari mahasiswa yang hasil akhirnya sudah diketahui (Dropout atau Graduate),
-- yaitu baris dengan "Dropout_flag" tidak kosong.

-- =========================================================
-- BARIS 1: KPI (Number)
-- =========================================================

-- K1. Total mahasiswa
SELECT COUNT(*) AS "Total mahasiswa"
FROM student_dashboard;

-- K2. Dropout rate
SELECT ROUND((AVG("Dropout_flag") * 100)::numeric, 1) AS "Dropout rate (%)"
FROM student_dashboard
WHERE "Dropout_flag" IS NOT NULL;

-- K3. Jumlah mahasiswa dropout
SELECT COUNT(*) AS "Mahasiswa dropout"
FROM student_dashboard
WHERE "Status" = 'Dropout';

-- K4. Mahasiswa Enrolled berisiko tinggi
SELECT COUNT(*) AS "Enrolled berisiko tinggi"
FROM student_dashboard
WHERE "Status" = 'Enrolled' AND "Risk_level" = 'Tinggi';

-- =========================================================
-- BARIS 2: komposisi dan program studi
-- =========================================================

-- 1. Komposisi status mahasiswa (Pie / donut)
SELECT "Status", COUNT(*) AS "Jumlah mahasiswa"
FROM student_dashboard
GROUP BY "Status"
ORDER BY "Jumlah mahasiswa" DESC;

-- 2. Dropout rate per program studi, minimal 30 mahasiswa (Row)
SELECT "Course_name" AS "Program studi",
       ROUND((AVG("Dropout_flag") * 100)::numeric, 1) AS "Dropout rate (%)"
FROM student_dashboard
WHERE "Dropout_flag" IS NOT NULL
GROUP BY "Course_name"
HAVING COUNT(*) >= 30
ORDER BY "Dropout rate (%)" DESC;

-- =========================================================
-- BARIS 3: faktor akademik
-- =========================================================

-- 3. Dropout rate berdasarkan persentase mata kuliah lulus semester 1 (Bar)
SELECT "Approval_group_sem1" AS "Mata kuliah lulus semester 1",
       ROUND((AVG("Dropout_flag") * 100)::numeric, 1) AS "Dropout rate (%)"
FROM student_dashboard
WHERE "Dropout_flag" IS NOT NULL
GROUP BY "Approval_group_sem1"
ORDER BY MIN("Approval_rate_1st_sem");

-- 4. Dropout rate berdasarkan persentase mata kuliah lulus semester 2 (Bar)
SELECT "Approval_group_sem2" AS "Mata kuliah lulus semester 2",
       ROUND((AVG("Dropout_flag") * 100)::numeric, 1) AS "Dropout rate (%)"
FROM student_dashboard
WHERE "Dropout_flag" IS NOT NULL
GROUP BY "Approval_group_sem2"
ORDER BY MIN("Approval_rate_2nd_sem");

-- =========================================================
-- BARIS 4: faktor keuangan
-- =========================================================

-- 5. Dropout rate berdasarkan pembayaran uang kuliah (Bar)
SELECT CASE "Tuition_fees_up_to_date_name" WHEN 'Yes' THEN 'Tepat waktu' ELSE 'Menunggak' END
         AS "Uang kuliah",
       ROUND((AVG("Dropout_flag") * 100)::numeric, 1) AS "Dropout rate (%)"
FROM student_dashboard
WHERE "Dropout_flag" IS NOT NULL
GROUP BY "Tuition_fees_up_to_date_name"
ORDER BY "Dropout rate (%)" DESC;

-- 6. Dropout rate berdasarkan status debtor (Bar)
SELECT CASE "Debtor_name" WHEN 'Yes' THEN 'Punya tunggakan' ELSE 'Tidak ada tunggakan' END
         AS "Tunggakan",
       ROUND((AVG("Dropout_flag") * 100)::numeric, 1) AS "Dropout rate (%)"
FROM student_dashboard
WHERE "Dropout_flag" IS NOT NULL
GROUP BY "Debtor_name"
ORDER BY "Dropout rate (%)" DESC;

-- 7. Dropout rate berdasarkan beasiswa (Bar)
SELECT CASE "Scholarship_holder_name" WHEN 'Yes' THEN 'Penerima beasiswa' ELSE 'Bukan penerima' END
         AS "Beasiswa",
       ROUND((AVG("Dropout_flag") * 100)::numeric, 1) AS "Dropout rate (%)"
FROM student_dashboard
WHERE "Dropout_flag" IS NOT NULL
GROUP BY "Scholarship_holder_name"
ORDER BY "Dropout rate (%)" DESC;

-- =========================================================
-- BARIS 5: profil saat mendaftar
-- =========================================================

-- 8. Dropout rate berdasarkan usia saat mendaftar (Bar)
SELECT "Age_group" || ' tahun' AS "Usia saat mendaftar",
       ROUND((AVG("Dropout_flag") * 100)::numeric, 1) AS "Dropout rate (%)"
FROM student_dashboard
WHERE "Dropout_flag" IS NOT NULL
GROUP BY "Age_group"
ORDER BY MIN("Age_at_enrollment");

-- 9. Dropout rate berdasarkan jalur masuk, minimal 30 mahasiswa (Row)
SELECT "Application_mode_name" AS "Jalur masuk",
       ROUND((AVG("Dropout_flag") * 100)::numeric, 1) AS "Dropout rate (%)"
FROM student_dashboard
WHERE "Dropout_flag" IS NOT NULL
GROUP BY "Application_mode_name"
HAVING COUNT(*) >= 30
ORDER BY "Dropout rate (%)" DESC;

-- 10. Dropout rate berdasarkan gender (Bar)
SELECT "Gender_name" AS "Gender",
       ROUND((AVG("Dropout_flag") * 100)::numeric, 1) AS "Dropout rate (%)"
FROM student_dashboard
WHERE "Dropout_flag" IS NOT NULL
GROUP BY "Gender_name"
ORDER BY "Dropout rate (%)" DESC;

-- 11. Dropout rate berdasarkan waktu kuliah (Bar)
SELECT "Attendance_name" AS "Waktu kuliah",
       ROUND((AVG("Dropout_flag") * 100)::numeric, 1) AS "Dropout rate (%)"
FROM student_dashboard
WHERE "Dropout_flag" IS NOT NULL
GROUP BY "Attendance_name"
ORDER BY "Dropout rate (%)" DESC;

-- =========================================================
-- BARIS 6: model dan mahasiswa berisiko
-- =========================================================

-- 12. Faktor paling berpengaruh menurut model akhir semester 2 (Row)
SELECT CASE "fitur"
         WHEN 'Curricular_units_2nd_sem_approved' THEN 'MK lulus semester 2'
         WHEN 'Curricular_units_1st_sem_approved' THEN 'MK lulus semester 1'
         WHEN 'Approval_rate_2nd_sem' THEN 'Persentase MK lulus sem 2'
         WHEN 'Curricular_units_2nd_sem_enrolled' THEN 'MK diambil semester 2'
         WHEN 'Tuition_fees_up_to_date' THEN 'Uang kuliah lancar'
         WHEN 'Curricular_units_1st_sem_enrolled' THEN 'MK diambil semester 1'
         WHEN 'Course' THEN 'Program studi'
         WHEN 'Curricular_units_1st_sem_credited' THEN 'MK dikreditkan sem 1'
         ELSE "fitur" END AS "Faktor",
       ROUND("penurunan_auc"::numeric, 3) AS "Pengaruh (penurunan AUC)"
FROM faktor_dropout
WHERE "tahap" = 'semester_2'
ORDER BY "penurunan_auc" DESC
LIMIT 8;

-- 13. Sebaran tingkat risiko mahasiswa Enrolled (Bar)
SELECT "Risk_level" AS "Tingkat risiko", COUNT(*) AS "Jumlah mahasiswa"
FROM student_dashboard
WHERE "Status" = 'Enrolled'
GROUP BY "Risk_level"
ORDER BY CASE "Risk_level" WHEN 'Tinggi' THEN 1 WHEN 'Sedang' THEN 2 ELSE 3 END;

-- 14. Daftar prioritas mahasiswa Enrolled berisiko tinggi (Table)
SELECT "Student_id" AS "ID", "Course_name" AS "Program studi",
       "Tuition_fees_up_to_date_name" AS "Uang kuliah lancar",
       "Debtor_name" AS "Tunggakan",
       ROUND(("Approval_rate_1st_sem" * 100)::numeric, 0) AS "Lulus MK sem 1 (%)",
       ROUND(("Approval_rate_2nd_sem" * 100)::numeric, 0) AS "Lulus MK sem 2 (%)",
       ROUND("Dropout_probability"::numeric, 2) AS "Skor risiko"
FROM student_dashboard
WHERE "Status" = 'Enrolled' AND "Risk_level" = 'Tinggi'
ORDER BY "Dropout_probability" DESC
LIMIT 20;
