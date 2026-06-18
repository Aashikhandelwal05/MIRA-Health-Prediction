# MIRA - Medical Intelligence Recommendation Assistant

MIRA is a lightweight and modern AI-powered health monitoring and recommendation tool that logs patient blood test metrics and generates predictive health assessments.

## Tech Stack
- **Frontend / UI:** Streamlit
- **Database:** SQLite
- **ORM:** SQLAlchemy
- **AI Core:** Google Gemini API (`gemini-2.5-flash`)

## Setup Instructions

1. **Clone or Navigate to the Directory**:
   ```bash
   cd d:/MIRA
   ```

2. **Install Required Packages**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**:
   - Rename or copy `.env.example` to `.env`.
   - Set your Gemini API key in `.env`:
     ```env
     GEMINI_API_KEY=your_google_gemini_api_key
     ```

4. **Run the Application**:
   ```bash
   streamlit run app.py
   ```

## Application Pages & Functionality

| Page | Description | Key Features |
| :--- | :--- | :--- |
| **All Patients** | View and manage all logged patients. | DataFrame display of patients, record deletion with confirmation. |
| **Add Patient** | Register new patients and run AI diagnostics. | Form input for name, DOB, email, and blood markers; generates AI assessment on submission. |
| **Edit Patient** | Update existing patient details. | Load record by ID, edit details, regenerate AI assessment, and update database. |

## Medical Disclaimer

> [!WARNING]
> **IMPORTANT MEDICAL DISCLAIMER**: MIRA is a wellness and lifestyle recommendation tool only. It is NOT a substitute for professional medical advice, clinical diagnosis, or treatment. Always consult with a physician or other qualified healthcare provider regarding any medical condition or blood test results.
