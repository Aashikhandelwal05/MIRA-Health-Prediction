import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///mira.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, autoincrement=True)
    full_name = Column(String, nullable=False)
    date_of_birth = Column(String, nullable=False)  # YYYY-MM-DD
    email = Column(String, nullable=False)
    glucose = Column(Float, nullable=False)
    haemoglobin = Column(Float, nullable=False)
    cholesterol = Column(Float, nullable=False)
    remarks = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

def init_db():
    Base.metadata.create_all(bind=engine)

def create_patient(full_name, date_of_birth, email, glucose, haemoglobin, cholesterol, remarks):
    session = SessionLocal()
    try:
        patient = Patient(
            full_name=full_name,
            date_of_birth=date_of_birth,
            email=email,
            glucose=glucose,
            haemoglobin=haemoglobin,
            cholesterol=cholesterol,
            remarks=remarks
        )
        session.add(patient)
        session.commit()
        session.refresh(patient)
        return patient
    finally:
        session.close()

def get_all_patients():
    session = SessionLocal()
    try:
        return session.query(Patient).all()
    finally:
        session.close()

def get_patient_by_id(patient_id):
    session = SessionLocal()
    try:
        return session.query(Patient).filter(Patient.id == patient_id).first()
    finally:
        session.close()

def update_patient(patient_id, **kwargs):
    session = SessionLocal()
    try:
        patient = session.query(Patient).filter(Patient.id == patient_id).first()
        if patient:
            for key, value in kwargs.items():
                if hasattr(patient, key):
                    setattr(patient, key, value)
            session.commit()
            session.refresh(patient)
        return patient
    finally:
        session.close()

def delete_patient(patient_id):
    session = SessionLocal()
    try:
        patient = session.query(Patient).filter(Patient.id == patient_id).first()
        if patient:
            session.delete(patient)
            session.commit()
            return True
        return False
    finally:
        session.close()

def get_patient_by_email(email):
    session = SessionLocal()
    try:
        return session.query(Patient).filter(Patient.email == email).first()
    finally:
        session.close()

