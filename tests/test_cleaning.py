from src.cleaning import (
    normalize_name,
    normalize_email,
    normalize_phone,
    normalize_city,
    normalize_status,
)


def test_name():
    assert normalize_name("  Prashant Dabral  ") == "prashant dabral"


def test_email():
    assert normalize_email("  TEST@EXAMPLE.COM ") == "test@example.com"


def test_phone():
    assert normalize_phone("+91-9000000131") == "9000000131"


def test_city():
    assert normalize_city("gurugram") == "Gurgaon"


def test_status():
    assert normalize_status("ACTIVE") == "active"