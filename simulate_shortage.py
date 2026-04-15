import sqlite3
import pandas as pd
import os
import sys

BASE_DIR = "/home/aayush/Desktop/Agentic_Blockchain_BMAI_System"
DB_PATH = os.path.join(BASE_DIR, "factory_master.db")
CSV_PATH = os.path.join(BASE_DIR, "perception_layer", "data", "internal_stock.csv")

# --- STATE 1: OPTIMAL WAREHOUSE (100% Health) ---
optimal_data = [
    {"material": "Palladium (Capacitors & Sensors)", "stock_level": 100.0, "min_required": 50.0},
    {"material": "Copper (Wiring)", "stock_level": 500.0, "min_required": 200.0},
    {"material": "Gold (Connectors)", "stock_level": 50.0, "min_required": 20.0},
    {"material": "Silver (Solder)", "stock_level": 250.0, "min_required": 100.0},
    {"material": "Crude Oil (Casing Plastics)", "stock_level": 10000.0, "min_required": 5000.0}
]

# --- STATE 2: TOTAL BLACKOUT (Every item is critically low) ---
shortage_data = [
    {"material": "Palladium (Capacitors & Sensors)", "stock_level": 12.0, "min_required": 50.0},  # 🔴 CRITICAL (Needs 50)
    {"material": "Copper (Wiring)", "stock_level": 45.0, "min_required": 200.0},                  # 🔴 CRITICAL (Needs 200)
    {"material": "Gold (Connectors)", "stock_level": 4.0, "min_required": 20.0},                  # 🔴 CRITICAL (Needs 20)
    {"material": "Silver (Solder)", "stock_level": 30.0, "min_required": 100.0},                  # 🔴 CRITICAL (Needs 100)
    {"material": "Crude Oil (Casing Plastics)", "stock_level": 800.0, "min_required": 5000.0}     # 🔴 CRITICAL (Needs 5000)
]

def reset_factory(mode="optimal"):
    print(f"🔄 Initiating Factory Reset [Mode: {mode.upper()}]...")
    target_data = shortage_data if mode == "shortage" else optimal_data
    
    # --- 1. BUILD SQLITE (With the min_required column for Streamlit) ---
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS inventory")
    
    # Creating the table with all 3 columns so the UI can read the minimums
    cursor.execute("CREATE TABLE inventory (material TEXT PRIMARY KEY, stock_level REAL, min_required REAL)")
    
    db_records = [(row["material"], row["stock_level"], row["min_required"]) for row in target_data]
    cursor.executemany("INSERT INTO inventory (material, stock_level, min_required) VALUES (?, ?, ?)", db_records)
    conn.commit()
    conn.close()
    print(f"✅ SQLite Database wiped and set to {mode.upper()} levels.")

    # --- 2. OVERWRITE THE AI'S CSV SAFELY ---
    df = pd.DataFrame(target_data)
    
    # Rename the column so the AI's Qwen brain reads 'current_stock'
    df = df.rename(columns={"stock_level": "current_stock"}) 
    
    os.makedirs(os.path.dirname(CSV_PATH), exist_ok=True)
    df.to_csv(CSV_PATH, index=False)
    print(f"✅ Perception CSV synced. The AI now sees the {mode.upper()} state.")

if __name__ == "__main__":
    chosen_mode = "optimal"
    if len(sys.argv) > 1 and sys.argv[1].lower() in ["shortage", "optimal"]:
        chosen_mode = sys.argv[1].lower()
    reset_factory(chosen_mode)