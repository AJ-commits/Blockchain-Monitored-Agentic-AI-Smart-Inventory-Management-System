import os
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI

def run_planner_agent(observation_state: str) -> str:
    print("🧠 Planner Agent: Analyzing observations to generate candidate actions...")
    
    # The Brain: Pointed to your local llama.cpp server
    llm = ChatOpenAI(
        base_url="http://localhost:8080/v1", 
        api_key="sk-local-no-key-required",  
        temperature=0.0
    )
    
    template = """
    You are the Planner Agent for a manufacturing supply chain.
    
    CURRENT WAREHOUSE OBSERVATION:
    {observation}
    
    YOUR TASK:
    Analyze the stock levels. If 'stock_level' is strictly less than 'min_required', you MUST order enough to reach at least the minimum.
    If all stock is sufficient, the action is "hold".
    
    CRITICAL RULES:
    1. Output ONLY valid, raw JSON. Do not use markdown formatting (e.g. no ```json).
    2. Do not use mathematical formulas in the JSON (e.g. use "35.0", never "50.0 - 15.0").
    3. Use the exact material names as they appear in the observation.
    
    EXPECTED JSON FORMAT:
    {{
        "action": "order_stock",  // use "hold" if no stock is needed
        "material": "Exact Material Name",
        "quantity": 35.0,         // float, use 0.0 if holding
        "cost": 100.0             // float, use 0.0 if holding
    }}
    """
    
    prompt = PromptTemplate(template=template, input_variables=["observation"])
    chain = prompt | llm
    
    try:
        response = chain.invoke({"observation": observation_state})
        proposal = response.content.strip()
        print("✅ Planner Agent: Action proposals drafted successfully.")
        return proposal
    except Exception as e:
        return f"ERROR: Planner Agent failed to generate proposal: {e}"