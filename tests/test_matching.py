from src.matching import match_person
from src.models import Person


def test_exact_email_match():

    person = Person(
        id=1,
        name="Tanvi Gupta",
        normalized_name="tanvi gupta",
        email="tanvi@example.com",
        phone="9000000001",
        city="Pune",
    )

    result, method, confidence = match_person(
        name="different name",
        email="tanvi@example.com",
        phone=None,
        city="Pune",
        existing_people=[person],
    )

    assert result.id == 1
    assert method == "email"
    assert confidence == 1.0


def test_exact_phone_match():

    person = Person(
        id=1,
        name="Arjun Mehta",
        normalized_name="arjun mehta",
        email=None,
        phone="9000000131",
        city="Gurgaon",
    )

    result, method, confidence = match_person(
        name="Arjun Mehta",
        email=None,
        phone="9000000131",
        city="Gurgaon",
        existing_people=[person],
    )

    assert result.id == 1
    assert method == "phone"
    assert confidence == 1.0


def test_unique_name_city_match():

    person = Person(
        id=1,
        name="Rahul Sharma",
        normalized_name="rahul sharma",
        email=None,
        phone=None,
        city="Pune",
    )

    result, method, confidence = match_person(
        name="rahul sharma",
        email=None,
        phone=None,
        city="Pune",
        existing_people=[person],
    )

    assert result.id == 1
    assert method == "name_city"
    assert confidence == 0.8


def test_ambiguous_name_city_is_not_merged():

    person1 = Person(
        id=1,
        name="Arjun Mehta",
        normalized_name="arjun mehta",
        city="Gurgaon",
    )

    person2 = Person(
        id=2,
        name="Arjun Mehta",
        normalized_name="arjun mehta",
        city="Gurgaon",
    )

    result, method, confidence = match_person(
        name="arjun mehta",
        email=None,
        phone=None,
        city="Gurgaon",
        existing_people=[person1, person2],
    )

    assert result is None
    assert method == "ambiguous_name_city"
    assert confidence == 0.0