


from datetime import date

from flask import (
    Flask,
    jsonify,
    render_template,
    request,
    redirect,
    url_for
)

from config import (
    SECRET_KEY,
    DEBUG,
    TEMPLATE_DIR,
    STATIC_DIR,
    PERSONAL_WEIGHT,
    HOROSCOPE_WEIGHT,
    AI_WEIGHT
)

from modules.profile_manager import register_candidate

from modules.candidate_manager import (
    get_all_candidates,
    get_candidate,
    update_candidate,
    delete_candidate
)

# NEW: Compatibility matching engine
from modules.matching_engine import run_matching


# ==========================================
# FLASK APPLICATION
# ==========================================

app = Flask(
    __name__,
    template_folder=str(TEMPLATE_DIR),
    static_folder=str(STATIC_DIR)
)

app.secret_key = SECRET_KEY


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():

    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Vivaha AI</title>

        <meta charset="UTF-8">

        <meta name="viewport"
              content="width=device-width, initial-scale=1">

        <style>

            body {
                font-family: Arial;
                background: #f5f1f7;
                text-align: center;
                padding: 50px 15px;
            }

            .container {
                background: white;
                max-width: 700px;
                margin: auto;
                padding: 35px;
                border-radius: 15px;
            }

            h1 {
                color: #792b65;
            }

            .btn {
                display: inline-block;
                background: #792b65;
                color: white;
                padding: 13px 22px;
                margin: 10px;
                text-decoration: none;
                border-radius: 7px;
            }

            .btn:hover {
                background: #5e2050;
            }

        </style>
    </head>

    <body>

        <div class="container">

            <h1>Welcome to Vivaha AI</h1>

            <p>
                Your intelligent matrimonial
                management system.
            </p>

            <h3>Matching Weights</h3>

            <p>Personal Matching: 40%</p>

            <p>Horoscope Matching: 30%</p>

            <p>AI Compatibility: 30%</p>

            <a class="btn" href="/register">
                Register Candidate
            </a>

            <a class="btn" href="/candidates">
                Manage Candidates
            </a>

            <a class="btn" href="/compatibility">
                Compatibility Testing
            </a>

        </div>

    </body>
    </html>
    """


# ==========================================
# REGISTRATION
# ==========================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "GET":

        return render_template(
            "register.html",
            today=date.today().isoformat()
        )

    try:

        result = register_candidate(request.form)

        return render_template(
            "register.html",
            today=date.today().isoformat(),
            success=result
        )

    except ValueError as error:

        return render_template(
            "register.html",
            today=date.today().isoformat(),
            error=str(error)
        ), 400

    except Exception:

        app.logger.exception("Registration error")

        return render_template(
            "register.html",
            today=date.today().isoformat(),
            error="Registration failed. Please check your information."
        ), 500


# ==========================================
# CANDIDATE DASHBOARD
# ==========================================

@app.route("/candidates")
def candidates():

    search = request.args.get("search", "")

    gender = request.args.get("gender", "All")

    status = request.args.get("status", "All")

    records = get_all_candidates(
        search=search,
        gender=gender,
        status=status
    )

    return render_template(
        "candidates.html",
        candidates=records,
        search=search,
        gender=gender,
        status=status
    )


# ==========================================
# VIEW CANDIDATE
# ==========================================

@app.route("/candidates/<candidate_id>")
def view_candidate(candidate_id):

    candidate = get_candidate(candidate_id)

    if not candidate:

        return "Candidate not found.", 404

    return render_template(
        "candidate_detail.html",
        candidate=candidate
    )


# ==========================================
# EDIT CANDIDATE
# ==========================================

@app.route("/candidates/<candidate_id>/edit", methods=["GET", "POST"])
def edit_candidate(candidate_id):

    candidate = get_candidate(candidate_id)

    if not candidate:

        return "Candidate not found.", 404

    if request.method == "POST":

        try:

            update_candidate(candidate_id, request.form)

            return redirect(
                url_for(
                    "view_candidate",
                    candidate_id=candidate_id
                )
            )

        except ValueError as error:

            candidate = get_candidate(candidate_id)

            return render_template(
                "edit_candidate.html",
                candidate=candidate,
                today=date.today().isoformat(),
                error=str(error)
            ), 400

        except Exception:

            app.logger.exception(
                "Candidate update failed"
            )

            candidate = get_candidate(candidate_id)

            return render_template(
                "edit_candidate.html",
                candidate=candidate,
                today=date.today().isoformat(),
                error="Could not update candidate. Please try again."
            ), 500

    return render_template(
        "edit_candidate.html",
        candidate=candidate,
        today=date.today().isoformat()
    )


# ==========================================
# DELETE CANDIDATE
# ==========================================

@app.route("/candidates/<candidate_id>/delete", methods=["POST"])
def remove_candidate(candidate_id):

    try:

        deleted = delete_candidate(candidate_id)

        if not deleted:

            return "Candidate not found.", 404

        return redirect(
            url_for("candidates")
        )

    except Exception:

        app.logger.exception(
            "Candidate deletion failed"
        )

        return "Could not delete candidate.", 500


# ==========================================
# COMPATIBILITY TESTING
# ==========================================

@app.route("/compatibility", methods=["GET", "POST"])
def compatibility():

    # Display compatibility search page
    if request.method == "GET":

        return render_template(
            "match_dashboard.html"
        )

    # Get candidate ID from website form
    candidate_id = request.form.get(
        "candidate_id", ""
    ).strip()

    if not candidate_id:

        return render_template(
            "match_dashboard.html",
            error="Please enter a candidate ID."
        ), 400

    try:

        # Execute existing matching engine
        match_data = run_matching(candidate_id)

        # Display compatibility results in browser
        return render_template(
            "match_results.html",
            match_data=match_data
        )

    except ValueError as error:

        return render_template(
            "match_dashboard.html",
            error=str(error)
        ), 400

    except Exception:

        app.logger.exception(
            "Compatibility testing failed"
        )

        return render_template(
            "match_dashboard.html",
            error="Compatibility testing failed. Please check the server logs."
        ), 500


# ==========================================
# HEALTH CHECK
# ==========================================

@app.route("/health")
def health():

    return jsonify({

        "status": "success",

        "application": "Vivaha AI",

        "message": "Application is running"

    })


# ==========================================
# MATCHING CONFIGURATION
# ==========================================

@app.route("/api/config")
def matching_config():

    return jsonify({

        "personal_weight": PERSONAL_WEIGHT,

        "horoscope_weight": HOROSCOPE_WEIGHT,

        "ai_weight": AI_WEIGHT,

        "total": (
            PERSONAL_WEIGHT
            + HOROSCOPE_WEIGHT
            + AI_WEIGHT
        )

    })


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    print("=" * 45)

    print("       VIVAHA AI APPLICATION")

    print("=" * 45)

    print("Website: http://127.0.0.1:5000")

    print("Registration: http://127.0.0.1:5000/register")

    print("Candidates: http://127.0.0.1:5000/candidates")

    print("Compatibility: http://127.0.0.1:5000/compatibility")

    print("Matching weights: 40 / 30 / 30")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=DEBUG
    )
