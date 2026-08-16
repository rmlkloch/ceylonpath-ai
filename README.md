# CeylonPath AI

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Flutter](https://img.shields.io/badge/Flutter-02569B?style=for-the-badge&logo=flutter&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/scikit--learn-%23F7931E.svg?style=for-the-badge&logo=scikit-learn&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)

## Project Abstract
CeylonPath AI is a context-aware geospatial routing engine, spatial RAG (Retrieval-Augmented Generation) audio tour guide, and crowdsourced tourism governance platform tailored specifically for Sri Lanka. It empowers travelers to discover personalized routes, listen to context-rich audio guides generated dynamically, and contribute locations seamlessly, all while maintaining rigorous data governance and moderation.

## Architecture Flow Diagram

```text
+---------------------+           +---------------------------------+           +-----------------------+
|  Mobile App         |           |  Backend API & ML Engine        |           |  Admin & Governance   |
|  (Flutter)          | <=======> |  (FastAPI / Scikit-Learn)       | <=======> |  (Streamlit)          |
|                     |           |                                 |           |                       |
| - Interactive Map   |           | - Geospatial Routing Engine     |           | - Submission Queue    |
| - Audio Playback    |           | - Spatial RAG & Text-to-Speech  |           | - Reject / Approve    |
| - Crowdsourcing UI  |           | - Automated NLP Moderation      |           | - System Analytics    |
+---------------------+           +---------------------------------+           +-----------------------+
                                                 ^
                                                 |
                                                 v
                                  +---------------------------------+
                                  |  Data & Moderation Layer        |
                                  |  (SQLite / Vector Embeddings)   |
                                  +---------------------------------+
```

## Key Features & Data Science Pillars

- **Multi-Stop Geospatial Corridor Routing (Haversine + OSRM):** Dynamically computes optimal paths taking into account geographical constraints and corridor-based routing for realistic travel paths.
- **Unsupervised Corridor Clustering (K-Means):** Groups locations logically based on spatial density to create cohesive travel zones.
- **Grounded Spatial RAG Audio Engine (Ollama Phi-3 / Groq + SQLite):** Contextually generates historically accurate and engaging audio tour scripts using Retrieval-Augmented Generation.
- **Algorithmic NLP & Data Governance:** Enforces rigorous crowdsourced data quality checks using Entropy checks, Consonant-to-Vowel ratios for gibberish detection, and Levenshtein fuzzy autocorrect.
- **On-Device Personalization Heuristics:** Curates the experience in real-time based on traveler behavior and preferences.

## Quickstart Guide

### Prerequisites
- Python 3.10+
- Flutter SDK (for mobile app)
- Git

### Running the System Locally

1. **Backend setup & database seeding:**
   ```bash
   # Navigate to backend
   cd backend
   
   # Install requirements
   pip install -r requirements.txt
   
   # Seed database
   python scripts/seed_rich_dataset.py
   ```

2. **Running the API Engine (FastAPI):**
   ```bash
   uvicorn main:app --reload
   ```

3. **Running the Admin Panel (Streamlit):**
   ```bash
   # From the project root
   streamlit run admin_dashboard/pages/review_submissions.py
   ```

4. **Running the Mobile App (Flutter):**
   ```bash
   # Open a new terminal and navigate to mobile_app
   cd mobile_app
   
   # Fetch dependencies
   flutter pub get
   
   # Run the app
   flutter run
   ```

## Demo Video
Watch the full system in action: [Demo Video](https://youtu.be/7YwbkhQG35M)
