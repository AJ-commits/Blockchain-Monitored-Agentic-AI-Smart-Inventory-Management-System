import yfinance as yf
import pandas as pd

def fetch_live_materials_pricing():
    print("Sensing external market: Fetching live electronics commodity prices...\n")
    
    # Expanded list of highly liquid materials used in hardware manufacturing
    target_materials = {
        "Copper (Wiring & PCBs)": "HG=F",
        "Gold (Microchips & Connectors)": "GC=F",
        "Silver (Switches & Relays)": "SI=F",
        "Palladium (Capacitors & Sensors)": "PA=F",
        "Crude Oil (Casing Plastics & Freight)": "CL=F"
    }
    
    inventory_data = []
    
    try:
        for material_name, ticker_symbol in target_materials.items():
            # Fetch the live ticker data
            ticker = yf.Ticker(ticker_symbol)
            todays_data = ticker.history(period="1d")
            
            if not todays_data.empty:
                current_price = todays_data['Close'].iloc[-1]
                
                inventory_data.append({
                    "Material": material_name,
                    "Ticker": ticker_symbol,
                    "Live_Market_Price": f"${current_price:,.2f}",
                    "Status": "Live Feed Active"
                })
            else:
                 inventory_data.append({
                    "Material": material_name,
                    "Ticker": ticker_symbol,
                    "Live_Market_Price": "N/A",
                    "Status": "Market Closed/Error"
                })
                
        df = pd.DataFrame(inventory_data)
        print("✅ Successfully extracted live global materials data:\n")
        print(df.to_string(index=False))
        return df
        
    except Exception as e:
        print(f"❌ Failed to connect to live market: {e}")
        return None

if __name__ == "__main__":
    fetch_live_materials_pricing()