import re
import pandas as pd


def clean_text(value):
    """
    Basic text cleaning:
    - Convert missing values to None
    - Remove extra spaces
    - Convert to string
    """
    if pd.isna(value):
        return None

    value = str(value).strip()

    if not value:
        return None

    return value


def normalize_name(name):
    """
    Normalize a person's name for matching.
    """
    name = clean_text(name)

    if not name:
        return None

    name = name.lower()
    name = re.sub(r"\s+", " ", name)

    return name


def normalize_email(email):
    """
    Normalize email addresses.
    """
    email = clean_text(email)

    if not email:
        return None

    return email.lower()


def normalize_phone(phone):
    """
    Normalize Indian phone numbers into a consistent format.
    """

    phone = clean_text(phone)

    if not phone:
        return None

    # Keep digits only
    digits = re.sub(r"\D", "", phone)

    # Remove India's country code
    if digits.startswith("91") and len(digits) == 12:
        digits = digits[2:]

    # Remove leading zero
    if digits.startswith("0") and len(digits) == 11:
        digits = digits[1:]

    # Only accept normal 10-digit numbers
    if len(digits) == 10:
        return digits

    return None


def normalize_city(city):
    """
    Normalize common city variations.
    """

    city = clean_text(city)

    if not city:
        return None

    city = city.lower().strip()

    city_mapping = {
        "pune": "Pune",
        "gurgaon": "Gurgaon",
        "gurugram": "Gurgaon",
        "bengaluru": "Bengaluru",
        "bangalore": "Bengaluru",
        "mumbai": "Mumbai",
        "delhi": "Delhi",
        "new delhi": "Delhi",
        "hyderabad": "Hyderabad",
        "noida": "Noida",
        "kolkata": "Kolkata",
        "chennai": "Chennai",
        "jaipur": "Jaipur",
        "ahmedabad": "Ahmedabad",
    }

    return city_mapping.get(city, city.title())


def normalize_status(status):
    """
    Normalize worker status.
    """

    status = clean_text(status)

    if not status:
        return None

    return status.lower()