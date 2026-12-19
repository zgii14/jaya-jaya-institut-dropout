"""Mengunggah data dashboard ke database PostgreSQL di Supabase.

Pemakaian:
    python upload_ke_supabase.py "postgresql://USER:PASSWORD@HOST:5432/postgres"

Connection string diambil dari Supabase: tombol Connect > Session pooler.
Tabel yang dibuat atau diganti:
    student_dashboard  dari student_dashboard.csv
    faktor_dropout     dari faktor_dropout.csv
"""

import sys

import pandas as pd
from sqlalchemy import create_engine

TABEL = {
    "student_dashboard": "student_dashboard.csv",
    "faktor_dropout": "faktor_dropout.csv",
}


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)

    url = sys.argv[1]
    # SQLAlchemy versi baru memakai driver psycopg (v3) untuk "postgresql://".
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg2://", 1)
    engine = create_engine(url)

    for nama_tabel, path in TABEL.items():
        data = pd.read_csv(path)
        data.to_sql(nama_tabel, engine, if_exists="replace", index=False)
        print(f"{nama_tabel}: {len(data)} baris diunggah")


if __name__ == "__main__":
    main()
