import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent import run_agent

def test_multi_department_query():
    query = "what are the primary brand colors of abc solutions logo, and where the official mail and packages are received"
    print(f"Testing Multi-Department Query: '{query}'\n")

    res = run_agent(query=query, selected_department="Auto", thread_id="test_multi_dept")
    print(f"Classified Department(s): {res['classified_department']}\n")
    print(f"Retrieved Chunks Count: {len(res['retrieved_docs'])}\n")
    for i, doc in enumerate(res['retrieved_docs']):
        print(f"Chunk {i+1}: Source={doc['metadata']['source']} (Dept={doc['metadata']['department']})")
    print(f"\nResponse:\n{res['response']}\n")

    assert "Marketing" in res['classified_department'] and "Operations" in res['classified_department'], "Failed to classify both departments!"
    assert any("marketing" in doc['metadata']['source'].lower() for doc in res['retrieved_docs']), "Missing Marketing chunks!"
    assert any("operations" in doc['metadata']['source'].lower() for doc in res['retrieved_docs']), "Missing Operations chunks!"
    print("MULTI-DEPARTMENT RETRIEVAL & ANSWER TEST: SUCCESSFUL!")

if __name__ == "__main__":
    test_multi_department_query()
