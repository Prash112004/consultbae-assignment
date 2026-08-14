from src.database import SessionLocal
from src.models import Person, SourceRecord


def check_database():

    session = SessionLocal()

    try:

        people = session.query(Person).all()
        source_records = session.query(SourceRecord).all()

        print("=" * 60)
        print("DATABASE SUMMARY")
        print("=" * 60)

        print(f"People:         {len(people)}")
        print(f"Source records: {len(source_records)}")

        print("\n" + "=" * 60)
        print("PEOPLE")
        print("=" * 60)

        for person in people:

            sources = [
                record.source
                for record in person.source_records
            ]

            print(
                f"{person.id:3} | "
                f"{person.name:25} | "
                f"{person.email or '-':35} | "
                f"{person.phone or '-':12} | "
                f"{', '.join(sources)}"
            )

    finally:

        session.close()


if __name__ == "__main__":
    check_database()