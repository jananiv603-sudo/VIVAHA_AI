
from modules.matching_engine import run_matching

print("\n================================")
print("       VIVAHA AI MATCHING")
print("================================")

candidate_id = input(
    "\nEnter Candidate ID (Example: B001 or G001): "
).strip().upper()

try:

    result = run_matching(candidate_id)

    print("\nCandidate:", result["candidate_name"])
    print("Candidate ID:", result["searched_candidate"])

    print("\nTotal eligible matches:", result["total_matches"])

    print("\n========== MATCHING RESULTS ==========\n")

    for index, match in enumerate(result["results"], start=1):

        print(f"RANK {index}")
        print("--------------------------------")

        print("Candidate ID:", match["candidate_id"])
        print("Name:", match["full_name"])
        print("Age:", match["age"])

        print("Personal Score:", match["personal_score"])

        print(
            "Horoscope Score:",
            match["horoscope_score"]
            if match["horoscope_score"] is not None
            else "Insufficient data"
        )

        print("AI Score:", match["ai_score"])

        print("OVERALL SCORE:", match["overall_score"], "%")

        print("Status:", match["matching_status"])

        print()

    print("================================")
    print("       MATCHING COMPLETED")
    print("================================")

except ValueError as error:

    print("\nERROR:", error)

except Exception as error:

    print("\nUNEXPECTED ERROR:", error)
