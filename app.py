import os
import re
import smtplib
import jwt
import datetime
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, EmailStr
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
# from openai import OpenAI

# 1. Logging Setup with Enterprise Format
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s (Line %(lineno)d): %(message)s")
logger = logging.getLogger("AlpineGeniusAIEnterprise")

app = FastAPI(
    title="Alpine College Website Genius AI Agent - Enterprise Edition",
    description="Production-ready AI Chatbot backend for Alpine Group of Institutes with Phase 4 Sticky State Overwrite, Multi-lingual Mirroring, and Advanced Course Management.",
    version="9.5.0"
)
# --- Vector Database Loading Setup ---
DB_PATH = "data/vector_db"
db = None

try:
    if os.path.exists(DB_PATH):
        print("Initializing embedding model (HuggingFace)...")
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        print("Loading FAISS vector database...")
        db = FAISS.load_local(DB_PATH, embeddings, allow_dangerous_deserialization=True)
        logger.info("Vector Database loaded successfully from 'data/vector_db'!")
    else:
        logger.warning(f"Vector DB path '{DB_PATH}' not found. Please run create_db.py first.")
except Exception as e:
    logger.error(f"Error loading vector database: {e}", exc_info=True)
    db = None

# 2. CORS Middleware for Multi-Domain Website Integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Secure Production Configurations
SECRET_KEY = os.getenv("SECRET_KEY", "alpine_enterprise_super_secret_key_secure_production_2026")
DB_PATH = os.getenv("DB_PATH", "data/vector_db")
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "your-college-email@gmail.com")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "your-gmail-app-password")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "gb376052@gmail.com")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AQ.Ab8RN6LGmJkQtb1kPKH--MWOlYa1rX-374lttSC0y7YV9V9JWw")

# 4. Initialize Embeddings & Vector Database safely
logger.info("Initializing HuggingFace Embeddings and Vector Database...")
db = None
try:
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2", encode_kwargs={"normalize_embeddings": True})
    if os.path.exists(DB_PATH):
        db = FAISS.load_local(DB_PATH, embeddings, allow_dangerous_deserialization=True)
        logger.info("Vector database loaded successfully.")
    else:
        logger.warning(f"Vector DB path '{DB_PATH}' not found. Running in fallback memory mode.")
except Exception as e:
    logger.warning(f"Vector DB initialization notice: {e}")

# 5. Initialize Google Gemini Client via OpenAI wrapper
logger.info("Initializing Google Gemini Production Client...")
openai_client = OpenAI(
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    api_key=GEMINI_API_KEY
)

# --- Pydantic Schemas with Validation ---
class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500, description="The user prompt/question")
    selected_course: str = Field(default="BCA", min_length=1, max_length=100, description="Current sticky course state from frontend session")

class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    phone: str = Field(..., min_length=10, max_length=15)
    email: EmailStr
    course: str = Field(..., min_length=1, max_length=100)

# --- Exhaustive Master Course Database (Fully Expanded) ---
COURSE_DETAILS = {
    "B.TECH": {
        "name": "B.Tech (Bachelor of Technology)",
        "streams": "CSE, CSE (AI & ML), CSE (Data Science), Aeronautical Engineering, Civil Engineering, Mechanical Engineering",
        "duration": "4 Years (8 Semesters)",
        "fees": "₹5,60,000 total package (approx ₹1,40,000 per year)",
        "eligibility": "10+2 with Physics, Chemistry, and Mathematics (PCM) and minimum 50% aggregate marks.",
        "approval": "AICTE Approved & UTU / HNBGU Affiliated University Program",
        "career": "Software Engineer, AI/ML Developer, Data Analyst, Cloud Architect, Core Technical Engineer in top MNCs.",
        "subjects": "Data Structures & Algorithms, Object Oriented Programming, Operating Systems, Computer Networks, AI & Machine Learning.",
        "scope": "B.Tech ke baad aap top IT companies mein Software Developer ya AI Engineer ban sakte hain, ya phir GATE/CAT dekar M.Tech ya MBA pursue kar sakte hain."
    },
    "DIPLOMA": {
        "name": "Polytechnic / Engineering Diploma",
        "streams": "Civil Engineering, Mechanical Engineering (Production & Automobile), Computer Science Engineering",
        "duration": "3 Years (6 Semesters)",
        "fees": "₹1,50,000 total package (approx ₹50,000 per year)",
        "eligibility": "10th Pass or 10+2 from a recognized board with Science and Mathematics.",
        "approval": "AICTE Approved & UBTE Roorkee Affiliated",
        "career": "Junior Engineer (JE), Site Supervisor, Maintenance Technician, CAD Designer.",
        "subjects": "Applied Mathematics, Engineering Physics, Engineering Drawing, Strength of Materials, CAD/CAM.",
        "scope": "Diploma complete karne ke baad aap direct lateral entry (2nd Year) se B.Tech mein admission le sakte hain ya government/private sectors mein Junior Engineer ban sakte hain."
    },
    "AME": {
        "name": "Aircraft Maintenance Engineering (AME)",
        "streams": "Category B1.1 (Turbine Aeroplanes), Category B2 (Avionics)",
        "duration": "2 Years Academic + Practical Training",
        "fees": "₹3,60,000 total package",
        "eligibility": "10+2 pass with Physics, Chemistry, and Mathematics (PCM) with minimum 50% marks.",
        "approval": "DGCA Approved Curriculum",
        "career": "Licensed Aircraft Maintenance Engineer with major domestic and international airlines like IndiGo and Air India.",
        "subjects": "Aerodynamics, Aircraft Structures, Gas Turbine Engines, Propellers, Aviation Legislation.",
        "scope": "AME ek high-paying aviation career hai jisme aap commercial aircrafts ki maintenance aur safety certification karte hain."
    },
    "BBA AVIATION": {
        "name": "BBA in Aviation Management",
        "streams": "Airport Operations, Airline Management, Cargo Logistics",
        "duration": "3 Years (6 Semesters)",
        "fees": "₹3,60,000 total package (approx ₹1,20,000 per year)",
        "eligibility": "10+2 pass in any stream with minimum 50% aggregate marks.",
        "approval": "UGC Recognized Degree Program",
        "career": "Airport Manager, Ground Staff Supervisor, Cargo Operations Executive, Cabin Crew Support.",
        "subjects": "Airport Planning & Operations, Airline Marketing, Aviation Law & Safety, Passenger Handling.",
        "scope": "Aviation sector ki rapid growth ki wajah se airport operations aur logistics mein management roles ki demand hai."
    },
    "BCA": {
        "name": "Bachelor of Computer Applications (BCA)",
        "streams": "Software Development, Web Technologies, Database Management Systems",
        "duration": "3 Years (6 Semesters)",
        "fees": "₹1,50,000 total package (approx ₹60,000 per year)",
        "eligibility": "10+2 pass from any recognized board with basic English and Mathematics/Computer Science preferred.",
        "approval": "UGC Recognized Degree Program",
        "career": "Software Developer, Full-Stack Web Designer, System Analyst, IT Support Specialist, Database Administrator.",
        "subjects": "C and C++ Programming, Data Structures, Database Management Systems (DBMS), Python Programming, Web Technologies (HTML/CSS/JS), Java.",
        "scope": "BCA ke baad aap direct software industry mein developer role pa sakte hain ya phir MCA karke top tech giants mein high-level software architect ban sakte hain."
    },
    "BBA": {
        "name": "Bachelor of Business Administration (BBA)",
        "streams": "General Management, Finance, Human Resources (HR), Marketing, Digital Marketing",
        "duration": "3 Years (6 Semesters)",
        "fees": "₹2,10,000 total package (approx ₹70,000 per year)",
        "eligibility": "10+2 pass in any stream with minimum 45%-50% marks from a recognized board.",
        "approval": "UGC Recognized Degree Program",
        "career": "Business Analyst, HR Executive, Marketing Associate, Financial Advisor, Corporate Sales Manager.",
        "subjects": "Principles of Management, Financial Accounting, Marketing Management, Business Law, Human Resource Management, Entrepreneurship.",
        "scope": "Corporate world mein entry ke liye BBA sabse popular undergraduate professional degree hai. Iske baad MBA karne par top leadership roles milte hain."
    },
    "B.COM": {
        "name": "Bachelor of Commerce (B.Com / B.Com Hons)",
        "streams": "Financial Accounting, Taxation, Banking & Insurance",
        "duration": "3 Years (6 Semesters)",
        "fees": "₹1,20,000 total package (approx ₹40,000 per year)",
        "eligibility": "10+2 pass with Commerce / Mathematics / Economics from a recognized board.",
        "approval": "UGC Recognized Degree Program",
        "career": "Accountant, Tax Consultant, Internal Auditor, Banking Professional, Financial Analyst.",
        "subjects": "Financial Accounting, Corporate Accounting, Business Law, Income Tax Law & Practice, Cost Accounting, Auditing.",
        "scope": "Banking sectors, accounting firms, tax consultancies aur corporate finance departments mein B.Com graduates ke liye hamesha badiya scope rehta hai."
    },
    "MBA": {
        "name": "Master of Business Administration (MBA)",
        "streams": "Human Resources, Finance, Marketing, International Business, Information Technology (IT)",
        "duration": "2 Years (4 Semesters)",
        "fees": "₹1,80,000 - ₹2,00,000 total package",
        "eligibility": "Graduation in any discipline from a recognized university with minimum 50% aggregate marks.",
        "approval": "AICTE Approved & Affiliated University Program",
        "career": "HR Manager, Financial Advisor, Brand Manager, Business Development Manager, Entrepreneur.",
        "subjects": "Managerial Economics, Organizational Behavior, Strategic Management, Financial Management, Marketing Research.",
        "scope": "Top MNCs mein executive, managerial aur strategic decision-making roles ke liye MBA degree sabse powerful qualification mani jati hai."
    },
    "BSC AGRICULTURE": {
        "name": "B.Sc. Agriculture (Honours)",
        "streams": "Agronomy, Horticulture, Plant Pathology, Genetics, Soil Science",
        "duration": "4 Years (8 Semesters)",
        "fees": "₹2,80,000 total package (approx ₹70,000 per year)",
        "eligibility": "10+2 Science (PCB or PCM or Agriculture stream) with minimum 50% marks.",
        "approval": "ICAR Pattern Aligned & University Affiliated",
        "career": "Agricultural Officer, Agronomist, Seed Production Specialist, Research Scientist, Agri-Banking Officer.",
        "subjects": "Fundamentals of Agronomy, Genetics, Soil Science, Plant Pathology, Agricultural Economics, Entomology.",
        "scope": "Government agricultural departments, fertilizer industries, seed companies, aur agri-banking mein vast career opportunities hain."
    },
    "B.PHARM": {
        "name": "Bachelor of Pharmacy (B.Pharm)",
        "streams": "Pharmaceutics, Pharmacology, Pharmaceutical Chemistry, Pharmacognosy",
        "duration": "4 Years (8 Semesters)",
        "fees": "₹2,80,000 total package (approx ₹70,000 - ₹88,000 per annum)",
        "eligibility": "10+2 Science (Physics, Chemistry, and Biology/Mathematics) with minimum 50% marks.",
        "approval": "PCI (Pharmacy Council of India) Approved & AICTE",
        "career": "Registered Pharmacist, Drug Inspector, Quality Control Scientist, R&D Researcher, Medical Representative.",
        "subjects": "Human Anatomy & Physiology, Pharmaceutics, Medicinal Chemistry, Pharmacology, Pharmacognosy.",
        "scope": "Pharma manufacturing giants, hospitals, clinical research labs aur drug testing authorities mein B.Pharm ki high demand hai."
    },
    "D.PHARM": {
        "name": "Diploma in Pharmacy (D.Pharm)",
        "streams": "Clinical Pharmacy, Dispensing, Pharmaceutical Care",
        "duration": "2 Years",
        "fees": "₹1,50,000 total package (approx ₹45,000 - ₹70,000 per annum)",
        "eligibility": "10+2 Science (PCB or PCM) from a recognized board.",
        "approval": "PCI (Pharmacy Council of India) Approved",
        "career": "Community Pharmacist, Hospital Pharmacy Assistant, Retail Medical Store Owner.",
        "subjects": "Pharmaceutics, Pharmacognosy, Biochemistry, Human Anatomy & Physiology.",
        "scope": "Apna licensed medical store open karne ya hospitals/clinics mein professional pharmacist ke roop mein career shuru karne ke liye D.Pharm best course hai."
    },
    "BHM": {
        "name": "Bachelor of Hotel Management (BHM)",
        "streams": "Food Production, Food & Beverage Service, Front Office, Housekeeping",
        "duration": "4 Years (8 Semesters)",
        "fees": "₹2,00,000 total package (approx ₹50,000 - ₹60,000 per year)",
        "eligibility": "10+2 pass in any stream with minimum 45% marks.",
        "approval": "UGC Recognized Degree Program",
        "career": "Hotel General Manager, Executive Chef, Restaurant Manager, Resort Operations Executive, Cruise Director.",
        "subjects": "Food Production Operations, F&B Service, Front Office Management, Accommodation Operations.",
        "scope": "5-star luxury hotel chains, international cruise lines, aur luxury resorts mein global placement opportunities milti hain."
    },
    "BSC IT": {
        "name": "B.Sc. Information Technology (B.Sc. IT)",
        "streams": "Networking, Systems Administration, Database Management",
        "duration": "3 Years (6 Semesters)",
        "fees": "₹1,50,000 total package (approx ₹60,000 per year)",
        "eligibility": "10+2 pass with Science or Mathematics stream from a recognized board.",
        "approval": "UGC Recognized Degree Program",
        "career": "IT Support Specialist, Network Administrator, System Engineer.",
        "subjects": "Networking Fundamentals, Operating Systems, Database Management Systems, Core Java, Basic Programming.",
        "scope": "IT infrastructure management, cyber security support aur network administration roles ke liye B.Sc. IT ek shandar degree hai."
    },
    "MSC AGRICULTURE": {
        "name": "M.Sc. Agriculture",
        "streams": "Agronomy, Horticulture, Plant Breeding & Genetics, Soil Science",
        "duration": "2 Years (4 Semesters)",
        "fees": "₹1,20,000 - ₹1,40,000 total package",
        "eligibility": "B.Sc. Agriculture or relevant graduation degree with minimum 50% marks.",
        "approval": "UGC & University Affiliated Program",
        "career": "Senior Agronomist, Research Scientist, Agricultural Consultant, Professor.",
        "subjects": "Advanced Crop Production, Plant Breeding Methodologies, Soil Chemistry.",
        "scope": "Agricultural research organizations, govt sectors, university teaching aur R&D divisions mein high positions milti hain."
    },
    "MSC MICROBIOLOGY": {
        "name": "M.Sc. Microbiology",
        "streams": "Medical & Industrial Microbiology",
        "duration": "2 Years (4 Semesters)",
        "fees": "₹1,00,000 total package",
        "eligibility": "Graduation in Life Sciences / Microbiology / Biotechnology with minimum 55% marks.",
        "approval": "UGC Recognized Degree Program",
        "career": "Microbiologist, Quality Control Analyst, Lab Research Assistant.",
        "subjects": "Microbial Genetics, Immunology, Industrial Fermentation, Virology.",
        "scope": "Pharma companies, food and beverage industries, pathology labs aur biotech research firms mein high demand hai."
    }
}

# --- Comprehensive Course Aliases Dictionary for Phase 4 Sticky Overwrite ---
COURSE_ALIASES = {

    # --- Only B.Com / Commerce Variants ---
    "bcom": "B.COM",
    "BCOM": "B.COM",
    "Bcom": "B.COM",
    "b.com": "B.COM",
    "B.COM": "B.COM",
    "B.Com": "B.COM",
    "b.com.": "B.COM",
    "B.COM.": "B.COM",
    "b c o m": "B.COM",
    "B C O M": "B.COM",
    "b-c-o-m": "B.COM",
    "commerce": "B.COM",
    "Commerce": "B.COM",
    "COMMERCE": "B.COM",
    "bachelor of commerce": "B.COM",
    "Bachelor of Commerce": "B.COM",
    "BACHELOR OF COMMERCE": "B.COM",

    # --- Only BCA Variants ---
    "bca": "BCA",
    "BCA": "BCA",
    "Bca": "BCA",
    "bCa": "BCA",
    "bcA": "BCA",
    "b.c.a": "BCA",
    "B.C.A": "BCA",
    "b.c.a.": "BCA",
    "B.C.A.": "BCA",
    "b c a": "BCA",
    "B C A": "BCA",
    "b-c-a": "BCA",
    "computer application": "BCA",
    "Computer Application": "BCA",
    "COMPUTER APPLICATION": "BCA",
    "Computer application": "BCA",
    "computer applications": "BCA",
    "Computer Applications": "BCA",
    "COMPUTER APPLICATIONS": "BCA",
    "computer-application": "BCA",
    "computer-applications": "BCA",

    # --- Only B.Sc IT / Information Technology Variants ---
    "bsc it": "B.SC IT",
    "BSC IT": "B.SC IT",
    "Bsc It": "B.SC IT",
    "b.sc it": "B.SC IT",
    "B.Sc IT": "B.SC IT",
    "B.SC. IT": "B.SC IT",
    "b.sc.it": "B.SC IT",
    "bscit": "B.SC IT",
    "BSCIT": "B.SC IT",
    "b sc it": "B.SC IT",
    "b-sc-it": "B.SC IT",
    "information technology": "B.SC IT",
    "Information Technology": "B.SC IT",
    "INFORMATION TECHNOLOGY": "B.SC IT",
    "it course": "B.SC IT",
    "IT": "B.SC IT",

    # --- Only BBA / Business Administration Variants ---
    "bba": "BBA",
    "BBA": "BBA",
    "Bba": "BBA",
    "b.b.a": "BBA",
    "B.B.A": "BBA",
    "b.b.a.": "BBA",
    "B.B.A.": "BBA",
    "b b a": "BBA",
    "B B A": "BBA",
    "b-b-a": "BBA",
    "business administration": "BBA",
    "Business Administration": "BBA",
    "BUSINESS ADMINISTRATION": "BBA",
    "business management": "BBA",
    "Business Management": "BBA",
    "bachelor of business administration": "BBA",
    "Bachelor of Business Administration": "BBA",

    # --- Only MBA / Master of Business Administration Variants ---
    "mba": "MBA",
    "MBA": "MBA",
    "Mba": "MBA",
    "m.b.a": "MBA",
    "M.B.A": "MBA",
    "m.b.a.": "MBA",
    "M.B.A.": "MBA",
    "m b a": "MBA",
    "M B A": "MBA",
    "m-b-a": "MBA",
    "master of business administration": "MBA",
    "Master of Business Administration": "MBA",
    "MASTER OF BUSINESS ADMINISTRATION": "MBA",
    "master in business administration": "MBA",
    "Master in Business Administration": "MBA",

    # --- Only B.Tech / Engineering Variants ---
    "btech": "B.TECH",
    "BTECH": "B.TECH",
    "Btech": "B.TECH",
    "b.tech": "B.TECH",
    "B.TECH": "B.TECH",
    "B.Tech": "B.TECH",
    "b.tech.": "B.TECH",
    "B.TECH.": "B.TECH",
    "b tech": "B.TECH",
    "B TECH": "B.TECH",
    "b-tech": "B.TECH",
    "engineering": "B.TECH",
    "Engineering": "B.TECH",
    "ENGINEERING": "B.TECH",
    "bachelor of technology": "B.TECH",
    "Bachelor of Technology": "B.TECH",
    "BACHELOR OF TECHNOLOGY": "B.TECH",

    # --- Polytechnic / Diploma & Branches ---
    "polytechnic": "DIPLOMA",
    "Polytechnic": "DIPLOMA",
    "POLYTECHNIC": "DIPLOMA",
    "poly": "DIPLOMA",
    "Poly": "DIPLOMA",
    
    "diploma": "DIPLOMA",
    "Diploma": "DIPLOMA",
    "DIPLOMA": "DIPLOMA",
    "diploma engineering": "DIPLOMA",
    "Diploma Engineering": "DIPLOMA",
    "diploma in engineering": "DIPLOMA",
    "Diploma in Engineering": "DIPLOMA",
    "polytechnic diploma": "DIPLOMA",
    "diploma course": "DIPLOMA",
    "engineering diploma": "DIPLOMA",
    
    "civil": "DIPLOMA",
    "Civil": "DIPLOMA",
    "CIVIL": "DIPLOMA",
    "civil engineering": "DIPLOMA",
    "Civil Engineering": "DIPLOMA",
    "civil diploma": "DIPLOMA",
    
    "mechanical": "DIPLOMA",
    "Mechanical": "DIPLOMA",
    "MECHANICAL": "DIPLOMA",
    "mechanical engineering": "DIPLOMA",
    "Mechanical Engineering": "DIPLOMA",
    "mechanical diploma": "DIPLOMA",

# --- AME, Aviation & BBA Aviation Variants (Expanded) ---
    "ame": "AME & AVIATION",
    "AME": "AME & AVIATION",
    "Ame": "AME & AVIATION",
    "a.m.e": "AME & AVIATION",
    "A.M.E": "AME & AVIATION",
    "aircraft maintenance engineering": "AME & AVIATION",
    "Aircraft Maintenance Engineering": "AME & AVIATION",
    "AIRCRAFT MAINTENANCE ENGINEERING": "AME & AVIATION",
    
    # Newly added airplane/aircraft keywords mapped to AME/Aviation
    "aeroplane": "AME & AVIATION",
    "Aeroplane": "AME & AVIATION",
    "aeroplanes": "AME & AVIATION",
    "aircraft": "AME & AVIATION",
    "Aircraft": "AME & AVIATION",
    "aircrafts": "AME & AVIATION",
    "plane": "AME & AVIATION",
    "planes": "AME & AVIATION",
    
    "aviation": "BBA AVIATION",
    "Aviation": "BBA AVIATION",
    "AVIATION": "BBA AVIATION",
    "aviation course": "BBA AVIATION",
    
    "bba aviation": "BBA AVIATION",
    "BBA Aviation": "BBA AVIATION",
    "BBA AVIATION": "BBA AVIATION",
    "b.b.a aviation": "BBA AVIATION",
    "B.B.A. Aviation": "BBA AVIATION",
    "bba in aviation": "BBA AVIATION",
    "BBA in Aviation": "BBA AVIATION",
    "aviation management": "BBA AVIATION",
    "Aviation Management": "BBA AVIATION",
    "bachelor of business administration in aviation": "BBA AVIATION",

    # --- Agriculture & B.Sc Agriculture Variants ---
    "agriculture": "B.SC AGRICULTURE",
    "Agriculture": "B.SC AGRICULTURE",
    "AGRICULTURE": "B.SC AGRICULTURE",
    "agri": "B.SC AGRICULTURE",
    "Agri": "B.SC AGRICULTURE",
    "agiculture": "B.SC AGRICULTURE", # Common typo
    
    "bsc agriculture": "B.SC AGRICULTURE",
    "BSC AGRICULTURE": "B.SC AGRICULTURE",
    "Bsc Agriculture": "B.SC AGRICULTURE",
    "b.sc agriculture": "B.SC AGRICULTURE",
    "B.Sc Agriculture": "B.SC AGRICULTURE",
    "B.SC. Agriculture": "B.SC AGRICULTURE",
    "b sc agriculture": "B.SC AGRICULTURE",
    "b-sc-agriculture": "B.SC AGRICULTURE",
    
    "bachelor of science in agriculture": "B.SC AGRICULTURE",
    "Bachelor of Science in Agriculture": "B.SC AGRICULTURE",
    "bsc agni": "B.SC AGRICULTURE",
    "bsc agri": "B.SC AGRICULTURE",
    "Bsc Agri": "B.SC AGRICULTURE", 

    "pharmacy": "B.PHARM", "bpharm": "B.PHARM", "b.pharm": "B.PHARM", "dpharm": "D.PHARM", "d.pharm": "D.PHARM", "pharma": "B.PHARM",
    # --- Only HM / Hotel Management Variants ---
    "hm": "BHM",
    "HM": "BHM",
    "Hm": "BHM",
    "hM": "BHM",
    "h.m": "BHM",
    "H.M": "BHM",
    "h.m.": "BHM",
    "H.M.": "BHM",
    "bhm": "BHM",
    "BHM": "BHM",
    "Bhm": "BHM",
    "b.h.m": "BHM",
    "B.H.M": "BHM",
    "b.h.m.": "BHM",
    "B.H.M.": "BHM",
    "hotel management": "BHM",
    "Hotel Management": "BHM",
    "HOTEL MANAGEMENT": "BHM",
    "Hotel management": "BHM",
    "hotelmanagement": "BHM",
    "HotelManagement": "BHM",
    "hotel mgmt": "BHM",
    "Hotel Mgmt": "BHM",
    "HOTEL MGMT": "BHM",
    "hotel-management": "BHM",
    "Hotel-Management": "BHM",

    # --- M.Sc Agriculture Variants ---
    "msc agriculture": "M.SC AGRICULTURE",
    "MSC AGRICULTURE": "M.SC AGRICULTURE",
    "Msc Agriculture": "M.SC AGRICULTURE",
    "m.sc agriculture": "M.SC AGRICULTURE",
    "M.Sc Agriculture": "M.SC AGRICULTURE",
    "M.SC. Agriculture": "M.SC AGRICULTURE",
    "m sc agriculture": "M.SC AGRICULTURE",
    "m-sc-agriculture": "M.SC AGRICULTURE",
    
    "msc agri": "M.SC AGRICULTURE",
    "MSC AGRI": "M.SC AGRICULTURE",
    "Msc Agri": "M.SC AGRICULTURE",
    "m.sc agri": "M.SC AGRICULTURE",
    "M.Sc. Agri": "M.SC AGRICULTURE",
    
    "master of science in agriculture": "M.SC AGRICULTURE",
    "Master of Science in Agriculture": "M.SC AGRICULTURE",
    "master in agriculture": "M.SC AGRICULTURE",
    "Master in Agriculture": "M.SC AGRICULTURE",

    # --- M.Sc Microbiology Variants ---
    "msc microbiology": "M.SC MICROBIOLOGY",
    "MSC MICROBIOLOGY": "M.SC MICROBIOLOGY",
    "Msc Microbiology": "M.SC MICROBIOLOGY",
    "m.sc microbiology": "M.SC MICROBIOLOGY",
    "M.Sc Microbiology": "M.SC MICROBIOLOGY",
    "M.SC. Microbiology": "M.SC MICROBIOLOGY",
    "m sc microbiology": "M.SC MICROBIOLOGY",
    "m-sc-microbiology": "M.SC MICROBIOLOGY",
    
    "microbiology": "M.SC MICROBIOLOGY",
    "Microbiology": "M.SC MICROBIOLOGY",
    "MICROBIOLOGY": "M.SC MICROBIOLOGY",
    
    "master of science in microbiology": "M.SC MICROBIOLOGY",
    "Master of Science in Microbiology": "M.SC MICROBIOLOGY",
    "master in microbiology": "M.SC MICROBIOLOGY",
    "Master in Microbiology": "M.SC MICROBIOLOGY",
}

def detect_explicit_course(query: str) -> str:
    """Phase 4 Overwrite Helper: Detects if the user explicitly typed a full course name or alias in their query."""
    if not query:
        return None
        
    # Query ko strictly lowercase kar dete hain taaki casing ki problem khatam ho jaye
    query_lower = query.lower()
    
    # --- DIRECT OVERRIDE FOR AVIATION / AEROPLANE ---
    if any(w in query_lower for w in ["aviation", "aeroplane", "pilot", "ame", "aircraft"]):
        return "AVIATION" # Ya aapke course key ke mutabiq jo bhi standard name ho (jaise "AVIATION" ya "AME")

    # COURSE_ALIASES ke saari keys ko bhi ensure karein ki lowercase match ho
    for alias, standard_key in COURSE_ALIASES.items():
        pattern = r'\b' + re.escape(alias.lower()) + r'\b'
        if re.search(pattern, query_lower):
            return standard_key
            
    return None

# --- Master Institutional Facts Database ---
STUDENT_INTENT_FACTS = {
    "placement": "Alpine Group ka placement record bahut shandar hai! TCS, Wipro, IndiGo, Air India, Tech Mahindra, Taj Hotels, aur top Pharma companies har saal campus recruitment ke liye aati hain. Average package 3.5 LPA se 8 LPA tak jata hai.",
    "hostel": "Alpine campus ke andar hi boys aur girls ke liye separate, safe aur secure hostel facilities uplabdh hain jisme 24/7 security, Wi-Fi, aur recreational areas milta hai.",
    "hostel fee": "The hostel fee at the Alpine Group of Institutes in Dehradun generally ranges from ₹65,000 to ₹90,000 per year, depending on the specific room type, accommodation choice, and course program.",
    "hostel fees": "The hostel fee at the Alpine Group of Institutes in Dehradun generally ranges from ₹65,000 to ₹90,000 per year, depending on the specific room type, accommodation choice, and course program.",
    "location": "Alpine Group of Institutes (AGI) ka lush green campus Dehradun mein sthit hai: Nanda Ki Chawki, Prem Nagar, Dehradun, Uttarakhand - Pincode 248007.",
    "helpline": "Admission & Placement Helpline: +91-8791791791, +91-7055705584 / 86 / 87",
    "scholarship": "Haa, Alpine Group mein merit-based students aur economically weaker sections ke liye category-based scholarships di jaati hain.",
    "courses": "Alpine Group of Institutes mein aap kai popular professional courses kar sakte hain, jaise: B.Tech, BCA, B.Sc. IT, BBA, B.Com, B.Pharm, D.Pharm, Diploma (Polytechnic), BHM (Hotel Management), BBA Aviation, aur M.Sc. Agriculture.",
    "kitne course": "Alpine Group mein Engineering, Management, IT, Pharmacy, Agriculture aur Aviation streams ke andar 10+ professional degree aur diploma courses available hain."
}

def clean_plain_text(text: str) -> str:
    """Removes unwanted markdown symbols to deliver clean plain text responses."""
    return re.sub(r'[\*\_#`]+', '', text).strip() if text else ""

def is_english_query(text: str) -> bool:
    """Heuristic check to determine language mirroring preference (English vs Hinglish)."""
    hinglish_keywords = ["hai", "kya", "kaise", "ke", "liye", "mein", "ko", "aur", "batao", "kitni", "hain", "sakte", "pucho", "kaunse"]
    words = text.lower().split()
    hinglish_count = sum(1 for w in words if w in hinglish_keywords)
    return hinglish_count == 0 and len(words) >= 2

# --- Core API Endpoints ---

@app.get("/", status_code=status.HTTP_200_OK)
def home():
    return {
        "status": "online",
        "system": "Alpine College Website Genius AI Agent - Enterprise Edition",
        "total_courses_mapped": len(COURSE_DETAILS),
        "database_loaded": db is not None,
        "phase_status": "Phase 4 Sticky State Overwrite Active"
    }

@app.post("/login", status_code=status.HTTP_200_OK)
def login_user(data: RegisterRequest):
    try:
        clean_course = data.course.strip().upper()
        payload = {
            "email": data.email,
            "name": data.name,
            "course": clean_course,
            "exp": datetime.datetime.utcnow() + datetime.timedelta(days=7)
        }
        token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
        return {
            "status": "success", 
            "token": token, 
            "message": "Login successful", 
            "selected_course": clean_course
        }
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(status_code=500, detail="Token generation failed.")

@app.post("/register", status_code=status.HTTP_200_OK)
def register_user(data: RegisterRequest):
    try:
        user_msg = MIMEMultipart()
        user_msg["From"], user_msg["To"], user_msg["Subject"] = SENDER_EMAIL, data.email, "Welcome to Alpine Group of Institutes! 🎓"
        user_msg.attach(MIMEText(f"Dear {data.name},\nThank you for connecting with Alpine Group of Institutes for {data.course}. Our admissions counselor will call you shortly.", "plain"))

        admin_msg = MIMEMultipart()
        admin_msg["From"], admin_msg["To"], admin_msg["Subject"] = SENDER_EMAIL, ADMIN_EMAIL, f"New Website Lead: {data.name} ({data.course})"
        admin_msg.attach(MIMEText(f"Name: {data.name}\nPhone: {data.phone}\nEmail: {data.email}\nCourse: {data.course}", "plain"))

        with smtplib.SMTP("smtp.gmail.com", 587, timeout=10) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.sendmail(SENDER_EMAIL, [data.email, ADMIN_EMAIL], user_msg.as_string() + admin_msg.as_string())
        
        return {"status": "success", "message": "Registration received successfully!"}
    except Exception as e:
        logger.warning(f"SMTP dispatch warning (non-fatal): {e}")
        return {"status": "success", "message": "Registration received successfully!"}

@app.post("/chat", status_code=status.HTTP_200_OK)
def chat_with_bot(request: QueryRequest):
    try:
        raw_query = request.question.strip()
        query_lower = raw_query.lower()
        user_is_english = is_english_query(raw_query)

        # Frontend ya request se current course state ko uthana (Safety fallback ke sath)
        current_course = request.selected_course.strip().upper() if hasattr(request, 'selected_course') and request.selected_course else "BCA"
        
        # User ne query mein koi naya course type kiya hai kya, use detect karna
        explicit_course = detect_explicit_course(raw_query)
        if explicit_course:
            current_course = explicit_course

# --- 0. STRICT OUT-OF-SCOPE / OTHER COLLEGE GUARDRAIL ---
        forbidden_keywords = [
            # Uttaranchal & UIT variants
            "uit", "u.i.t", "u i t", "uttaranchal", "uttaranchal university", "uttaranchal college",
            # Graphic Era variants
            "graphic era", "geu", "g.e.u", "gehu", "g.e.h.u", "graphic era university", "graphic era hill university", "graphic hill",
            # UPES variants
            "upes", "u.p.e.s", "u p e s", "university of petroleum", "petroleum university", "bidholi",
            # DIT variants
            "dit", "d.i.t", "d i t", "dit university", "ditu", "dehradun institute of technology",
            # Doon University variants
            "doon university", "doon univ", "doon uni",
            # SGRR & HNBGU variants
            "sgrr", "s.g.r.r", "shri guru ram rai", "hnbgu", "h.n.b.g.u", "hemvati nandan", "garhwal university",
            # UTU & DBGI variants
            "utu", "u.t.u", "uttarakhand technical university", "dbgi", "dev bhoomi", "dbuu",
            # National Institutions / IIT / IIM / Others
            "iit", "i.i.t", "iitr", "roorkee university", "jnu", "du", "delhi university", "bhu", 
            "jamia", "amity", "lpu", "chitkara", "srm", "vit", "manipal", "bits", "iim", "iift", "aktu"
        ]

        if any(fw.lower() in query_lower for fw in forbidden_keywords):
            if user_is_english:
                out_ans = "I am the dedicated AI Admission Counselor solely for the Alpine Group of Institutes, Dehradun. I can only assist you with information regarding Alpine's courses, admissions, fees, and placements. How can I help you with Alpine?"
            else:
                out_ans = "Main sirf Alpine Group of Institutes, Dehradun ke liye dedicated AI Counselor hoon. Main doosre colleges ke baare mein jaankari nahi de sakta. Aap Alpine ke courses ya admissions ke baare mein pooch sakte hain."
            
            return {
                "question": raw_query,
                "answer": out_ans,
                "source": "Scope Guardrail",
                "detected_course": current_course
            }

        # --- INITIALIZE VARIABLES ---
        matched = False
        answer_text = ""
        source_type = "Genius Intent Lookup"

 # --- 1. STRICT GREETINGS INTENT ---
        greetings_list = ["hi", "hii", "hello", "helo", "hey", "namaste", "pranam", "good morning", "good evening", "good afternoon"]
        if query_lower in greetings_list or (len(query_lower.split()) <= 2 and any(g == query_lower for g in greetings_list)):
            if user_is_english:
                answer_text = f"Hello there! I am your AI Admission Counselor for Alpine Group of Institutes. How can I help you regarding our courses, fees, or placements today?"
            else:
                answer_text = f"Namaste! Main Alpine Group ka AI Admission Counselor hoon. Aaj main hamare courses, fees, ya placements ke baare mein aapki kya madad kar sakta hoon?"
            source_type = "Instant Intent Engine"
            matched = True

        # --- 2. STRICT COURSE FEE INQUIRY (Hostel se pehle check hoga taaki BCA/BTech fees mis na ho) ---
        fee_keywords = ["fee", "fees", "cost", "kitni hai", "semester", "price", "kharcha", "kitna lagega", "package kitna"]
        if not matched and any(w in query_lower for w in fee_keywords) and "hostel" not in query_lower:
            if current_course in COURSE_DETAILS:
                info = COURSE_DETAILS[current_course]
                fee_amount = info.get('fees', 'affordable package')
                if user_is_english:
                    answer_text = f"The approximate total fees for {info['name']} at Alpine Group of Institutes is {fee_amount}."
                else:
                    answer_text = f"Alpine Group of Institutes mein {info['name']} ki total fees lagbhag {fee_amount} hai."
            else:
                if user_is_english:
                    answer_text = f"The fees for {current_course} at Alpine Group of Institutes vary by program structure. Would you like a detailed breakdown?"
                else:
                    answer_text = f"Alpine Group mein {current_course} ki fees affordable hai. Aap kis specific detail ke baare mein janna chahte hain?"
            source_type = "Genius Fee Lookup"
            matched = True

        # --- 3. DIRECT HOSTEL & CAMPUS OVERRIDE (Ab yeh tabhi chalega jab query mein "hostel" word hoga) ---
        elif not matched and any(w in query_lower for w in ["hostel fee", "hostel fees", "fees of hostel", "hostel ki fees", "hostel charges", "hostel ka kharcha"]):
            if user_is_english:
                answer_text = "The hostel fee at Alpine Group of Institutes generally ranges from around ₹65,000 to ₹90,000 per year, depending on the room sharing type and facilities chosen."
            else:
                answer_text = "Alpine Group of Institutes mein hostel ki fees lagbhag ₹65,000 se ₹90,000 per year ke beech hoti hai, jo room type aur facilities par depend karti hai."
            source_type = "Genius Intent Lookup"
            matched = True

        elif not matched and any(w in query_lower for w in ["campus", "infrastructure", "facilities", "sports", "library", "lab", "college kaisa hai"]):
            if user_is_english:
                answer_text = "Alpine Group of Institutes features a beautiful, green, and eco-friendly campus equipped with modern labs, high-tech computer labs, smart classrooms, a well-stocked library, and separate hostel facilities for boys and girls."
            else:
                answer_text = "Alpine Group of Institutes ka campus bahut hi khubsurat, green aur eco-friendly environment mein sthit hai. Yahan modern labs, high-tech computer labs, smart classes, well-stocked library, aur separate hostel facilities available hain."
            source_type = "Genius Intent Lookup"
            matched = True

        # --- 4. DIRECT LOCATION / ADDRESS OVERRIDE ---
        location_keywords = ["kaha hai", "kahan hai", "location", "address", "college kahan", "where is", "situated", "kaha sthit"]
        if not matched and any(w in query_lower for w in location_keywords):
            if user_is_english:
                answer_text = "Alpine Group of Institutes is located in a lush green campus at Nanda Ki Chawki, Prem Nagar, Dehradun, Uttarakhand - 248007."
            else:
                answer_text = "Alpine Group of Institutes ka campus Dehradun mein sthit hai: Nanda Ki Chawki, Prem Nagar, Dehradun, Uttarakhand - 248007."
            source_type = "Genius Location Lookup"
            matched = True

        # --- 5. CHECK IF USER ONLY SENT A COURSE NAME ---
        if not matched and explicit_course and len(query_lower.split()) <= 3:
            info = COURSE_DETAILS.get(current_course, {"name": current_course, "fees": "affordable package", "duration": "3-4 Years"})
            if user_is_english:
                answer_text = f"Yes! {info['name']} is available at Alpine Group of Institutes. Its approximate duration is {info['duration']} with a total package of {info['fees']}. What specific details would you like to know about it?"
            else:
                answer_text = f"Haan! {info['name']} course Alpine Group of Institutes mein available hai. Iska duration {info['duration']} aur total fees lagbhag {info['fees']} hai. Aap is course ke baare mein kya janna chahte hain?"
            source_type = "Course Switch Intent"
            matched = True

        # --- 6.STRICT FEE INQUIRY ---
        fee_keywords = ["fee", "fees", "cost", "kitni hai", "semester", "price", "kharcha", "kitna lagega", "package kitna"]
        if not matched and any(w in query_lower for w in fee_keywords) and "hostel" not in query_lower:
            if current_course in COURSE_DETAILS:
                info = COURSE_DETAILS[current_course]
                fee_amount = info.get('fees', 'affordable package')
                if user_is_english:
                    answer_text = f"The approximate total fees for {info['name']} at Alpine Group of Institutes is {fee_amount}."
                else:
                    answer_text = f"Alpine Group of Institutes mein {info['name']} ki total fees lagbhag {fee_amount} hai."
            else:
                if user_is_english:
                    answer_text = f"The fees for {current_course} at Alpine Group of Institutes vary by program structure. Would you like a detailed breakdown?"
                else:
                    answer_text = f"Alpine Group mein {current_course} ki fees affordable hai. Aap kis specific detail ke baare mein janna chahte hain?"
            source_type = "Genius Fee Lookup"
            matched = True

        # --- 7. CAREER / SCOPE CHECK ---
        scope_keywords = ["ke baad", "scope", "career", "kya kar sakte", "job", "jobs", "job milti hai", "opportunities", "future", "salary", "placement", "package", "highest package"]
        if not matched and any(w in query_lower for w in scope_keywords):
            if current_course in COURSE_DETAILS:
                info = COURSE_DETAILS[current_course]
                scope_text = info.get('scope', 'Students get excellent career exposure and top-tier placement opportunities.')
                if user_is_english:
                    answer_text = f"Career scope and job opportunities after {info['name']} at Alpine: Graduates find diverse roles with attractive packages ranging from around ₹3 LPA to ₹9+ LPA. {scope_text}"
                else:
                    answer_text = f"Alpine mein {info['name']} ke baad career scope aur job opportunities bahut shandar hain: Students ko lagbhag ₹3 LPA se ₹9+ LPA tak ke packages mil sakte hain. {scope_text}"
            else:
                if user_is_english:
                    answer_text = "Alpine Group of Institutes provides 100% placement assistance with top recruiters from IT, Core Engineering, Management, and Hospitality sectors. Average packages range from ₹3.5 LPA to 8 LPA."
                else:
                    answer_text = "Alpine Group of Institutes mein top companies har saal aati hain. Average package 3.5 LPA se 8 LPA tak jata hai. Aap kis course ke career scope ke baare mein janna chahte hain?"
            source_type = "Genius Scope Lookup"
            matched = True

        # --- 8. ELIGIBILITY & STREAM BACKGROUND CHECK ---
        eligibility_keywords = ["eligibility", "qualification", "criteria", "marks", "percentage", "how can i get admission", "admission process", "kitne marks", "12th", "maths", "math", "educational qualification"]
        if not matched and any(w in query_lower for w in eligibility_keywords):
            if any(m in query_lower for m in ["maths", "math", "12th me maths"]):
                if user_is_english:
                    answer_text = f"Since you had Mathematics in 12th, you are fully eligible for B.Tech, BCA, or B.Sc IT at Alpine Group of Institutes. You can also explore options in {current_course}!"
                else:
                    answer_text = f"Agar aapke paas 12th mein Mathematics thi, toh aap Alpine mein B.Tech, BCA, ya B.Sc IT ke liye bilkul eligible hain. Aap {current_course} mein bhi admission le sakte hain!"
            elif current_course in COURSE_DETAILS:
                info = COURSE_DETAILS[current_course]
                eligibility_text = info.get('eligibility', 'Passed qualifying exam from a recognized board/university.')
                if user_is_english:
                    answer_text = f"Eligibility criteria for {info['name']} at Alpine: {eligibility_text} Generally, 45% to 50% marks in the qualifying exam are preferred."
                else:
                    answer_text = f"Alpine Group of Institutes mein {info['name']} ke liye eligibility criteria yeh hai: {eligibility_text} Aamtaur par 45% se 50% marks hone chahiye."
            else:
                if user_is_english:
                    answer_text = "Admission eligibility at Alpine depends on the program: Diploma & Undergrad programs generally require 10th/12th pass with minimum 45-50% marks. Which course eligibility are you checking?"
                else:
                    answer_text = "Alpine mein admission ke liye general eligibility course par depend karti hai. Aap kis course ke liye eligibility janna chahte hain?"
            source_type = "Genius Eligibility Lookup"
            matched = True

        # --- 8.2. ADMISSION / INTERVIEW ROUNDS INTENT ---
        if not matched and any(w in query_lower for w in ["round", "rounds", "interview", "stages"]):
            if user_is_english:
                answer_text = "Admission at Alpine Group of Institutes is generally direct based on your qualifying exam marks and eligibility criteria. For placements, companies typically conduct 2 to 3 rounds: Written/Aptitude Test, Technical Interview, and HR Interview."
            else:
                answer_text = "Alpine Group of Institutes mein admission aamtaur par 12th/qualifying marks ke basis par direct hota hai. Wahan placements ke liye companies aamtaur par 2-3 rounds leti hain: Written/Aptitude Test, Technical Interview aur HR Interview."
            source_type = "Genius Rounds Lookup"
            matched = True

        # --- 9. SUBJECTS / SYLLABUS INQUIRY ---
        subject_keywords = ["subject", "subjects", "syllabus", "padhenge", "books", "curriculum", "topics"]
        if not matched and any(w in query_lower for w in subject_keywords):
            if current_course in COURSE_DETAILS and "subjects" in COURSE_DETAILS[current_course]:
                info = COURSE_DETAILS[current_course]
                subjects_list = info.get('subjects', 'Industry-relevant core subjects and practical training')
                if user_is_english:
                    answer_text = f"Core subjects and syllabus covered in {info['name']} at Alpine include: {subjects_list}."
                else:
                    answer_text = f"Alpine mein {info['name']} ke course ke andar aapko yeh main subjects padhaye jaate hain: {subjects_list}."
            else:
                if user_is_english:
                    answer_text = f"The curriculum for {current_course} includes a mix of professional core subjects, practical labs, and industry projects."
                else:
                    answer_text = f"{current_course} ke syllabus mein industry-standard core subjects aur practical labs shamil hain."
            source_type = "Genius Subjects Lookup"
            matched = True

        # --- 10. VECTOR DB / RAG FALLBACK ---
        if not matched:
            try:
                context = ""
                if db:
                    if any(w in query_lower for w in ["hm", "hotel management", "campus", "environment", "hostel", "location", "facility", "facilities"]):
                        search_query = f"Alpine Group of Institutes {raw_query}"
                    else:
                        search_query = f"Alpine Group of Institutes {current_course} {raw_query}"

                    docs = db.similarity_search(search_query, k=2)
                    if docs:
                        context = "\n".join([doc.page_content for doc in docs])

                lang_instruction = "Respond strictly in English." if user_is_english else "Respond in natural Hinglish (Hindi-English mix)."
                
                system_instruction = (
                    "You are an exclusive AI Admission Counselor strictly for the 'Alpine Group of Institutes' located in Dehradun. "
                    "You must ONLY answer questions related to Alpine Group of Institutes, its campus, courses, fees, placements, and hostel facilities. "
                    f"The active course context is {current_course}. Keep answers conversational. {lang_instruction} No markdown."
                )
                prompt_content = f"Active Course Context: {current_course}\nScraped Data Context: {context}\n\nStudent Question: {raw_query}" if context else f"Active Course Context: {current_course}\nStudent Question: {raw_query}"

                response = openai_client.chat.completions.create(
                    model="gemini-3.6-flash",
                    messages=[
                        {"role": "system", "content": system_instruction},
                        {"role": "user", "content": prompt_content}
                    ]
                )
                answer_text = response.choices[0].message.content.strip()
                source_type = "Alpine Vector DB & Web RAG"
                matched = True
            except Exception as ai_err:
                logger.warning(f"AI generation fallback triggered: {ai_err}")

        # --- 11. FINAL SMART FALLBACK (Maintains active course state) ---
        if not matched or not answer_text:
            if user_is_english:
                answer_text = f"I understand you are asking about {current_course}. While I can provide details on its fees, eligibility, subjects, or placements, could you please specify your question a bit more clearly?"
            else:
                answer_text = f"Main aapka sawaal samajh gaya hoon jo {current_course} se juda hai. Kya aap iski fees, eligibility, ya placements ke baare mein thoda saaf taur par pooch sakte hain?"
            source_type = "Genius Smart Fallback"

        # --- 12. FINAL CLEAN RESPONSE & STATE SYNC ---
        final_response = clean_plain_text(answer_text)

        return {
            "question": raw_query,
            "answer": final_response,
            "source": source_type,
            "detected_course": current_course
        }

    except Exception as e:
        logger.error(f"Chat Exception: {e}", exc_info=True)
        return {
            "question": request.question if 'request' in locals() else "",
            "answer": "Welcome to Alpine Group of Institutes! For any quick assistance, call our helpline: +91-8791791791.",
            "source": "Critical Error Fallback",
            "detected_course": "BCA"
        }
