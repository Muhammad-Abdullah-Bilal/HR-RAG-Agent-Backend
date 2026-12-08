import os
import json
from typing import TypedDict, List, Dict, Any, Optional, Annotated
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Constants
INDEX_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "faiss_index")
DEPARTMENTS = ["HR", "IT", "Finance", "Marketing", "Operations"]

# Load Vector Store
print("Loading embeddings and FAISS index in agent...")
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
if os.path.exists(INDEX_PATH):
    vector_store = FAISS.load_local(INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
    print("FAISS index loaded successfully.")
else:
    vector_store = None
    print("WARNING: FAISS index not found. Please run scripts/ingest.py first.")

# Initialize LLM
groq_api_key = os.getenv("GROQ_API_KEY")
if not groq_api_key:
    print("WARNING: GROQ_API_KEY is not set in the environment.")

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
    groq_api_key=groq_api_key
)

# Initialize Postgres Checkpointer for Short-Term Memory
postgres_url = os.getenv("POSTGRES_URL")
checkpointer = None
pool = None

if postgres_url:
    try:
        from psycopg_pool import ConnectionPool
        from langgraph.checkpoint.postgres import PostgresSaver

        print("Initializing PostgreSQL short-term memory checkpointer (NeonDB)...")
        pool = ConnectionPool(
            conninfo=postgres_url,
            max_size=10,
            kwargs={"autocommit": True, "prepare_threshold": 0},
        )
        checkpointer = PostgresSaver(pool)
        checkpointer.setup()
        print("PostgreSQL short-term memory initialized and connected successfully.")
    except Exception as e:
        print(f"Error setting up Postgres checkpointer: {e}. Falling back to in-memory checkpointer.")
        checkpointer = MemorySaver()
else:
    print("No POSTGRES_URL found. Using in-memory checkpointer.")
    checkpointer = MemorySaver()

# Define LangGraph State with automatic message accumulation
class DepartmentQuery(TypedDict):
    department: str
    sub_query: str

class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    selected_department: str          # HR, IT, Finance, Marketing, Operations, Auto
    department_queries: List[DepartmentQuery] # List of {department, sub_query}
    classified_department: str        # Comma-separated string for UI display (e.g. "Marketing, Operations")
    retrieved_docs: List[Dict[str, Any]] # The retrieved context chunks across all target departments
    response: str                     # The generated answer

# Node 1: Classification Node (Sub-Query Decomposition)
def classify_query_node(state: AgentState) -> Dict[str, Any]:
    messages = state["messages"]
    selected_dept = state.get("selected_department", "Auto")
    
    # Get latest user query
    user_query = ""
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            user_query = msg.content
            break
            
    if not user_query:
        return {
            "department_queries": [],
            "classified_department": "None"
        }
        
    # If user explicitly selected a specific department from UI dropdown, search only that one
    if selected_dept in DEPARTMENTS:
        return {
            "department_queries": [{"department": selected_dept, "sub_query": user_query}],
            "classified_department": selected_dept
        }
        
    classification_prompt = f"""
    You are an AI query analyzer and router for ABC Solutions corporate knowledge base.
    Your task is to analyze the user's message, identify which company departments it asks about, and break it down into focused sub-queries for each department.
    
    Departments:
    - HR: Leave policies, parental leave, code of conduct, appraisals, employee dress code, termination, salary increments.
    - IT: Laptop/hardware allocation, password policy, VPN, remote security, software licenses, database access.
    - Finance: Payroll schedule, expense reimbursement, travel hotels/flights, reimbursement approvals, tax documents.
    - Marketing: Brand guidelines, logo usage, brand colors, social media guidelines, PR/media relations, sales collaterals.
    - Operations: Office hours, mail/packages/deliveries receipt, visitor badges, safety procedures, fire drills, meeting room bookings, facility maintenance.
    
    User Query: "{user_query}"
    
    Respond with ONLY a valid JSON list of objects with "department" and "query" keys.
    Example output format:
    [
      {{"department": "Marketing", "query": "primary brand colors of logo"}},
      {{"department": "Operations", "query": "where official mail and packages are received"}}
    ]
    
    If the message is a general greeting, thanks, or unrelated to company policies, return an empty JSON list: []
    Do not include any Markdown fences, explanations, or extra text outside the JSON.
    """
    
    try:
        response = llm.invoke([HumanMessage(content=classification_prompt)])
        content = response.content.strip()
        
        # Strip markdown fences if present
        if "```" in content:
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        content = content.strip()
        
        parsed = json.loads(content)
        valid_queries = []
        for item in parsed:
            if isinstance(item, dict) and item.get("department") in DEPARTMENTS and item.get("query"):
                valid_queries.append({
                    "department": item["department"],
                    "sub_query": item["query"]
                })
                
        if valid_queries:
            dept_names = list(dict.fromkeys([q["department"] for q in valid_queries]))
            display_str = ", ".join(dept_names)
        else:
            valid_queries = []
            display_str = "None"
            
    except Exception as e:
        print(f"Error parsing classification JSON: {e}")
        valid_queries = []
        display_str = "None"
        
    print(f"Query: '{user_query}' -> Resolved Sub-Queries: {valid_queries}")
    return {
        "department_queries": valid_queries,
        "classified_department": display_str
    }

# Node 2: Retrieval Node (Executes focused semantic search for each sub-query with its department filter)
def retrieve_node(state: AgentState) -> Dict[str, Any]:
    dept_queries = state.get("department_queries", [])
    messages = state["messages"]
    
    if not dept_queries or vector_store is None:
        return {"retrieved_docs": []}
        
    all_retrieved = []
    
    for item in dept_queries:
        dept = item["department"]
        sub_q = item["sub_query"]
        print(f"Executing semantic search in FAISS for '{sub_q}' filtered by department: {dept}")
        try:
            # Retrieve top 3 matching chunks for the focused sub-query in this department
            docs = vector_store.similarity_search(sub_q, k=3, filter={"department": dept})
            for doc in docs:
                all_retrieved.append({
                    "content": doc.page_content,
                    "metadata": doc.metadata
                })
            print(f"Retrieved {len(docs)} chunks from {dept}.")
        except Exception as e:
            print(f"Error during retrieval for department {dept}: {e}")
            
    return {"retrieved_docs": all_retrieved}

# Node 3: Generation Node
def generate_answer_node(state: AgentState) -> Dict[str, Any]:
    messages = state["messages"]
    classified_dept_str = state.get("classified_department", "None")
    retrieved_docs = state.get("retrieved_docs", [])
    
    user_query = ""
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            user_query = msg.content
            break
            
    context_str = ""
    if retrieved_docs:
        context_str = "\n\n".join([
            f"Source: {doc['metadata']['source']} (Dept: {doc['metadata']['department']})\nContent: {doc['content']}"
            for doc in retrieved_docs
        ])
        
    system_prompt = f"""
    You are "Antigravity Employee Assistant", a friendly and professional HR and corporate virtual assistant for ABC Solutions.
    Your job is to answer employee queries thoroughly using the conversation history and the retrieved department guidelines and policies provided below.
    
    Current Target Department(s): {classified_dept_str}
    
    Retrieved Knowledge Base Context:
    ---
    {context_str or "No direct department policy context was retrieved for this query."}
    ---
    
    Guidelines:
    1. If the user query contains multiple questions spanning different departments, address EACH question thoroughly and accurately using the relevant retrieved sections.
    2. Cite the source document (e.g. marketing_policy.pdf, operations_policy.pdf) for each section.
    3. If the context does not contain the answer for a specific topic, politely explain which department policy manual was searched and that no details were found on that topic. Do not invent information.
    4. Keep answers structured, clear, and easy to read using bullet points or section headers.
    """
    
    # Construct history to present to LLM (keep last 6 messages from PostgreSQL state memory)
    chat_history = [HumanMessage(content=system_prompt)]
    for msg in messages[-6:]:
        chat_history.append(msg)
        
    try:
        response = llm.invoke(chat_history)
        ai_msg = AIMessage(content=response.content)
        return {
            "messages": [ai_msg],
            "response": response.content
        }
    except Exception as e:
        print(f"Error in generation node: {e}")
        err_msg = f"I'm sorry, I encountered an error while processing your request. Error details: {str(e)}"
        return {
            "messages": [AIMessage(content=err_msg)],
            "response": err_msg
        }

# Build LangGraph
workflow = StateGraph(AgentState)

workflow.add_node("classify", classify_query_node)
workflow.add_node("retrieve", retrieve_node)
workflow.add_node("generate", generate_answer_node)

workflow.add_edge(START, "classify")
workflow.add_edge("classify", "retrieve")
workflow.add_edge("retrieve", "generate")
workflow.add_edge("generate", END)

# Compile Graph with PostgreSQL short-term memory checkpointer
graph = workflow.compile(checkpointer=checkpointer)

def run_agent(query: str, selected_department: str = "Auto", thread_id: str = "default_session") -> Dict[str, Any]:
    """
    Runs the LangGraph agent for a given query, persisting short-term memory in PostgreSQL under thread_id.
    """
    config = {"configurable": {"thread_id": thread_id}}
    
    input_state = {
        "messages": [HumanMessage(content=query)],
        "selected_department": selected_department,
        "department_queries": [],
        "classified_department": "None",
        "retrieved_docs": [],
        "response": ""
    }
    
    result = graph.invoke(input_state, config=config)
    return {
        "response": result["response"],
        "classified_department": result["classified_department"],
        "retrieved_docs": result["retrieved_docs"]
    }

def get_threads_list(limit: int = 40) -> List[Dict[str, Any]]:
    """
    Retrieves all past conversation threads from PostgreSQL checkpointer.
    """
    threads = []
    if pool is None:
        return threads

    try:
        with pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT thread_id, max(checkpoint_id) as latest
                    FROM checkpoints
                    GROUP BY thread_id
                    ORDER BY latest DESC
                    LIMIT %s
                """, (limit,))
                rows = cur.fetchall()

                for row in rows:
                    t_id = row[0]
                    try:
                        state = graph.get_state({"configurable": {"thread_id": t_id}})
                        msgs = state.values.get("messages", []) if state else []
                        if not msgs:
                            continue

                        # Extract title from the first human message
                        title = "Conversation"
                        for m in msgs:
                            if isinstance(m, HumanMessage):
                                title = m.content[:45] + ("..." if len(m.content) > 45 else "")
                                break

                        dept = state.values.get("classified_department", "Auto") if state else "Auto"
                        threads.append({
                            "thread_id": t_id,
                            "title": title,
                            "message_count": len(msgs),
                            "department": dept
                        })
                    except Exception as err:
                        print(f"Error fetching state for thread {t_id}: {err}")
                        continue
    except Exception as e:
        print(f"Error listing threads from PostgreSQL: {e}")

    return threads

def get_thread_history(thread_id: str) -> Dict[str, Any]:
    """
    Retrieves the complete message history and context for a specific thread_id.
    """
    try:
        state = graph.get_state({"configurable": {"thread_id": thread_id}})
        if not state or not state.values:
            return {
                "thread_id": thread_id,
                "messages": [],
                "retrieved_docs": [],
                "classified_department": "None",
                "selected_department": "Auto"
            }

        msgs = state.values.get("messages", [])
        formatted_msgs = []
        for m in msgs:
            role = "user" if isinstance(m, HumanMessage) else "assistant"
            formatted_msgs.append({
                "role": role,
                "content": m.content
            })

        return {
            "thread_id": thread_id,
            "messages": formatted_msgs,
            "retrieved_docs": state.values.get("retrieved_docs", []),
            "classified_department": state.values.get("classified_department", "None"),
            "selected_department": state.values.get("selected_department", "Auto")
        }
    except Exception as e:
        print(f"Error getting thread history for {thread_id}: {e}")
        return {
            "thread_id": thread_id,
            "messages": [],
            "retrieved_docs": [],
            "classified_department": "None",
            "selected_department": "Auto"
        }
