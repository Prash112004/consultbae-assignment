from src.database import engine
from src.models import Base


def test_database_tables():

    Base.metadata.create_all(engine)

    table_names = Base.metadata.tables.keys()

    assert "people" in table_names
    assert "source_records" in table_names
    assert "audio_submissions" in table_names