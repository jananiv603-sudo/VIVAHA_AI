
from database.db_connection import get_connection


def create_tables():

    connection = get_connection()
    cursor = connection.cursor()

    try:

        # =====================================
        # 1. PROFILES TABLE
        # =====================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS profiles (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                candidate_id TEXT UNIQUE,

                full_name TEXT NOT NULL,

                gender TEXT NOT NULL
                    CHECK(gender IN ('Male', 'Female')),

                date_of_birth TEXT,
                age INTEGER,

                height_cm REAL,

                education TEXT,
                education_field TEXT,

                occupation TEXT,
                annual_salary REAL,

                city TEXT,
                state TEXT,
                country TEXT,

                religion TEXT,
                community TEXT,
                mother_tongue TEXT,

                family_type TEXT,
                family_values TEXT,

                food_habit TEXT,
                smoking_habit TEXT,
                drinking_habit TEXT,

                hobbies TEXT,
                personality TEXT,

                career_goals TEXT,
                relationship_expectations TEXT,

                children_preference TEXT,
                relocation_preference TEXT,

                marital_status TEXT DEFAULT 'Never Married',

                profile_status TEXT DEFAULT 'Active'
                    CHECK(profile_status IN (
                        'Active',
                        'Inactive',
                        'Married',
                        'Blocked'
                    )),

                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # =====================================
        # 2. PARTNER PREFERENCES TABLE
        # =====================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS partner_preferences (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                profile_id INTEGER NOT NULL UNIQUE,

                min_age INTEGER,
                max_age INTEGER,

                min_height_cm REAL,
                max_height_cm REAL,

                preferred_education TEXT,
                preferred_occupation TEXT,

                min_salary REAL,
                max_salary REAL,

                preferred_city TEXT,
                preferred_state TEXT,
                preferred_country TEXT,

                preferred_religion TEXT,
                preferred_community TEXT,
                preferred_mother_tongue TEXT,

                preferred_food_habit TEXT,

                smoking_preference TEXT,
                drinking_preference TEXT,

                preferred_family_type TEXT,

                children_preference TEXT,
                relocation_preference TEXT,

                preferred_personality TEXT,
                preferred_hobbies TEXT,

                other_expectations TEXT,

                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY(profile_id)
                    REFERENCES profiles(id)
                    ON DELETE CASCADE
            )
        """)

        # =====================================
        # 3. HOROSCOPE DETAILS TABLE
        # =====================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS horoscope_details (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                profile_id INTEGER NOT NULL UNIQUE,

                birth_date TEXT,
                birth_time TEXT,
                birth_place TEXT,

                birth_latitude REAL,
                birth_longitude REAL,
                birth_timezone TEXT,

                rasi TEXT,
                nakshatra TEXT,
                pada INTEGER,

                lagnam TEXT,

                sevvai_dosham TEXT,

                rahu_position TEXT,
                ketu_position TEXT,

                guru_position TEXT,
                shani_position TEXT,

                dasa_period TEXT,
                dasa_sandhi TEXT,

                horoscope_notes TEXT,

                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY(profile_id)
                    REFERENCES profiles(id)
                    ON DELETE CASCADE
            )
        """)

        # =====================================
        # 4. MATCH HISTORY TABLE
        # =====================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS match_history (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                boy_profile_id INTEGER NOT NULL,
                girl_profile_id INTEGER NOT NULL,

                personal_score REAL,
                horoscope_score REAL,
                ai_score REAL,

                overall_score REAL,

                personal_details TEXT,
                horoscope_details TEXT,
                ai_details TEXT,

                overall_explanation TEXT,

                matching_status TEXT DEFAULT 'Completed',

                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY(boy_profile_id)
                    REFERENCES profiles(id)
                    ON DELETE CASCADE,

                FOREIGN KEY(girl_profile_id)
                    REFERENCES profiles(id)
                    ON DELETE CASCADE
            )
        """)

        # =====================================
        # 5. PROFILE BLOCKS TABLE
        # =====================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS profile_blocks (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                blocker_profile_id INTEGER NOT NULL,
                blocked_profile_id INTEGER NOT NULL,

                reason TEXT,

                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                UNIQUE(blocker_profile_id, blocked_profile_id),

                CHECK(blocker_profile_id != blocked_profile_id),

                FOREIGN KEY(blocker_profile_id)
                    REFERENCES profiles(id)
                    ON DELETE CASCADE,

                FOREIGN KEY(blocked_profile_id)
                    REFERENCES profiles(id)
                    ON DELETE CASCADE
            )
        """)

        # =====================================
        # CREATE INDEXES
        # =====================================

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_profiles_gender
            ON profiles(gender)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_profiles_status
            ON profiles(profile_status)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_match_boy
            ON match_history(boy_profile_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_match_girl
            ON match_history(girl_profile_id)
        """)

        connection.commit()

        print("=" * 50)
        print("VIVAHA AI DATABASE CREATED SUCCESSFULLY")
        print("=" * 50)

        tables = cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """).fetchall()

        print("\nDatabase tables:")

        for table in tables:
            print(" -", table["name"])

        print("\nTotal tables:", len(tables))
        print("Database setup completed!")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    create_tables()
