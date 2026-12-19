
from datetime import date
from database.db_connection import get_connection


def get_all_candidates(search="", gender="All", status="All"):

    connection = get_connection()

    try:
        query = """
            SELECT *
            FROM profiles
            WHERE 1=1
        """

        parameters = []

        if search.strip():
            query += """
                AND (
                    candidate_id LIKE ?
                    OR full_name LIKE ?
                    OR city LIKE ?
                )
            """

            keyword = f"%{search.strip()}%"
            parameters.extend([keyword, keyword, keyword])

        if gender in ("Male", "Female"):
            query += " AND gender = ?"
            parameters.append(gender)

        if status in ("Active", "Inactive", "Married", "Blocked"):
            query += " AND profile_status = ?"
            parameters.append(status)

        query += " ORDER BY id DESC"

        rows = connection.execute(
            query, parameters
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_candidate(candidate_id):

    connection = get_connection()

    try:
        candidate = connection.execute(
            """
            SELECT *
            FROM profiles
            WHERE candidate_id = ?
            """,
            (candidate_id,)
        ).fetchone()

        if not candidate:
            return None

        result = dict(candidate)

        preferences = connection.execute(
            """
            SELECT *
            FROM partner_preferences
            WHERE profile_id = ?
            """,
            (result["id"],)
        ).fetchone()

        horoscope = connection.execute(
            """
            SELECT *
            FROM horoscope_details
            WHERE profile_id = ?
            """,
            (result["id"],)
        ).fetchone()

        result["preferences"] = (
            dict(preferences) if preferences else {}
        )

        result["horoscope"] = (
            dict(horoscope) if horoscope else {}
        )

        return result

    finally:
        connection.close()


def update_candidate(candidate_id, form):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("BEGIN IMMEDIATE")

        candidate = cursor.execute(
            """
            SELECT id
            FROM profiles
            WHERE candidate_id = ?
            """,
            (candidate_id,)
        ).fetchone()

        if not candidate:
            raise ValueError("Candidate not found.")

        profile_id = candidate["id"]

        full_name = form.get("full_name", "").strip()
        dob = form.get("date_of_birth", "").strip()

        if not full_name or not dob:
            raise ValueError("Name and date of birth are required.")

        try:
            birth_date = date.fromisoformat(dob)
        except ValueError:
            raise ValueError("Enter a valid date of birth.")

        today = date.today()

        age = (
            today.year - birth_date.year
            - ((today.month, today.day) <
               (birth_date.month, birth_date.day))
        )

        if age < 18 or age > 100:
            raise ValueError("Candidate age must be between 18 and 100.")

        def number(field):
            value = form.get(field, "").strip()

            if not value:
                return None

            try:
                return float(value)
            except ValueError:
                raise ValueError(f"Invalid number in {field}.")

        height = number("height_cm")
        salary = number("annual_salary")

        if height is not None and not 100 <= height <= 250:
            raise ValueError("Height must be between 100 and 250 cm.")

        if salary is not None and salary < 0:
            raise ValueError("Salary cannot be negative.")

        # Update personal profile
        cursor.execute(
            """
            UPDATE profiles SET
                full_name = ?,
                date_of_birth = ?,
                age = ?,
                height_cm = ?,
                education = ?,
                education_field = ?,
                occupation = ?,
                annual_salary = ?,
                city = ?,
                state = ?,
                country = ?,
                religion = ?,
                community = ?,
                mother_tongue = ?,
                family_type = ?,
                family_values = ?,
                food_habit = ?,
                smoking_habit = ?,
                drinking_habit = ?,
                hobbies = ?,
                personality = ?,
                career_goals = ?,
                relationship_expectations = ?,
                children_preference = ?,
                relocation_preference = ?,
                marital_status = ?,
                profile_status = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                full_name,
                dob,
                age,
                height,
                form.get("education", "").strip(),
                form.get("education_field", "").strip(),
                form.get("occupation", "").strip(),
                salary,
                form.get("city", "").strip(),
                form.get("state", "").strip(),
                form.get("country", "").strip(),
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
                form.get("marital_status", "").strip(),
                form.get("profile_status", "Active").strip(),
                profile_id
            )
        )

        # Update preferences
        min_age = form.get("min_age") or None
        max_age = form.get("max_age") or None

        if min_age and max_age and int(min_age) > int(max_age):
            raise ValueError("Maximum preferred age must be greater than minimum age.")

        cursor.execute(
            """
            INSERT INTO partner_preferences (
                profile_id, min_age, max_age,
                min_height_cm, max_height_cm,
                preferred_education, preferred_occupation,
                min_salary, max_salary,
                preferred_city, preferred_state,
                preferred_country, preferred_religion,
                preferred_community, preferred_mother_tongue,
                preferred_food_habit, smoking_preference,
                drinking_preference, preferred_family_type,
                children_preference, relocation_preference,
                preferred_personality, preferred_hobbies,
                other_expectations
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(profile_id) DO UPDATE SET
                min_age = excluded.min_age,
                max_age = excluded.max_age,
                min_height_cm = excluded.min_height_cm,
                max_height_cm = excluded.max_height_cm,
                preferred_education = excluded.preferred_education,
                preferred_occupation = excluded.preferred_occupation,
                min_salary = excluded.min_salary,
                max_salary = excluded.max_salary,
                preferred_city = excluded.preferred_city,
                preferred_state = excluded.preferred_state,
                preferred_country = excluded.preferred_country,
                preferred_religion = excluded.preferred_religion,
                preferred_community = excluded.preferred_community,
                preferred_mother_tongue = excluded.preferred_mother_tongue,
                preferred_food_habit = excluded.preferred_food_habit,
                smoking_preference = excluded.smoking_preference,
                drinking_preference = excluded.drinking_preference,
                preferred_family_type = excluded.preferred_family_type,
                children_preference = excluded.children_preference,
                relocation_preference = excluded.relocation_preference,
                preferred_personality = excluded.preferred_personality,
                preferred_hobbies = excluded.preferred_hobbies,
                other_expectations = excluded.other_expectations,
                updated_at = CURRENT_TIMESTAMP
            """,
            (
                profile_id,
                int(min_age) if min_age else None,
                int(max_age) if max_age else None,
                number("min_height_cm"),
                number("max_height_cm"),
                form.get("preferred_education", "Any").strip(),
                form.get("preferred_occupation", "Any").strip(),
                number("min_salary"),
                number("max_salary"),
                form.get("preferred_city", "Any").strip(),
                form.get("preferred_state", "Any").strip(),
                form.get("preferred_country", "Any").strip(),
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

        # Update horoscope
        pada_value = form.get("pada", "").strip()

        if pada_value:
            pada = int(pada_value)

            if pada not in (1, 2, 3, 4):
                raise ValueError("Pada must be between 1 and 4.")
        else:
            pada = None

        cursor.execute(
            """
            INSERT INTO horoscope_details (
                profile_id, birth_date, birth_time,
                birth_place, birth_timezone, rasi,
                nakshatra, pada, lagnam,
                sevvai_dosham, horoscope_notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(profile_id) DO UPDATE SET
                birth_date = excluded.birth_date,
                birth_time = excluded.birth_time,
                birth_place = excluded.birth_place,
                birth_timezone = excluded.birth_timezone,
                rasi = excluded.rasi,
                nakshatra = excluded.nakshatra,
                pada = excluded.pada,
                lagnam = excluded.lagnam,
                sevvai_dosham = excluded.sevvai_dosham,
                horoscope_notes = excluded.horoscope_notes,
                updated_at = CURRENT_TIMESTAMP
            """,
            (
                profile_id,
                dob,
                form.get("birth_time", "").strip(),
                form.get("birth_place", "").strip(),
                form.get("birth_timezone", "Asia/Kolkata").strip(),
                form.get("rasi", "").strip(),
                form.get("nakshatra", "").strip(),
                pada,
                form.get("lagnam", "").strip(),
                form.get("sevvai_dosham", "Not Assessed").strip(),
                form.get("horoscope_notes", "").strip()
            )
        )

        connection.commit()

        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def delete_candidate(candidate_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("BEGIN IMMEDIATE")

        cursor.execute(
            """
            DELETE FROM profiles
            WHERE candidate_id = ?
            """,
            (candidate_id,)
        )

        deleted = cursor.rowcount > 0

        connection.commit()

        return deleted

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
