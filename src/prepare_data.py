import pandas as pd
from pathlib import Path

from src.cleaning import (
    clean_text,
    normalize_name,
    normalize_email,
    normalize_phone,
    normalize_city,
    normalize_status,
)


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def clean_naukri():
    file_path = DATA_DIR / "source1_naukri_applicants.csv"

    df = pd.read_csv(file_path)

    df = df.rename(
        columns={
            "Full Name": "name",
            "Email": "email",
            "Phone": "phone",
            "City": "city",
            "Experience (Years)": "experience_years",
            "Current CTC": "current_ctc",
            "Applied Date": "applied_date",
            "Skills": "skills",
        }
    )

    df["name_raw"] = df["name"]
    df["email_raw"] = df["email"]
    df["phone_raw"] = df["phone"]
    df["city_raw"] = df["city"]

    df["name_normalized"] = df["name"].apply(normalize_name)
    df["email"] = df["email"].apply(normalize_email)
    df["phone"] = df["phone"].apply(normalize_phone)
    df["city"] = df["city"].apply(normalize_city)

    df["source"] = "naukri"

    return df


def clean_gig_workers():
    file_path = DATA_DIR / "source2_gig_workers.csv"

    df = pd.read_csv(file_path)

    df = df.rename(
        columns={
            "email_id": "email",
            "worker_name": "name",
            "rate": "rate",
            "location": "city",
            "status": "status",
            "skill_tags": "skills",
        }
    )

    # Remove completely empty rows
    df = df.dropna(how="all")

    df["name_raw"] = df["name"]
    df["email_raw"] = df["email"]
    df["city_raw"] = df["city"]

    df["name_normalized"] = df["name"].apply(normalize_name)
    df["email"] = df["email"].apply(normalize_email)
    df["city"] = df["city"].apply(normalize_city)
    df["status"] = df["status"].apply(normalize_status)

    df["source"] = "gig_workers"

    return df


def clean_cbnexus():
    file_path = DATA_DIR / "source3_cbnexus_contacts.csv"

    df = pd.read_csv(file_path)

    df = df.rename(
        columns={
            "Name": "name",
            "Phone Number": "phone",
            "City": "city",
            "Verified": "verified",
            "Projects Completed": "projects_completed",
        }
    )

    # Remove accidental repeated header rows
    df = df[
        df["name"].astype(str).str.lower() != "name"
    ]

    df["name_raw"] = df["name"]
    df["phone_raw"] = df["phone"]
    df["city_raw"] = df["city"]

    df["name_normalized"] = df["name"].apply(normalize_name)
    df["phone"] = df["phone"].apply(normalize_phone)
    df["city"] = df["city"].apply(normalize_city)

    df["source"] = "cbnexus"

    return df


if __name__ == "__main__":

    naukri = clean_naukri()
    gig_workers = clean_gig_workers()
    cbnexus = clean_cbnexus()

    print("Naukri rows:", len(naukri))
    print("Gig worker rows:", len(gig_workers))
    print("CBNexus rows:", len(cbnexus))

    print("\nNaukri sample:")
    print(
        naukri[
            [
                "name",
                "email",
                "phone",
                "city",
                "name_normalized",
            ]
        ].head()
    )

    print("\nGig Worker sample:")
    print(
        gig_workers[
            [
                "name",
                "email",
                "city",
                "status",
            ]
        ].head()
    )

    print("\nCBNexus sample:")
    print(
        cbnexus[
            [
                "name",
                "phone",
                "city",
            ]
        ].head()
    )