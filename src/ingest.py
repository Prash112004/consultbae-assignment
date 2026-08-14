import json

from src.database import SessionLocal
from src.models import Person, SourceRecord
from src.prepare_data import (
    clean_naukri,
    clean_gig_workers,
    clean_cbnexus,
)
from src.matching import match_person


def add_person(
    session,
    row,
    source,
    source_record_id,
):
    """
    Add one source record to the database.

    If the person already exists, attach the source
    record to the existing person.

    If no match exists, create a new person.

    If the match is ambiguous, create a new record
    but mark the source record as ambiguous so the
    decision is visible and auditable.
    """

    name = row.get("name")
    email = row.get("email")
    phone = row.get("phone")
    city = row.get("city")
    skills = row.get("skills")

    # -------------------------------------------------
    # Get existing people
    # -------------------------------------------------

    existing_people = session.query(Person).all()

    # -------------------------------------------------
    # Try to match this record
    # -------------------------------------------------

    person, match_method, confidence = match_person(
        name=name,
        email=email,
        phone=phone,
        city=city,
        existing_people=existing_people,
    )

    # -------------------------------------------------
    # No existing match
    # -------------------------------------------------

    if person is None:

        person = Person(
            name=name,
            normalized_name=row.get("name_normalized"),
            email=email,
            phone=phone,
            city=city,
            skills=skills,
        )

        session.add(person)

        # Flush gives us the database ID before commit.
        session.flush()

        if match_method == "new_record":
            match_status = "new"
            confidence = 1.0

        else:
            # For example:
            # ambiguous_email
            # ambiguous_phone
            # ambiguous_name_city
            match_status = "ambiguous"

    # -------------------------------------------------
    # Existing person found
    # -------------------------------------------------

    else:

        match_status = "matched"

        # Enrich missing information without
        # overwriting existing trusted values.

        if not person.email and email:
            person.email = email

        if not person.phone and phone:
            person.phone = phone

        if not person.city and city:
            person.city = city

        if not person.skills and skills:
            person.skills = skills

    # -------------------------------------------------
    # Preserve original source data
    # -------------------------------------------------

    raw_data = {}

    for key, value in row.items():

        if value is None:
            continue

        # Skip pandas NaN values.
        try:
            if str(value) == "nan":
                continue
        except Exception:
            pass

        raw_data[key] = str(value)

    # -------------------------------------------------
    # Create source record
    # -------------------------------------------------

    source_record = SourceRecord(
        person_id=person.id,
        source=source,
        source_record_id=str(source_record_id),

        raw_name=str(row.get("name_raw", "")),
        raw_email=str(row.get("email_raw", "")),
        raw_phone=str(row.get("phone_raw", "")),
        raw_city=str(row.get("city_raw", "")),

        raw_data=json.dumps(raw_data),

        match_method=match_method,
        match_confidence=confidence,
        match_status=match_status,
    )

    session.add(source_record)


def run_pipeline():

    print("=" * 60)
    print("CONSULTBAE DATA INGESTION PIPELINE")
    print("=" * 60)

    # -------------------------------------------------
    # 1. Extract + transform
    # -------------------------------------------------

    print("\nLoading source files...")

    naukri = clean_naukri()
    gig_workers = clean_gig_workers()
    cbnexus = clean_cbnexus()

    print(f"Naukri records: {len(naukri)}")
    print(f"Gig worker records: {len(gig_workers)}")
    print(f"CBNexus records: {len(cbnexus)}")

    # -------------------------------------------------
    # 2. Create database session
    # -------------------------------------------------

    session = SessionLocal()

    try:

        # -------------------------------------------------
        # 3. Process Naukri
        # -------------------------------------------------

        print("\nProcessing Naukri...")

        for index, row in naukri.iterrows():

            add_person(
                session=session,
                row=row,
                source="naukri",
                source_record_id=index + 1,
            )

        session.commit()

        # -------------------------------------------------
        # 4. Process Gig Workers
        # -------------------------------------------------

        print("Processing Gig Workers...")

        for index, row in gig_workers.iterrows():

            add_person(
                session=session,
                row=row,
                source="gig_workers",
                source_record_id=index + 1,
            )

        session.commit()

        # -------------------------------------------------
        # 5. Process CBNexus
        # -------------------------------------------------

        print("Processing CBNexus...")

        for index, row in cbnexus.iterrows():

            add_person(
                session=session,
                row=row,
                source="cbnexus",
                source_record_id=index + 1,
            )

        session.commit()

        # -------------------------------------------------
        # 6. Print final statistics
        # -------------------------------------------------

        people_count = session.query(Person).count()
        source_count = session.query(SourceRecord).count()

        matched_count = (
            session.query(SourceRecord)
            .filter(SourceRecord.match_status == "matched")
            .count()
        )

        new_count = (
            session.query(SourceRecord)
            .filter(SourceRecord.match_status == "new")
            .count()
        )

        ambiguous_count = (
            session.query(SourceRecord)
            .filter(SourceRecord.match_status == "ambiguous")
            .count()
        )

        print("\n" + "=" * 60)
        print("PIPELINE COMPLETE")
        print("=" * 60)

        print(f"Canonical people: {people_count}")
        print(f"Source records:   {source_count}")
        print(f"Matched records:  {matched_count}")
        print(f"New records:      {new_count}")
        print(f"Ambiguous:        {ambiguous_count}")

    except Exception:

        # If anything goes wrong, undo the
        # uncommitted database changes.
        session.rollback()
        raise

    finally:

        session.close()


if __name__ == "__main__":
    run_pipeline()

