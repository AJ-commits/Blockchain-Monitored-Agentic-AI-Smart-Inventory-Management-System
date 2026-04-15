import os
import json
import sys
import time
import sqlite3
from dotenv import load_dotenv
from openai import OpenAI

# Custom modular tools
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'tools'))
from blockchain_monitor import log_observation, submit_action, check_status
from perception_agent import run_perception_agent
from policy_checker import run_inventory_policy_checker

load_dotenv()

# Initialize Local AI Client (Connecting to llama-server on your RTX 3050)
client = OpenAI(base_url="http://localhost:8080/v1", api_key="sk-local-ai")

# =====================================================================
# 1. THE AI REASONING ENGINE (Local Qwen 2.5 7B)
# =====================================================================
def run_local_planner(current_state, previous_feedback=None):
    """Calls Local Qwen to reason over the stock data and propose a plan."""
    print("🧠 Planner: Querying Local Qwen Model for optimal action...")

    system_instruction = """
You are an autonomous supply chain agent. Analyze inventory and propose ONE restocking action.

CRITICAL RULES:
1. Output ONLY a single JSON dictionary. No lists, no arrays.
2. Calculate deficit for each item: deficit = min_required - current_stock
3. ONLY consider items where current_stock is STRICTLY LESS THAN min_required (deficit > 0).
4. If NO items have current_stock < min_required, output action "hold".
5. Pick the item with the HIGHEST deficit (most urgent).
6. Order quantity must be exactly: min_required - current_stock (to bring it to minimum).
7. Cost must be greater than 0.

Strict Schema:
{
    "action": "order_stock" or "hold",
    "material": "Exact string from the inventory list",
    "quantity": float,
    "cost": float
}

EXAMPLE: If Copper has current_stock=42.5 and min_required=50.0, deficit=7.5. Order 7.5 units.
EXAMPLE: If Palladium has current_stock=15.0 and min_required=3.0, deficit=-12.0. DO NOT order — it is fine.
"""

    user_prompt = f"Current Inventory State:\n{current_state}\n"
    if previous_feedback:
        user_prompt += f"\nCRITICAL: Your last plan was REJECTED by the Policy Checker. Feedback: {previous_feedback}. Fix your plan to comply with this policy."

    try:
        response = client.chat.completions.create(
            model="qwen-2.5-7b",
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.1
        )

        raw_text = response.choices[0].message.content.strip()

        # Robust parsing: Strip out markdown code blocks if Qwen adds them
        if raw_text.startswith("```json"):
            raw_text = raw_text[7:-3].strip()
        elif raw_text.startswith("```"):
            raw_text = raw_text[3:-3].strip()

        return json.loads(raw_text)
    except json.JSONDecodeError:
        print(f"❌ AI Output Error: Failed to parse valid JSON. Raw output:\n{raw_text}")
        return None
    except Exception as e:
        print(f"❌ Local AI Error: {e}")
        return None

# =====================================================================
# 2. THE TRUST LAYER (Hyperledger Fabric Monitor Module)
# =====================================================================
def log_to_hyperledger_fabric(validated_plan, obs_hash):
    """Sends the approved plan to Hyperledger Fabric via blockchain_monitor."""
    print("🔗 Blockchain: Submitting to Hyperledger Fabric...")

    action_id = f"restock_{validated_plan['material'].replace(' ', '_')}_{int(time.time())}"

    result = submit_action(
        agent_id="supervisor_agent",
        action_id=action_id,
        params={
            "material": validated_plan["material"],
            "quantity": validated_plan["quantity"],
            "cost": validated_plan["cost"]
        },
        obs_hash=obs_hash
    )

    if result["status"] == "APPROVED":
        print(f"✅ Blockchain: Action {action_id} recorded on ledger!")
        return True
    else:
        print(f"❌ Blockchain Error: {result.get('reason', 'Unknown error')}")
        return False

# =====================================================================
# 3. UPDATE LOCAL DATABASE AFTER ORDER
# =====================================================================
def update_stock_after_order(material: str, quantity: float):
    """
    Updates SQLite database after blockchain-approved order.
    This makes the chart update in the frontend.
    """
    DB_PATH = "/home/aayush/Desktop/Agentic_Blockchain_BMAI_System/factory_master.db"

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE inventory
            SET stock_level = stock_level + ?
            WHERE material = ?
        """, (quantity, material))
        conn.commit()
        rows_affected = cursor.rowcount
        conn.close()

        if rows_affected > 0:
            print(f"✅ Database: Stock updated — {material} +{quantity} units")
            return True
        else:
            print(f"❌ Database: Material '{material}' not found in inventory table")
            return False

    except Exception as e:
        print(f"❌ Database Error: {e}")
        return False

# =====================================================================
# 4. THE MAIN SUPERVISOR LOOP
# =====================================================================
def run_supervisor(max_retries=3):
    print("🚀 SUPERVISOR: Initializing Trusted Agentic Pipeline (Offline Mode)...\n")

    # Step 1: Perceive
    current_state = run_perception_agent()
    if "ERROR" in current_state:
        print(f"🚨 Pipeline halted: {current_state}")
        return

    # Log observation to blockchain
    obs_result = log_observation("obs_001", {"state": current_state})
    obs_hash = obs_result["obsHash"]
    print(f"🔗 Blockchain: Observation logged with hash {obs_hash[:16]}...")

    feedback = None

    # Step 2: Reason & Validate Loop
    for attempt in range(1, max_retries + 1):
        print(f"\n--- ATTEMPT {attempt} ---")

        # A. Planner
        proposed_plan = run_local_planner(current_state, feedback)
        if not proposed_plan:
            print("🚨 Fatal error with LLM generation. Halting.")
            break

        print(f"   -> Proposed Plan: {json.dumps(proposed_plan, indent=2)}")

        # B. Policy Checker
        policy_result = run_inventory_policy_checker(proposed_plan)

        # C. Routing
        if policy_result["status"] == "Approved":
            final_plan = policy_result["validated_plan"]
            print("\n✅ SUPERVISOR: Plan securely vetted and approved.")

            # Step 3: Log to Blockchain
            log_to_hyperledger_fabric(final_plan, obs_hash)

            # Step 4: Update local database so chart reflects the order
            update_stock_after_order(final_plan["material"], final_plan["quantity"])

            print("🎉 Pipeline Execution Complete.")
            return True

        else:
            feedback = policy_result["feedback"]
            print(f" SUPERVISOR: Plan Rejected. Error: '{feedback}'")
            print("   -> Routing feedback back to Local AI for next attempt.")

    print("\n🚨 SUPERVISOR: Max retries exhausted. Human intervention required.")
    return False

if __name__ == "__main__":
    run_supervisor()