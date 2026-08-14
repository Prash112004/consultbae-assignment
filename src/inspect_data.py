import pandas as pd
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


files = {
    "Naukri": DATA_DIR / "source1_naukri_applicants.csv",
    "Gig Workers": DATA_DIR / "source2_gig_workers.csv",
    "CBNexus": DATA_DIR / "source3_cbnexus_contacts.csv",
}


for source_name, file_path in files.items():

    print("\n" + "=" * 60)
    print(source_name)
    print("=" * 60)

    df = pd.read_csv(file_path)

    print(f"Rows: {len(df)}")
    print(f"Columns: {len(df.columns)}")

    print("\nColumns:")
    print(df.columns.tolist())

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate rows:")
    print(df.duplicated().sum())

    print("\nFirst 5 rows:")
    print(df.head().to_string(index=False))