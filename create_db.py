import os
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

# 1. Detailed & Clear Course-wise Chunks
raw_texts = [
    """Course: B.Tech (Bachelor of Technology)
Duration: 4 Years
Specializations: Computer Science & Engineering (AI & ML, Data Science), Aeronautical Engineering
Eligibility: 10+2 with Physics, Chemistry, and Mathematics (PCM) with minimum 50% marks.
Fees: INR 1.4 Lakh to 1.8 Lakh per year.""",

    """Course: BCA (Bachelor of Computer Applications)
Duration: 3 Years
Eligibility: 10+2 passed from a recognized board with minimum 45-50% marks.
Fees: INR 40,000 to 75,000 per year.""",

    """Course: BBA (Bachelor of Business Administration / BBA Aviation)
Duration: 3 Years
Eligibility: 10+2 in any stream with minimum 45-50% marks.
Fees: INR 45,000 to 95,000 per year.""",

    """Course: B.Sc Agriculture (Hons.) / B.Sc IT / B.Sc AME
Duration: 3 to 4 Years
Eligibility: 10+2 in Science (PCM/PCB) with minimum 45-50% marks.
Fees: INR 60,000 to 95,000 per year.""",

    """Course: B.Pharm & D.Pharm (Pharmacy)
Duration: 2 to 4 Years
Eligibility: 10+2 with Physics, Chemistry, Biology/Mathematics with 50% marks.
Fees: INR 70,000 to 95,000 per year.""",

    """Course: Aircraft Maintenance Engineering (AME) / Certifications
Duration: 2 to 3 Years
Eligibility: 10+2 with PCM (50% marks) or Engineering Diploma.
Fees: INR 1.8 Lakhs per year.""",

    """Course: M.Sc (Postgraduate Courses)
Duration: 2 Years
Eligibility: Graduation in relevant discipline with 45-50% marks.
Fees: INR 50,000 to 95,000 per year.""",

    """Course: BHM (Hotel Management)
Duration: 3 Years
Eligibility: 10+2 passed from a recognized board.
Fees: INR 50,000 to 95,000 per year.""",

    """Course: B.Com
Duration: 3 Years
Eligibility: 10+2 passed from a recognized board.
Fees: INR 30,000 to 65,000 per year.""",

    """Course: Polytechnic / Engineering Diplomas
Duration: 3 Years
Eligibility: 10th passed from a recognized board.
Fees: INR 35,000 to 60,000 per year."""
]

documents = [Document(page_content=text) for text in raw_texts]

print("Initializing Embedding Model...")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

print("Creating FAISS Vector Database...")
db = FAISS.from_documents(documents, embeddings)

db_path = "data/vector_db"
os.makedirs(db_path, exist_ok=True)
db.save_local(db_path)

print(f"Vector Database successfully created and saved at '{db_path}'!")