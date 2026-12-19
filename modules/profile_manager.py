
from datetime import date
from database.db_connection import get_connection


def calculate_age(date_of_birth):
    dob = date.fromisoformat(date_of_birth)
    today = date.today()

    return (
        today.year - dob.year
        - ((today.month, today.day) < (dob.month, dob.day))
    )


def generate_candidate_id(cursor, gender):
    prefix = "B" if gender == "Male" else "G"

    rows = cursor.execute(
        """
        SELECT candidate_id
        FROM profiles
        WHERE candidate_id LIKE ?
        """,
        (prefix + "%",)
    ).fetchall()

    existing_numbers = []

    for row in rows:
        candidate_id = row["candidate_id"]

        try:
            number = int(candidate_id[1:])
            existing_numbers.append(number)
        except (ValueError, TypeError):
            continue

    next_number = max(existing_numbers, default=0) + 1

    return f"{prefix}{next_number:03d}"


def optional_number(value):
    if value is None or str(value).strip() == "":
        return None

    return float(value)


def register_candidate(form):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Validate required information
        full_name = form.get("full_name", "").strip()
        gender = form.get("gender", "").strip()
        dob = form.get("date_of_birth", "").strip()

        if not full_name:
            raise ValueError("Full name is required.")

        if gender not in ("Male", "Female"):
            raise ValueError("Please select a valid gender.")

        if not dob:
            raise ValueError("Date of birth is required.")

        try:
            age = calculate_age(dob)
        except ValueError:
            raise ValueError("Please enter a valid date of birth.")

        if age < 18:
            raise ValueError("Candidate must be at least 18 years old.")

        if age > 100:
            raise ValueError("Please check the date of birth.")

        # Validate optional numeric fields
        height = optional_number(form.get("height_cm"))
        salary = optional_number(form.get("annual_salary"))

        if height is not None and not 100 <= height <= 250:
            raise ValueError("Height must be between 100 and 250 cm.")

        if salary is not None and salary < 0:
            raise ValueError("Salary cannot be negative.")

        min_age = form.get("min_age") or None
        max_age = form.get("max_age") or None

        if min_age and max_age:
            if int(min_age) > int(max_age):
                raise ValueError("Maximum preferred age must be greater than minimum age.")

        # Keep ID generation and insertion in one transaction
        cursor.execute("BEGIN IMMEDIATE")

        candidate_id = generate_candidate_id(cursor, gender)

        # ---------------------------------------
        # 1. INSERT PERSONAL PROFILE
        # ---------------------------------------

        cursor.execute(
            """
            INSERT INTO profiles (
                candidate_id,
                full_name,
                gender,
                date_of_birth,
                age,
                height_cm,
                education,
                education_field,
                occupation,
                annual_salary,
                city,
                state,
                country,
                religion,
                community,
                mother_tongue,
                family_type,
                family_values,
                food_habit,
                smoking_habit,
                drinking_habit,
                hobbies,
                personality,
                career_goals,
                relationship_expectations,
                children_preference,
                relocation_preference,
                marital_status,
                profile_status
            )
            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?, ?, 'Active'
            )
            """,
            (
                candidate_id,
                full_name,
                gender,
                dob,
                age,
                height,
                form.get("education", "").strip(),
                form.get("education_field", "").strip(),
                form.get("occupation", "").strip(),
                salary,
                form.get("city", "").strip(),
                form.get("state", "").strip(),
                form.get("country", "India").strip(),
                form.get("religion", "").strip(),
                form.get("community", "").strip(),
                form.get("mother_tongue", "").strip(),
                form.get("family_type", "").strip(),
                form.get("family_values", "").strip(),
                form.get("food_habit", "").strip(),
                form.get("smoking_habit", "").strip(),
                form.get("drinking_habit", "").strip(),
                form.get("hobbies", "").strip(),
                form.get("personality", "").strip(),
                form.get("career_goals", "").strip(),
                form.get("relationship_expectations", "").strip(),
                form.get("children_preference", "").strip(),
                form.get("relocation_preference", "").strip(),
                form.get("marital_status", "Never Married").strip()
            )
        )

        profile_id = cursor.lastrowid

        # ---------------------------------------
        # 2. INSERT PARTNER PREFERENCES
        # ---------------------------------------

        cursor.execute(
            """
            INSERT INTO partner_preferences (
                profile_id,
                min_age,
                max_age,
                min_height_cm,
                max_height_cm,
                preferred_education,
                preferred_occupation,
                min_salary,
                max_salary,
                preferred_city,
                preferred_state,
                preferred_country,
                preferred_religion,
                preferred_community,
                preferred_mother_tongue,
                preferred_food_habit,
                smoking_preference,
                drinking_preference,
                preferred_family_type,
                children_preference,
                relocation_preference,
                preferred_personality,
                preferred_hobbies,
                other_expectations
            )
            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?
            )
            """,
            (
                profile_id,
                int(min_age) if min_age else None,
                int(max_age) if max_age else None,
                optional_number(form.get("min_height_cm")),
                optional_number(form.get("max_height_cm")),
                form.get("preferred_education", "Any").strip(),
                form.get("preferred_occupation", "Any").strip(),
                optional_number(form.get("min_salary")),
                optional_number(form.get("max_salary")),
                form.get("preferred_city", "Any").strip(),
                form.get("preferred_state", "Any").strip(),
                form.get("preferred_country", "India").strip(),
                form.get("preferred_religion", "Any").strip(),
                form.get("preferred_community", "Any").strip(),
                form.get("preferred_mother_tongue", "Any").strip(),
                form.get("preferred_food_habit", "Any").strip(),
                form.get("smoking_preference", "No preference").strip(),
                form.get("drinking_preference", "No preference").strip(),
                form.get("preferred_family_type", "Any").strip(),
                form.get("preferred_children", "Any").strip(),
                form.get("preferred_relocation", "Any").strip(),
                form.get("preferred_personality", "Any").strip(),
                form.get("preferred_hobbies", "Any").strip(),
                form.get("other_expectations", "").strip()
            )
        )

        # ---------------------------------------
        # 3. INSERT HOROSCOPE DETAILS
        # ---------------------------------------

        cursor.execute(
            """
            INSERT INTO horoscope_details (
                profile_id,
                birth_date,
                birth_time,
                birth_place,
                birth_timezone,
                rasi,
                nakshatra,
                pada,
                lagnam,
                sevvai_dosham,
                horoscope_notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                profile_id,
                dob,
                form.get("birth_time", "").strip(),
                form.get("birth_place", "").strip(),
                form.get("birth_timezone", "Asia/Kolkata").strip(),
                form.get("rasi", "").strip(),
                form.get("nakshatra", "").strip(),
                int(form["pada"]) if form.get("pada") else None,
                form.get("lagnam", "").strip(),
                form.get("sevvai_dosham", "Not Assessed").strip(),
                form.get("horoscope_notes", "").strip()
            )
        )

        connection.commit()

        return {
            "success": True,
            "candidate_id": candidate_id,
            "profile_id": profile_id,
            "full_name": full_name
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
