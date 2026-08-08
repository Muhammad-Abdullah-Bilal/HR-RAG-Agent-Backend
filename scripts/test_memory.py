import os
import sys
import uuid

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent import run_agent

def test_postgresql_memory():
    thread_id = f"test_thread_{uuid.uuid4().hex[:8]}"
    print(f"Testing PostgreSQL short-term memory with thread_id: {thread_id}\n")

    # Turn 1
    query_1 = "Hi! My name is Alice and I work in HR. What is the annual leave allocation?"
    print(f"User [Turn 1]: {query_1}")
    res_1 = run_agent(query=query_1, selected_department="HR", thread_id=thread_id)
    print(f"Agent [Turn 1]: {res_1['response']}\n")
    print(f"Retrieved Chunks: {len(res_1['retrieved_docs'])}\n" + "-"*50 + "\n")

    # Turn 2: Follow-up relying on short-term memory stored in NeonDB
    query_2 = "What was my name and what department did I mention?"
    print(f"User [Turn 2]: {query_2}")
    res_2 = run_agent(query=query_2, selected_department="Auto", thread_id=thread_id)
    print(f"Agent [Turn 2]: {res_2['response']}\n")

    assert "Alice" in res_2["response"], "Memory test failed: Agent forgot the user's name!"
    print("PostgreSQL Short-Term Memory Check: SUCCESSFUL! Agent persisted conversation memory across turns in NeonDB.")

if __name__ == "__main__":
    test_postgresql_memory()
