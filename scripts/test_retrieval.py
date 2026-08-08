import os
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

INDEX_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "faiss_index")

def test_filtering():
    print("Loading HuggingFace Embeddings...")
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    
    print(f"Loading FAISS index from {INDEX_PATH}...")
    vector_store = FAISS.load_local(INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
    
    query = "What is the policy for annual leaves?"
    
    # 1. Search in HR department
    print(f"\n--- Searching for '{query}' in HR department ---")
    results_hr = vector_store.similarity_search(query, k=2, filter={"department": "HR"})
    for i, doc in enumerate(results_hr):
        print(f"[{i+1}] Source: {doc.metadata.get('source')} | Dept: {doc.metadata.get('department')}")
        print(f"Content snippet: {doc.page_content[:150]}...")
        
    # Verify that all results are from HR
    assert all(doc.metadata.get("department") == "HR" for doc in results_hr), "Non-HR documents returned under HR filter!"

    # 2. Search in IT department
    print(f"\n--- Searching for '{query}' in IT department ---")
    results_it = vector_store.similarity_search(query, k=2, filter={"department": "IT"})
    for i, doc in enumerate(results_it):
        print(f"[{i+1}] Source: {doc.metadata.get('source')} | Dept: {doc.metadata.get('department')}")
        print(f"Content snippet: {doc.page_content[:150]}...")
        
    # Verify that all results are from IT
    assert all(doc.metadata.get("department") == "IT" for doc in results_it), "Non-IT documents returned under IT filter!"
    
    print("\nMetadata filtering verification SUCCESSFUL! The FAISS metadata filter correctly partitioned searches by department.")

if __name__ == "__main__":
    test_filtering()
