import datetime
import os
import streamlit as st
import pandas as pd
from dotenv import load_dotenv

# Load env file first
load_dotenv()

# Import database and AI services
from database import (
    init_db,
    create_patient,
    get_all_patients,
    get_patient_by_id,
    update_patient,
    delete_patient,
    get_patient_by_email
)
from ai_service import generate_remarks

# Initialize database
init_db()

# Page configuration
st.set_page_config(
    page_title="MIRA - AI Health Assessment Assistant",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject modern CSS style
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"], .stText, .stMarkdown {
        font-family: 'Outfit', sans-serif !important;
    }
    
    .mira-header-container {
        background: linear-gradient(135deg, #102a43 0%, #102a43 30%, #243b53 100%);
        padding: 2rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        text-align: center;
        border: 1px solid rgba(255, 255, 255, 0.1);
        color: #ffffff;
    }
    
    .mira-app-title {
        font-size: 2.8rem;
        font-weight: 700;
        margin: 0;
        background: linear-gradient(to right, #4facfe 0%, #00f2fe 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -1px;
    }
    
    .mira-app-subtitle {
        font-size: 1.1rem;
        font-weight: 300;
        margin-top: 0.5rem;
        color: #bac7d5;
    }
    
    .disclaimer-box {
        border-left: 5px solid #ff9800;
        background-color: rgba(255, 152, 0, 0.1);
        padding: 10px 15px;
        border-radius: 4px;
        margin-bottom: 20px;
    }
    
    .disclaimer-text {
        color: #ff9800;
        font-weight: 500;
        margin: 0;
    }
    
    .section-header {
        font-size: 1.8rem;
        font-weight: 600;
        color: #4facfe;
        margin-bottom: 1rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        padding-bottom: 0.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Header block
st.markdown(
    """
    <div class="mira-header-container">
        <h1 class="mira-app-title">🩺 MIRA Health Prediction</h1>
        <p class="mira-app-subtitle">Medical Intelligent Recommendation Assistant</p>
    </div>
    """,
    unsafe_allow_html=True
)

# Mandated Disclaimer Warning at top
st.warning("MIRA is a wellness tool only. Not a substitute for professional medical advice.")

# Sidebar navigation
st.sidebar.markdown("<h2 style='text-align: center;'>Navigation</h2>", unsafe_allow_html=True)
page = st.sidebar.radio("Go to:", ["All Patients", "Add Patient", "Edit Patient"])

if page == "All Patients":
    st.markdown('<div class="section-header">All Patient Records</div>', unsafe_allow_html=True)
    
    # Load and display patients
    patients = get_all_patients()
    
    if patients:
        patient_data = []
        for p in patients:
            patient_data.append({
                "ID": p.id,
                "Full Name": p.full_name,
                "Date of Birth": p.date_of_birth,
                "Email": p.email,
                "Glucose (mg/dL)": p.glucose,
                "Haemoglobin (g/dL)": p.haemoglobin,
                "Cholesterol (mg/dL)": p.cholesterol,
                "AI Remarks": p.remarks,
                "Created At": p.created_at.strftime("%Y-%m-%d %H:%M") if p.created_at else ""
            })
        
        df = pd.DataFrame(patient_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        # Spacer
        st.write("")
        st.write("")
        
        # Delete section
        st.markdown('<div class="section-header" style="font-size: 1.4rem;">Delete Patient Record</div>', unsafe_allow_html=True)
        
        # Session state for delete confirmation
        if 'confirm_delete_id' not in st.session_state:
            st.session_state.confirm_delete_id = None
            
        delete_id = st.number_input("Enter Patient ID to delete:", min_value=1, step=1, value=1)
        
        if st.button("Delete Record", type="secondary"):
            patient_to_delete = get_patient_by_id(delete_id)
            if patient_to_delete:
                st.session_state.confirm_delete_id = delete_id
            else:
                st.error(f"Patient ID {delete_id} does not exist.")
                
        if st.session_state.confirm_delete_id == delete_id:
            patient_to_delete = get_patient_by_id(delete_id)
            if patient_to_delete:
                st.warning(f"Are you sure you want to permanently delete patient '{patient_to_delete.full_name}' (ID: {delete_id})?")
                col1, col2 = st.columns([1, 10])
                with col1:
                    if st.button("Confirm", type="primary"):
                        delete_patient(delete_id)
                        st.success(f"Patient record ID {delete_id} has been deleted.")
                        st.session_state.confirm_delete_id = None
                        st.rerun()
                with col2:
                    if st.button("Cancel"):
                        st.session_state.confirm_delete_id = None
                        st.rerun()
    else:
        st.info("No patient records found in the database. Please add a patient using the sidebar menu.")

elif page == "Add Patient":
    st.markdown('<div class="section-header">Add Patient Record</div>', unsafe_allow_html=True)
    
    with st.form("add_patient_form", clear_on_submit=False):
        full_name = st.text_input("Full Name", placeholder="e.g. John Doe")
        dob = st.date_input("Date of Birth", value=datetime.date(1990, 1, 1))
        email = st.text_input("Email", placeholder="e.g. john.doe@example.com")
        
        st.write("### Blood Metrics")
        col1, col2, col3 = st.columns(3)
        with col1:
            glucose = st.number_input("Glucose (mg/dL)", min_value=0.1, step=0.1, value=90.0, help="Normal fasting range: 70-99 mg/dL")
        with col2:
            haemoglobin = st.number_input("Haemoglobin (g/dL)", min_value=0.1, step=0.1, value=14.0, help="Normal range: 12-17.5 g/dL")
        with col3:
            cholesterol = st.number_input("Cholesterol (mg/dL)", min_value=0.1, step=0.1, value=180.0, help="Desirable range: <200 mg/dL")
            
        submitted = st.form_submit_button("Generate AI Assessment & Save", type="primary")
        
        if submitted:
            # Validations
            if not full_name.strip():
                st.error("Validation Error: Full Name is required.")
            elif "@" not in email or "." not in email:
                st.error("Validation Error: Email address must contain '@' and a domain (e.g. '.com').")
            elif dob >= datetime.date.today():
                st.error("Validation Error: Date of Birth cannot be today or in the future.")
            elif glucose <= 0 or haemoglobin <= 0 or cholesterol <= 0:
                st.error("Validation Error: Blood metric levels must be greater than zero.")
            else:
                # Check if patient already exists (email uniqueness)
                existing_patient = get_patient_by_email(email.strip())
                if existing_patient:
                    st.error(f"Validation Error: A patient with the email '{email.strip()}' already exists (Patient ID: {existing_patient.id}).")
                else:
                    with st.spinner("Generating AI assessment..."):
                        remarks = generate_remarks(glucose, haemoglobin, cholesterol)
                    
                    # Save to database
                    patient = create_patient(
                        full_name=full_name.strip(),
                        date_of_birth=str(dob),
                        email=email.strip(),
                        glucose=glucose,
                        haemoglobin=haemoglobin,
                        cholesterol=cholesterol,
                        remarks=remarks
                    )
                    
                    if patient:
                        st.success(f"Success! Record created for {patient.full_name} (ID: {patient.id})")
                        st.markdown("### AI Health Assessment Remarks")
                        st.info(remarks)

elif page == "Edit Patient":
    st.markdown('<div class="section-header">Edit Patient Record</div>', unsafe_allow_html=True)
    
    # Session state to store edited fields and currently loaded patient
    if 'edit_patient_id' not in st.session_state:
        st.session_state.edit_patient_id = None
    if 'edit_fields' not in st.session_state:
        st.session_state.edit_fields = {}
        
    edit_id = st.number_input("Enter Patient ID to edit:", min_value=1, step=1, value=1)
    
    if st.button("Load Patient Data"):
        patient = get_patient_by_id(edit_id)
        if patient:
            st.session_state.edit_patient_id = edit_id
            
            # Parse date of birth safely
            try:
                dob_parsed = datetime.datetime.strptime(patient.date_of_birth, "%Y-%m-%d").date()
            except Exception:
                dob_parsed = datetime.date(1990, 1, 1)
                
            st.session_state.edit_fields = {
                "full_name": patient.full_name,
                "dob": dob_parsed,
                "email": patient.email,
                "glucose": patient.glucose,
                "haemoglobin": patient.haemoglobin,
                "cholesterol": patient.cholesterol,
                "remarks": patient.remarks
            }
            st.success(f"Successfully loaded data for: {patient.full_name}")
        else:
            st.error(f"Patient with ID {edit_id} not found.")
            st.session_state.edit_patient_id = None
            
    # Show edit form if patient is loaded and matches the edit ID
    if st.session_state.edit_patient_id == edit_id:
        st.markdown(f"**Editing Record ID: {st.session_state.edit_patient_id}**")
        
        with st.form("edit_patient_form", clear_on_submit=False):
            full_name = st.text_input("Full Name", value=st.session_state.edit_fields.get("full_name", ""))
            dob = st.date_input("Date of Birth", value=st.session_state.edit_fields.get("dob", datetime.date(1990, 1, 1)))
            email = st.text_input("Email", value=st.session_state.edit_fields.get("email", ""))
            
            st.write("### Blood Metrics")
            col1, col2, col3 = st.columns(3)
            with col1:
                glucose = st.number_input("Glucose (mg/dL)", min_value=0.1, step=0.1, value=st.session_state.edit_fields.get("glucose", 90.0))
            with col2:
                haemoglobin = st.number_input("Haemoglobin (g/dL)", min_value=0.1, step=0.1, value=st.session_state.edit_fields.get("haemoglobin", 14.0))
            with col3:
                cholesterol = st.number_input("Cholesterol (mg/dL)", min_value=0.1, step=0.1, value=st.session_state.edit_fields.get("cholesterol", 180.0))
            
            st.markdown(f"**Current AI Assessment:**\n*{st.session_state.edit_fields.get('remarks', '')}*")
            
            saved = st.form_submit_button("Regenerate Assessment & Save Changes", type="primary")
            
            if saved:
                # Validations
                if not full_name.strip():
                    st.error("Validation Error: Full Name is required.")
                elif "@" not in email or "." not in email:
                    st.error("Validation Error: Email address must contain '@' and a domain (e.g. '.com').")
                elif dob >= datetime.date.today():
                    st.error("Validation Error: Date of Birth cannot be today or in the future.")
                elif glucose <= 0 or haemoglobin <= 0 or cholesterol <= 0:
                    st.error("Validation Error: Blood metric levels must be greater than zero.")
                else:
                    # Check if email is already in use by another patient
                    existing_patient = get_patient_by_email(email.strip())
                    if existing_patient and existing_patient.id != st.session_state.edit_patient_id:
                        st.error(f"Validation Error: The email '{email.strip()}' is already in use by another patient (Patient ID: {existing_patient.id}).")
                    else:
                        with st.spinner("Regenerating AI assessment..."):
                            new_remarks = generate_remarks(glucose, haemoglobin, cholesterol)
                        
                        # Update DB
                        updated = update_patient(
                            st.session_state.edit_patient_id,
                            full_name=full_name.strip(),
                            date_of_birth=str(dob),
                            email=email.strip(),
                            glucose=glucose,
                            haemoglobin=haemoglobin,
                            cholesterol=cholesterol,
                            remarks=new_remarks
                        )
                        
                        if updated:
                            # Update current session state
                            st.session_state.edit_fields = {
                                "full_name": full_name.strip(),
                                "dob": dob,
                                "email": email.strip(),
                                "glucose": glucose,
                                "haemoglobin": haemoglobin,
                                "cholesterol": cholesterol,
                                "remarks": new_remarks
                            }
                            st.success(f"Success! Patient record for ID {st.session_state.edit_patient_id} has been updated.")
                            st.markdown("### New AI Health Assessment Remarks")
                            st.info(new_remarks)
