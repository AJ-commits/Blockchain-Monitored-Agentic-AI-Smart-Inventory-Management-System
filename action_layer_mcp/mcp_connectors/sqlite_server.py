from mcp.server.fastmcp import FastMCP
import sqlite3
import pandas as pd
import os
import sys

# 1. Initialize the MCP Server
mcp = FastMCP("Inventory_Database_Server")

# Target exact absolute paths
BASE_DIR = "/home/aayush/Desktop/Agentic_Blockchain_BMAI_System"
DB_PATH = os.path.join(BASE_DIR, "factory_master.db")
CSV_PATH = os.path.join(BASE_DIR, "perception_layer", "data", "internal_stock.csv")

@mcp.tool()
def execute_restock_order(material_name: str, quantity: float, cost: float) -> str:
    """Executes a blockchain-approved order, updating SQLite and syncing the CSV safely."""
    
    if not os.path.exists(DB_PATH):
        return f"CRITICAL ERROR: Master DB not found at {DB_PATH}."

    # If the action is "hold", no quantities need to change, but we return success.
    if quantity == 0.0:
        return f"SUCCESS: 'Hold' action executed. No database changes required for {material_name}."

    conn = None
    try:
        # --- 1. UPDATE THE SQLITE DATABASE ---
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        search_term = material_name.split()[0] + "%" 
        
        # STRICT RULE: SQLite uses 'stock_level'
        cursor.execute("SELECT material, stock_level FROM inventory WHERE material LIKE ?", (search_term,))
        result = cursor.fetchone()
        
        if result:
            actual_db_name = result[0]
            new_stock = result[1] + quantity
            # STRICT RULE: SQLite uses 'stock_level'
            cursor.execute("UPDATE inventory SET stock_level = ? WHERE material = ?", (new_stock, actual_db_name))
            msg = f"Updated '{actual_db_name}' to {new_stock}."
        else:
            cursor.execute("INSERT INTO inventory (material, stock_level) VALUES (?, ?)", (material_name, quantity))
            msg = f"Inserted new material: '{material_name}'."
            
        conn.commit()

        # --- 2. SURGICAL CSV SYNC ---
        try:
            csv_df = pd.read_csv(CSV_PATH)
            
            mask = csv_df['material'].str.contains(material_name.split()[0], regex=False, na=False)
            
            if mask.any():
                # STRICT RULE: CSV uses 'current_stock'
                csv_df.loc[mask, 'current_stock'] += quantity
            else:
                new_row = pd.DataFrame([{'material': material_name, 'current_stock': quantity, 'min_required': 50.0}])
                csv_df = pd.concat([csv_df, new_row], ignore_index=True)
                
            csv_df.to_csv(CSV_PATH, index=False)
            sync_msg = "(CSV Synced)"
        except Exception as e:
            sync_msg = f"(CSV Sync FAILED: {str(e)})"

        return f"SUCCESS: {msg} {sync_msg}"
        
    except sqlite3.Error as e:
        return f"Database failure: {str(e)}"
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    print("Starting MCP Inventory Server...", file=sys.stderr)
    mcp.run()