import os
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

DATA_PATH = "data/raw/"
DB_PATH = "data/vector_db"

def create_vector_db():
    print("Loading raw documents...")
    loader = DirectoryLoader(DATA_PATH, glob="*.txt", loader_cls=TextLoader)
    documents = loader.load()
    
    print(f"Loaded {len(documents)} documents. Splitting into chunks...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=250, chunk_overlap=50)
    texts = text_splitter.split_documents(documents)
    
    print("Initializing embedding model (HuggingFace)...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    print("Creating FAISS vector database...")
    db = FAISS.from_documents(texts, embeddings)
    
    # Save vector database locally
    db.save_local(DB_PATH)
    print(f"Vector Database successfully created and saved at '{DB_PATH}'!")

if __name__ == "__main__":
    create_vector_db()