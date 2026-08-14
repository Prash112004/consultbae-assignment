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
    3. Same normalized name + city
    4. No match

    Name alone is never enough for automatic merging.
    """

    # --------------------------------
    # 1. Email
    # --------------------------------

    if email:

        for person in existing_people:

            if (
                person.email
                and person.email == email
            ):
                return person, "email", 1.0


    # --------------------------------
    # 2. Phone
    # --------------------------------

    if phone:

        for person in existing_people:

            if (
                person.phone
                and person.phone == phone
            ):
                return person, "phone", 1.0


    # --------------------------------
    # 3. Name + city
    # --------------------------------

    if name and city:

        for person in existing_people:

            same_name = (
                person.normalized_name
                and person.normalized_name == name
            )

            same_city = (
                person.city
                and person.city == city
            )

            if same_name and same_city:
                return person, "name_city", 0.8


    # --------------------------------
    # 4. No match
    # --------------------------------

    return None, None, 0.0