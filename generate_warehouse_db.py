import sqlite3
import pandas as pd
import os

def sync_database_to_csv():
    
    conn = sqlite3.connect('factory_master.db')
    cursor = conn.cursor()

    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY,
            material TEXT,
            current_stock REAL,
            min_required REAL
        )
    ''')


    cursor.execute("DELETE FROM inventory") 
    materials = [
        (1, 'Copper (Wiring & PCBs)', 42.5, 50.0),
        (2, 'Gold (Microchips & Connectors)', 1.8, 5.0),
        (3, 'Silver (Switches & Relays)', 14.2, 20.0),
        (4, 'Palladium (Capacitors & Sensors)', 0.5, 3.0),
        (5, 'Crude Oil (Casing Plastics & Freight)', 1100.0, 1500.0)
    ]
    cursor.executemany("INSERT INTO inventory VALUES (?,?,?,?)", materials)
    conn.commit()


    df = pd.read_sql_query("SELECT material, current_stock, min_required FROM inventory", conn)
    
    # This line ensures the folder exists before saving
    os.makedirs("perception_layer/data", exist_ok=True)
    
    csv_path = "perception_layer/data/internal_stock.csv"
    df.to_csv(csv_path, index=False)
    
    print(f"✅ Sync Complete: Factory Database exported to {csv_path}")
    conn.close()

if __name__ == "__main__":
    sync_database_to_csv()