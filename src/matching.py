def match_person(
    name,
    email,
    phone,
    city,
    existing_people
):
    """
    Match a source record against existing people.

    Matching priority:

    1. Exact normalized email
    2. Exact normalized phone
    3. Unique normalized name + city
    4. No match

    Name alone is never enough for automatic merging.
    """

    # -------------------------------------------------
    # 1. Exact email match
    # -------------------------------------------------

    if email:

        email_matches = [
            person
            for person in existing_people
            if person.email
            and person.email == email
        ]

        if len(email_matches) == 1:
            return email_matches[0], "email", 1.0

        if len(email_matches) > 1:
            return None, "ambiguous_email", 0.0

    # -------------------------------------------------
    # 2. Exact phone match
    # -------------------------------------------------

    if phone:

        phone_matches = [
            person
            for person in existing_people
            if person.phone
            and person.phone == phone
        ]

        if len(phone_matches) == 1:
            return phone_matches[0], "phone", 1.0

        if len(phone_matches) > 1:
            return None, "ambiguous_phone", 0.0

    # -------------------------------------------------
    # 3. Unique name + city match
    # -------------------------------------------------

    if name and city:

        name_city_matches = [
            person
            for person in existing_people
            if (
                person.normalized_name == name
                and person.city == city
            )
        ]

        # Only merge if there is exactly one candidate.
        if len(name_city_matches) == 1:
            return (
                name_city_matches[0],
                "name_city",
                0.8
            )

        # Multiple people with same name + city
        # means we cannot safely decide.
        if len(name_city_matches) > 1:
            return (
                None,
                "ambiguous_name_city",
                0.0
            )

    # -------------------------------------------------
    # 4. No match
    # -------------------------------------------------

    return None, "new_record", 0.0