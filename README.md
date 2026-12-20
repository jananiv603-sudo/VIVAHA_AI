# 💍 VIVAHA AI -- AI-Powered Matrimonial Matching System

## About

**VIVAHA AI** is a web-based matrimonial profile management and
compatibility evaluation application developed using Python and Flask.
It helps users register candidate profiles, manage existing records, and
compare a candidate with eligible profiles of the opposite gender.

The application combines personal profile information, horoscope /
Jathagam details, and AI-based compatibility evaluation to produce an
overall compatibility score. Matching results are presented from higher
to lower compatibility so that users can review the most suitable
profiles first.

## Technologies Used

-   **Python** -- Core programming language.
-   **Flask** -- Web framework used to build the application and its
    pages.
-   **SQLite** -- Database used to store candidate and horoscope
    information.
-   **HTML** -- Structure of the web pages and registration forms.
-   **CSS** -- Styling of the application interface.
-   **Ollama / Llama** -- AI technology identified for the AI
    compatibility component.

## Matching Weights

The overall compatibility score is divided into three components:

  Matching Component              Weight
  --------------------------- ----------
  Personal Profile Matching          40%
  Horoscope Matching                 30%
  AI Compatibility                   30%
  **Total**                     **100%**

### 1. Personal Profile Matching -- 40%

Uses candidate profile details and partner preferences, such as age,
height, education, occupation, salary, location, and other personal
attributes.

### 2. Horoscope Matching -- 30%

The registration form provides fields for Jathagam information,
including birth time, birth place, birth timezone, Rasi, Nakshatra,
Nakshatra Pada, Lagnam, Sevvai Dosham, and additional horoscope notes.

Horoscope results depend on the availability and completeness of the
entered horoscope details. The application can indicate when horoscope
information is insufficient.

### 3. AI Compatibility -- 30%

Provides an AI-oriented compatibility component as part of the overall
evaluation. The project identifies Ollama and Llama among its
technologies.

## Features

-   Register new male and female candidate profiles.
-   Automatically generate a candidate ID when a profile is saved.
-   Store personal information, partner preferences, and horoscope
    details.
-   View and manage registered candidate records.
-   Search and filter candidates.
-   View, edit, and delete candidate records through the
    candidate-management interface.
-   Enter a candidate ID to start compatibility testing.
-   Compare a selected candidate with profiles of the opposite gender.
-   Display compatibility results in descending score order.
-   Show the overall compatibility percentage and component-wise
    matching information.
-   Display a message when horoscope information is insufficient for
    evaluation.

## Project Structure

The following structure is based on the project files visible in the
supplied VS Code screenshot. Your local project may contain additional
files or folders.

``` text
VIVAHA_AI/
│
├── database/
│   ├── __init__.py
│   ├── create_tables.py
│   ├── db_connection.py
│   └── seed_profiles.py
│
├── modules/
│   ├── candidate_manager.py
│   ├── matching_engine.py
│   └── profile_manager.py
│
├── static/
│
├── templates/
│   ├── candidate_detail.html
│   ├── candidates.html
│   ├── edit_candidate.html
│   ├── match_dashboard.html
│   ├── match_results.html
│   └── register.html
│
├── data/
├── app.py
├── check_database.py
├── check_profiles.py
├── config.py
├── requirements.txt
└── test_matching.py
```
## Screenshots

### 1. Project Folder Structure

This screenshot shows the complete VIVAHA AI project folder structure, including the Python files, database, frontend files, static resources, and screenshots folder.

![Project Folder Structure](screenshots/project-structure.jpeg)

### 2. Home Page

The home page introduces the VIVAHA AI Matrimonial Matching System. It displays the matching criteria and their weights, along with navigation options for candidate registration, candidate management, and compatibility testing.

![Home Page](screenshots/home-page.jpeg)

### 3. Candidate Registration

This screenshot shows the candidate registration form, where users can enter their personal details, educational qualifications, occupation, salary, location, interests, lifestyle, and partner preferences.

![Candidate Registration](screenshots/registration.jpeg)

### 4. Horoscope Details

This section displays the horoscope or Jathagam details collected during candidate registration. These details are used as part of the traditional horoscope compatibility assessment, including the 10 Porutham matching system.

![Horoscope Details](screenshots/horoscope.jpeg)

### 5. Candidate Management

This screenshot demonstrates the candidate management page, where registered candidate records can be viewed and managed. It helps users access the stored candidate information.

![Candidate Management](screenshots/candidate-management.jpeg)

### 6. Compatibility Testing and Results

This screenshot displays the compatibility testing results, showing the selected candidate and ranked matching profiles. It includes overall compatibility scores and individual matching component details to help identify suitable matrimonial partners.

![Compatibility Testing](screenshots/compatibility-testing.jpeg)

## How to Run

**Step 1:** Install Python on your computer.

**Step 2:** Open the `VIVAHA_AI` project folder in Visual Studio Code.

**Step 3:** Open the VS Code terminal and create a virtual environment
if one has not already been created:

``` bash
python -m venv venv
```

**Step 4:** Activate the virtual environment on Windows PowerShell:

``` powershell
.\venv\Scripts\Activate.ps1
```

**Step 5:** Install the required packages:

``` bash
pip install -r requirements.txt
```

**Step 6:** Make sure the database is initialized. If your project setup
requires manual initialization, run:

``` bash
python database/create_tables.py
```

**Step 7:** Start the Flask application:

``` bash
python app.py
```

**Step 8:** Open the local address shown in the terminal. In the current
project setup, it is:

``` text
http://127.0.0.1:5000
```

**Step 9:** Use the home page to register candidates, manage profiles,
and perform compatibility testing.

*Note: The exact setup commands can vary if your local `app.py`,
database initialization, or requirements file has been changed. Follow
any startup instructions already included in your project code.*

## Author

**JANANI V**\
B.Tech -- Information Technology

## Conclusion

VIVAHA AI demonstrates the development of a Flask-based web application
that combines candidate registration, database management, personal
profile comparison, horoscope information, and AI-oriented compatibility
evaluation.

This project provides practical experience with Python, Flask, SQLite,
database operations, web forms, modular application design, and
compatibility scoring. It brings candidate information and matching
results together in one application to support matrimonial profile
comparison.

------------------------------------------------------------------------

**Thank you for visiting VIVAHA AI! 💍**
