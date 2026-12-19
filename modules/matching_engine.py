
import json
import re

from database.db_connection import get_connection
from config import (
    PERSONAL_WEIGHT,
    HOROSCOPE_WEIGHT,
    AI_WEIGHT
)


# --------------------------------------------------
# GENERAL HELPERS
# --------------------------------------------------

def clean(value):
    if value is None:
        return ""

    return str(value).strip().lower()


def is_available(value):
    return clean(value) not in (
        "",
        "any",
        "no preference",
        "not assessed",
        "none",
        "null"
    )


def similarity(value1, value2):
    """
    Compares two text values.
    Returns a score between 0 and 100.
    """

    first = clean(value1)
    second = clean(value2)

    if not first or not second:
        return None

    if first == second:
        return 100.0

    words1 = set(re.findall(r"\w+", first))
    words2 = set(re.findall(r"\w+", second))

    if not words1 or not words2:
        return 0.0

    common = len(words1.intersection(words2))
    total = len(words1.union(words2))

    return (common / total) * 100


def average(values, default=50.0):
    available = [
        value for value in values
        if value is not None
    ]

    if not available:
        return default

    return round(sum(available) / len(available), 2)


# --------------------------------------------------
# DATABASE PROFILE RETRIEVAL
# --------------------------------------------------

def get_profile_with_details(connection, candidate_id):

    profile = connection.execute(
        """
        SELECT *
        FROM profiles
        WHERE candidate_id = ?
        """,
        (candidate_id,)
    ).fetchone()

    if not profile:
        return None

    result = dict(profile)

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


def get_eligible_profiles(connection, gender):

    rows = connection.execute(
        """
        SELECT candidate_id
        FROM profiles
        WHERE gender = ?
          AND LOWER(COALESCE(profile_status, 'active'))
              NOT IN ('inactive', 'married', 'blocked')
        ORDER BY id
        """,
        (gender,)
    ).fetchall()

    return [
        row["candidate_id"]
        for row in rows
    ]


def are_profiles_blocked(connection, id1, id2):

    result = connection.execute(
        """
        SELECT id
        FROM profile_blocks
        WHERE
            (blocker_profile_id = ? AND blocked_profile_id = ?)
            OR
            (blocker_profile_id = ? AND blocked_profile_id = ?)
        LIMIT 1
        """,
        (id1, id2, id2, id1)
    ).fetchone()

    return result is not None


# --------------------------------------------------
# PARTNER PREFERENCE SCORING
# --------------------------------------------------

def check_preference(preferences, other_profile):

    scores = []

    # Numeric preferences
    numeric_fields = [
        ("min_age", "max_age", "age"),
        ("min_height_cm", "max_height_cm", "height_cm"),
        ("min_salary", "max_salary", "annual_salary")
    ]

    for minimum, maximum, profile_field in numeric_fields:

        low = preferences.get(minimum)
        high = preferences.get(maximum)
        actual = other_profile.get(profile_field)

        if low is None and high is None:
            continue

        if actual is None:
            continue

        actual = float(actual)

        if low is not None and actual < float(low):
            scores.append(0.0)

        elif high is not None and actual > float(high):
            scores.append(0.0)

        else:
            scores.append(100.0)

    # Text preferences
    text_fields = [
        ("preferred_education", "education"),
        ("preferred_occupation", "occupation"),
        ("preferred_city", "city"),
        ("preferred_state", "state"),
        ("preferred_country", "country"),
        ("preferred_religion", "religion"),
        ("preferred_community", "community"),
        ("preferred_mother_tongue", "mother_tongue"),
        ("preferred_food_habit", "food_habit"),
        ("smoking_preference", "smoking_habit"),
        ("drinking_preference", "drinking_habit"),
        ("preferred_family_type", "family_type"),
        ("children_preference", "children_preference"),
        ("relocation_preference", "relocation_preference"),
        ("preferred_personality", "personality")
    ]

    for preference_field, profile_field in text_fields:

        expected = preferences.get(preference_field)
        actual = other_profile.get(profile_field)

        if not is_available(expected):
            continue

        if not is_available(actual):
            continue

        scores.append(
            similarity(expected, actual)
        )

    return average(scores, default=None)


# --------------------------------------------------
# PERSONAL COMPATIBILITY – 40%
# --------------------------------------------------

def calculate_personal_score(profile1, profile2):

    preferences1 = profile1.get("preferences", {})
    preferences2 = profile2.get("preferences", {})

    # Both candidates' partner preferences are considered.
    first_score = check_preference(
        preferences1,
        profile2
    )

    second_score = check_preference(
        preferences2,
        profile1
    )

    mutual_preference_score = average(
        [first_score, second_score],
        default=50.0
    )

    # Shared lifestyle and interests
    lifestyle_fields = [
        "hobbies",
        "personality",
        "family_values",
        "food_habit",
        "family_type"
    ]

    lifestyle_scores = []

    for field in lifestyle_fields:

        result = similarity(
            profile1.get(field),
            profile2.get(field)
        )

        if result is not None:
            lifestyle_scores.append(result)

    lifestyle_score = average(
        lifestyle_scores,
        default=50.0
    )

    final_score = (
        mutual_preference_score * 0.70
        + lifestyle_score * 0.30
    )

    return round(final_score, 2), {
        "mutual_preference_score": mutual_preference_score,
        "lifestyle_score": lifestyle_score,
        "first_candidate_preference_score": first_score,
        "second_candidate_preference_score": second_score
    }


# --------------------------------------------------
# HOROSCOPE COMPATIBILITY – 30%
# --------------------------------------------------

def calculate_horoscope_score(profile1, profile2):

    horoscope1 = profile1.get("horoscope", {})
    horoscope2 = profile2.get("horoscope", {})

    # This is an indicative field-comparison model,
    # not a traditional horoscope porutham calculation.

    fields = [
        ("nakshatra", 35),
        ("rasi", 25),
        ("pada", 10),
        ("lagnam", 15),
        ("sevvai_dosham", 15)
    ]

    weighted_total = 0.0
    available_weight = 0.0
    comparisons = {}

    for field, weight in fields:

        value1 = horoscope1.get(field)
        value2 = horoscope2.get(field)

        if not is_available(value1):
            continue

        if not is_available(value2):
            continue

        score = similarity(value1, value2)

        if score is None:
            continue

        weighted_total += score * weight
        available_weight += weight

        comparisons[field] = {
            "boy_value": value1,
            "girl_value": value2,
            "score": round(score, 2)
        }

    # Do not invent a horoscope score if data is missing.
    if available_weight == 0:

        return None, {
            "status": "Insufficient horoscope information",
            "comparisons": {}
        }

    final_score = weighted_total / available_weight

    return round(final_score, 2), {
        "status": "Indicative comparison completed",
        "comparisons": comparisons
    }


# --------------------------------------------------
# AI-STYLE COMPATIBILITY – 30%
# --------------------------------------------------

def calculate_ai_score(profile1, profile2):

    fields = [
        "personality",
        "hobbies",
        "career_goals",
        "relationship_expectations",
        "family_values",
        "children_preference",
        "relocation_preference"
    ]

    scores = []
    explanations = {}

    for field in fields:

        result = similarity(
            profile1.get(field),
            profile2.get(field)
        )

        if result is not None:

            scores.append(result)

            explanations[field] = round(
                result, 2
            )

    final_score = average(
        scores,
        default=50.0
    )

    return final_score, {
        "method": "Rule-based AI-style heuristic",
        "field_scores": explanations,
        "note": (
            "This is an indicative compatibility estimate, "
            "not a trained AI prediction."
        )
    }


# --------------------------------------------------
# OVERALL COMPATIBILITY
# --------------------------------------------------

def calculate_overall_score(
    personal_score,
    horoscope_score,
    ai_score
):

    components = [
        (personal_score, PERSONAL_WEIGHT),
        (horoscope_score, HOROSCOPE_WEIGHT),
        (ai_score, AI_WEIGHT)
    ]

    weighted_total = 0.0
    available_weight = 0.0

    for score, weight in components:

        if score is None:
            continue

        weighted_total += score * weight
        available_weight += weight

    if available_weight == 0:
        return 0.0

    return round(
        weighted_total / available_weight,
        2
    )


def get_matching_status(score):

    if score >= 85:
        return "Excellent Compatibility"

    elif score >= 70:
        return "Very Good Compatibility"

    elif score >= 55:
        return "Good Compatibility"

    elif score >= 40:
        return "Moderate Compatibility"

    else:
        return "Low Compatibility"


# --------------------------------------------------
# SAVE MATCH HISTORY
# --------------------------------------------------

def save_match_history(
    connection,
    boy,
    girl,
    personal_score,
    horoscope_score,
    ai_score,
    overall_score,
    personal_details,
    horoscope_details,
    ai_details
):

    explanation = {
        "personal": personal_details,
        "horoscope": horoscope_details,
        "ai": ai_details,
        "weights": {
            "personal": PERSONAL_WEIGHT,
            "horoscope": HOROSCOPE_WEIGHT,
            "ai": AI_WEIGHT
        },
        "missing_data_note": (
            "Overall score is normalized using available "
            "components when horoscope data is missing."
        )
    }

    connection.execute(
        """
        INSERT INTO match_history (
            boy_profile_id,
            girl_profile_id,
            personal_score,
            horoscope_score,
            ai_score,
            overall_score,
            personal_details,
            horoscope_details,
            ai_details,
            overall_explanation,
            matching_status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            boy["id"],
            girl["id"],
            personal_score,
            horoscope_score,
            ai_score,
            overall_score,
            json.dumps(personal_details),
            json.dumps(horoscope_details),
            json.dumps(ai_details),
            json.dumps(explanation),
            get_matching_status(overall_score)
        )
    )


# --------------------------------------------------
# MAIN MATCHING FUNCTION
# --------------------------------------------------

def run_matching(candidate_id):

    connection = get_connection()

    try:

        candidate = get_profile_with_details(
            connection,
            candidate_id.strip()
        )

        if not candidate:
            raise ValueError(
                "Candidate ID not found. Please check the ID."
            )

        gender = candidate["gender"]

        if gender == "Male":
            opposite_gender = "Female"

        elif gender == "Female":
            opposite_gender = "Male"

        else:
            raise ValueError("Invalid candidate gender.")

        if clean(candidate.get("profile_status")) in (
            "inactive", "married", "blocked"
        ):
            raise ValueError(
                "This candidate is not eligible for matching."
            )

        opposite_ids = get_eligible_profiles(
            connection,
            opposite_gender
        )

        results = []

        for opposite_id in opposite_ids:

            other = get_profile_with_details(
                connection,
                opposite_id
            )

            if not other:
                continue

            if other["id"] == candidate["id"]:
                continue

            # Respect blocks in either direction.
            if are_profiles_blocked(
                connection,
                candidate["id"],
                other["id"]
            ):
                continue

            if gender == "Male":
                boy = candidate
                girl = other

            else:
                boy = other
                girl = candidate

            personal_score, personal_details = (
                calculate_personal_score(boy, girl)
            )

            horoscope_score, horoscope_details = (
                calculate_horoscope_score(boy, girl)
            )

            ai_score, ai_details = (
                calculate_ai_score(boy, girl)
            )

            overall_score = calculate_overall_score(
                personal_score,
                horoscope_score,
                ai_score
            )

            result = {
                "candidate_id": other["candidate_id"],
                "full_name": other["full_name"],
                "gender": other["gender"],
                "age": other["age"],
                "personal_score": personal_score,
                "horoscope_score": horoscope_score,
                "ai_score": ai_score,
                "overall_score": overall_score,
                "matching_status": get_matching_status(
                    overall_score
                ),
                "personal_details": personal_details,
                "horoscope_details": horoscope_details,
                "ai_details": ai_details
            }

            results.append(result)

            save_match_history(
                connection,
                boy,
                girl,
                personal_score,
                horoscope_score,
                ai_score,
                overall_score,
                personal_details,
                horoscope_details,
                ai_details
            )

        # Highest compatibility first.
        results.sort(
            key=lambda item: item["overall_score"],
            reverse=True
        )

        connection.commit()

        return {
            "searched_candidate": candidate["candidate_id"],
            "candidate_name": candidate["full_name"],
            "candidate_gender": gender,
            "total_matches": len(results),
            "results": results
        }

    except Exception:

        connection.rollback()
        raise

    finally:
        connection.close()
