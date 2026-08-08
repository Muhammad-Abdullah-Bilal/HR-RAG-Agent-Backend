import os
import glob
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
INDEX_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "faiss_index")

# Mapping filenames to department codes/names
DEPT_MAPPING = {
    "hr_policy.pdf": "HR",
    "it_policy.pdf": "IT",
    "finance_policy.pdf": "Finance",
    "marketing_policy.pdf": "Marketing",
    "operations_policy.pdf": "Operations"
}

def ingest_docs():
    print(f"Reading PDFs from {DATA_DIR}...")
    pdf_files = glob.glob(os.path.join(DATA_DIR, "*.pdf"))
    if not pdf_files:
        print("No PDF files found! Please run generate_mock_data.py first.")
        return

    all_chunks = []
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)

    for pdf_path in pdf_files:
        filename = os.path.basename(pdf_path)
        dept = DEPT_MAPPING.get(filename, "General")
        print(f"Processing {filename} for department {dept}...")
        
        loader = PyPDFLoader(pdf_path)
        docs = loader.load()
        
        chunks = text_splitter.split_documents(docs)
        print(f"Split into {len(chunks)} chunks.")
        
        # Inject metadata
        for chunk in chunks:
            chunk.metadata["department"] = dept
            chunk.metadata["source"] = filename
            
        all_chunks.extend(chunks)

    print(f"Total chunks across all departments: {len(all_chunks)}")
    
    print("Initializing HuggingFace Embeddings (sentence-transformers/all-MiniLM-L6-v2)...")
    # This will download the model automatically on first run and execute locally on CPU
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    
    print("Building FAISS index...")
    vector_store = FAISS.from_documents(all_chunks, embeddings)
    
    print(f"Saving FAISS index locally to {INDEX_PATH}...")
    vector_store.save_local(INDEX_PATH)
    print("Ingestion completed successfully!")

if __name__ == "__main__":
    ingest_docs()
