import pandas as pd
import sqlite3
import os

DB_PATH = "/home/aayush/Desktop/Agentic_Blockchain_BMAI_System/factory_master.db"

def run_perception_agent():
    print("👁️  Perception Agent: Scanning live database...")

    try:
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query("SELECT * FROM inventory", conn)
        conn.close()

        # Low-level integrity check (Bulletproofed)
        stock_col = 'stock_level'
        
        # Make sure the column actually exists before checking it
        if stock_col in df.columns:
            if (df[stock_col] < 0).any():
                print("⚠️ INTEGRITY WARNING: Negative stock values detected!")
        else:
            print(f"⚠️ SCHEMA WARNING: '{stock_col}' column not found in database!")

        observation_state = df.to_string(index=False)
        print("✅ Perception Agent: Live data fetched from database.")
        return observation_state

    except Exception as e:
        return f"ERROR: Perception Agent failed to read database: {e}"

if __name__ == "__main__":
    state = run_perception_agent()
    print(f"\nState passed to next layer:\n{state}")