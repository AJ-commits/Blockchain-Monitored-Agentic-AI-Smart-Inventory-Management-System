
''' I have hardcoded the actual router file function in supervisor because, In the research paper, the authors used a LangChain "Router" because they were building a purely academic, fully autonomous AI. A Router Chain uses an LLM to guess what it should do next. It reads the data and thinks, "Hmm, should I use the Perception tool, or the Policy tool?"

I hardcoded the Supervisor instead:
Using an LLM to route traffic is slow, expensive, and prone to hallucination. In a real-world production environment, we already know the exact path the data must take: Perceive → Plan → Check Policy → Log to Blockchain.

By hardcoding the supervisor.py, we ripped out the slow LLM "guessing" phase and replaced it with a lightning-fast, deterministic pipeline. You get the exact same result as the research paper, but with zero chance of the AI getting lost in its own loop.

hence this piece of code here is just for reference as per the research paper..'''

import os
from agents.perception_agent import run_perception_agent
from agents.planner import run_planner_agent

def execute_reasoning_pipeline():
    print(" BMAI Router Chain: Initializing Multi-Agent Pipeline...\n")

    # 1. The Real Perception Phase
    observation_state = run_perception_agent()
    
    # If Perception fails (e.g., missing CSV), stop the whole pipeline
    if "ERROR" in observation_state:
        print(f"\nPipeline Halted: {observation_state}")
        return

    print("\n Routing Real Data to Planner\n")

    # 2. The Real Planning Phase
    # We pass the actual live data string straight into the Planner's brain
    proposal = run_planner_agent(observation_state)
    
    print("\n--- FINAL PLANNER PROPOSALS ---")
    print(proposal)
    print("----------------------------------")

if __name__ == "__main__":
    execute_reasoning_pipeline()