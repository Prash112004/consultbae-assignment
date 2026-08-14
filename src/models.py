from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    create_engine,
)

from sqlalchemy.orm import declarative_base, relationship


Base = declarative_base()


class Person(Base):
    __tablename__ = "people"

    id = Column(Integer, primary_key=True)

    name = Column(String(255))
    normalized_name = Column(String(255))

    email = Column(String(255), index=True)
    phone = Column(String(50), index=True)

    city = Column(String(100))
    
    skills = Column(Text)

    skill_category = Column(String(100))

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    source_records = relationship(
        "SourceRecord",
        back_populates="person"
    )

    audio_submissions = relationship(
        "AudioSubmission",
        back_populates="person"
    )


class SourceRecord(Base):
    __tablename__ = "source_records"

    id = Column(Integer, primary_key=True)

    person_id = Column(
        Integer,
        ForeignKey("people.id"),
        nullable=False
    )

    source = Column(String(100), nullable=False)

    source_record_id = Column(String(100))

    raw_name = Column(Text)
    raw_email = Column(Text)
    raw_phone = Column(Text)
    raw_city = Column(Text)
    raw_data = Column(Text)

    match_method = Column(String(100))
    match_confidence = Column(Float)
    match_status = Column(String(50))

    person = relationship(
        "Person",
        back_populates="source_records"
    )


class AudioSubmission(Base):
    __tablename__ = "audio_submissions"

    id = Column(Integer, primary_key=True)

    person_id = Column(
        Integer,
        ForeignKey("people.id"),
        nullable=False
    )

    filename = Column(String(255))
    file_path = Column(Text)

    duration_seconds = Column(Float)
    sample_rate_khz = Column(Float)
    bitrate_kbps = Column(Float)
    loudness_db = Column(Float)
    quality_score = Column(Float)

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    person = relationship(
        "Person",
        back_populates="audio_submissions"
    )