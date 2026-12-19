
from datetime import date
from database.db_connection import get_connection


# =====================================================
# VIVAHA AI - INITIAL DEMONSTRATION PROFILES
# 15 BOYS + 15 GIRLS
# =====================================================

CITIES = [
    "Chennai", "Coimbatore", "Madurai", "Trichy",
    "Salem", "Erode", "Tirunelveli", "Vellore",
    "Thanjavur", "Tiruppur", "Dindigul", "Kanchipuram",
    "Hosur", "Karur", "Nagercoil"
]

EDUCATIONS = [
    "B.E.", "B.Tech", "M.B.A.", "M.C.A.", "M.Sc.",
    "M.Com", "B.Com", "M.E.", "M.A.", "B.Sc.",
    "B.B.A.", "M.Tech", "M.S.", "B.Arch", "M.Pharm"
]

EDUCATION_FIELDS = [
    "Computer Science", "Information Technology",
    "Mechanical Engineering", "Finance", "Commerce",
    "Human Resources", "Data Science", "Electronics",
    "Business Administration", "Mathematics",
    "Civil Engineering", "Marketing", "Biotechnology",
    "Architecture", "Pharmacy"
]

OCCUPATIONS = [
    "Software Engineer", "Data Analyst", "Business Analyst",
    "Accountant", "Teacher", "Doctor", "Bank Employee",
    "Mechanical Engineer", "Project Manager", "Designer",
    "Civil Engineer", "HR Executive", "Research Associate",
    "Marketing Executive", "Entrepreneur"
]

HOBBIES = [
    "Reading, Music", "Cricket, Travelling",
    "Cooking, Gardening", "Photography, Music",
    "Yoga, Reading", "Badminton, Travelling",
    "Movies, Music", "Drawing, Painting",
    "Fitness, Sports", "Reading, Cooking",
    "Dance, Music", "Cycling, Photography",
    "Gardening, Travelling", "Chess, Reading",
    "Swimming, Fitness"
]

PERSONALITIES = [
    "Friendly", "Calm", "Ambitious", "Creative",
    "Introvert", "Extrovert", "Practical",
    "Optimistic", "Responsible", "Adaptable",
    "Thoughtful", "Confident", "Patient",
    "Social", "Independent"
]

RASI_LIST = [
    "Mesham", "Rishabam", "Mithunam", "Kadagam",
    "Simmam", "Kanni", "Thulam", "Viruchigam",
    "Dhanusu", "Magaram", "Kumbam", "Meenam"
]

NAKSHATRA_LIST = [
    "Ashwini", "Bharani", "Krittika", "Rohini",
    "Mrigashirsha", "Arudra", "Punarvasu", "Pushya",
    "Ashlesha", "Magha", "Purva Phalguni",
    "Uttara Phalguni", "Hasta", "Chitra",
    "Swati"
]

LAGNAM_LIST = [
    "Mesham", "Rishabam", "Mithunam", "Kadagam",
    "Simmam", "Kanni", "Thulam", "Viruchigam",
    "Dhanusu", "Magaram", "Kumbam", "Meenam"
]


def calculate_age(birth_date):
    today = date.today()

    return (
        today.year - birth_date.year
        - ((today.month, today.day) <
           (birth_date.month, birth_date.day))
    )


def build_candidate(gender, index):

    if gender == "Male":
        candidate_id = f"B{index + 1:03d}"
        name = f"Demo Boy {index + 1:02d}"
    else:
        candidate_id = f"G{index + 1:03d}"
        name = f"Demo Girl {index + 1:02d}"

    # Synthetic demonstration birth dates
    birth_year = 1992 + (index % 9)
    birth_month = (index % 12) + 1
    birth_day = 10 + (index % 15)

    dob = date(birth_year, birth_month, birth_day)

    city = CITIES[index]

    return {
        "candidate_id": candidate_id,
        "full_name": name,
        "gender": gender,
        "date_of_birth": dob.isoformat(),
        "age": calculate_age(dob),
        "height_cm": 160 + (index * 2),
        "education": EDUCATIONS[index],
        "education_field": EDUCATION_FIELDS[index],
        "occupation": OCCUPATIONS[index],
        "annual_salary": 300000 + (index * 100000),
        "city": city,
        "state": "Tamil Nadu",
        "country": "India",
        "religion": "Not specified",
        "community": "Not specified",
        "mother_tongue": "Tamil",
        "family_type": "Nuclear" if index % 2 == 0 else "Joint",
        "family_values": "Traditional and modern",
        "food_habit": "Vegetarian" if index % 2 == 0 else "Non-Vegetarian",
        "smoking_habit": "No",
        "drinking_habit": "No",
        "hobbies": HOBBIES[index],
        "personality": PERSONALITIES[index],
        "career_goals": "Professional growth and family balance",
        "relationship_expectations": "Mutual respect and understanding",
        "children_preference": "Wants children",
        "relocation_preference": "Open to relocation",
        "marital_status": "Never Married",
        "profile_status": "Active"
    }


def insert_profile(cursor, profile):

    columns = ", ".join(profile.keys())
    placeholders = ", ".join(["?"] * len(profile))

    cursor.execute(
        f"""
        INSERT OR IGNORE INTO profiles ({columns})
        VALUES ({placeholders})
        """,
        tuple(profile.values())
    )

    # Retrieve the database ID even if this profile
    # was already present.
    row = cursor.execute(
        """
        SELECT id
        FROM profiles
        WHERE candidate_id = ?
        """,
        (profile["candidate_id"],)
    ).fetchone()

    if row is None:
        raise RuntimeError(
            f"Could not retrieve {profile['candidate_id']}"
        )

    return row["id"]


def insert_preferences(cursor, profile_id, gender, index):

    if gender == "Male":
        min_age = 23
        max_age = 32
    else:
        min_age = 25
        max_age = 38

    cursor.execute(
        """
        INSERT OR IGNORE INTO partner_preferences (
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
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            profile_id,
            min_age,
            max_age,
            145,
            190,
            "Any",
            "Any",
            0,
            5000000,
            "Any",
            "Tamil Nadu",
            "India",
            "Any",
            "Any",
            "Tamil",
            "Any",
            "No preference",
            "No preference",
            "Any",
            "Wants children",
            "Open to relocation",
            "Any",
            "Any",
            "Demo preference - please replace with real preferences"
        )
    )


def insert_horoscope(cursor, profile_id, profile, index):

    cursor.execute(
        """
        INSERT OR IGNORE INTO horoscope_details (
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
            rahu_position,
            ketu_position,
            guru_position,
            shani_position,
            dasa_period,
            dasa_sandhi,
            horoscope_notes
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            profile_id,
            profile["date_of_birth"],
            "10:30:00",
            profile["city"] + ", Tamil Nadu, India",
            "Asia/Kolkata",
            RASI_LIST[index % len(RASI_LIST)],
            NAKSHATRA_LIST[index % len(NAKSHATRA_LIST)],
            (index % 4) + 1,
            LAGNAM_LIST[index % len(LAGNAM_LIST)],
            "Not Assessed",
            "Not calculated",
            "Not calculated",
            "Not calculated",
            "Not calculated",
            "Not calculated",
            "Not assessed",
            "SYNTHETIC DEMO DATA ONLY - NOT A REAL JATHAGAM"
        )
    )


def seed_profiles():

    connection = get_connection()
    cursor = connection.cursor()

    boys_added = 0
    girls_added = 0

    try:

        for gender in ["Male", "Female"]:

            for index in range(15):

                profile = build_candidate(gender, index)

                profile_id = insert_profile(cursor, profile)

                insert_preferences(
                    cursor,
                    profile_id,
                    gender,
                    index
                )

                insert_horoscope(
                    cursor,
                    profile_id,
                    profile,
                    index
                )

                if gender == "Male":
                    boys_added += 1
                else:
                    girls_added += 1

        connection.commit()

        print("=" * 50)
        print("VIVAHA AI DEMO PROFILES CREATED")
        print("=" * 50)

        print("Boys profiles checked:", boys_added)
        print("Girls profiles checked:", girls_added)

        total = cursor.execute(
            "SELECT COUNT(*) FROM profiles"
        ).fetchone()[0]

        print("Total profiles in database:", total)

        print("\nCandidate IDs:")

        for gender_prefix in ["B", "G"]:

            rows = cursor.execute(
                """
                SELECT candidate_id, full_name
                FROM profiles
                WHERE candidate_id LIKE ?
                ORDER BY candidate_id
                """,
                (gender_prefix + "%",)
            ).fetchall()

            for row in rows:
                print(
                    row["candidate_id"],
                    "-",
                    row["full_name"]
                )

        print("\nDemo profile setup completed!")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    seed_profiles()
