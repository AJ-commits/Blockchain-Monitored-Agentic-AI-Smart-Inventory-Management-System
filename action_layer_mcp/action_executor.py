import asyncio
import sys
import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Link to the Fabric governance tools
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from conceptualization_layer.tools.blockchain_monitor import query_pending_actions, update_action_status

async def process_approved_actions(session: ClientSession):
    """Scans the ledger and asks the MCP Server to execute approved actions."""
    
    # Fabric calls are synchronous, so we run them normally
    pending_actions = query_pending_actions(status="APPROVED")
    
    if not pending_actions:
        return

    for action_data in pending_actions:
        tx_id = action_data.get('actionId')
        params = action_data.get('params', {})
        material = params.get('material')
        qty = params.get('quantity')
        cost = params.get('cost')
        
        print(f"\n🚀 [Action Executor] Found APPROVED TX: {tx_id}")
        print(f"🔌 [Action Executor] Requesting MCP Server to execute tool...")
        
        # Request the MCP Server to execute the tool
        result = await session.call_tool("execute_restock_order", arguments={
            "material_name": material,
            "quantity": qty,
            "cost": cost
        })
        
        # Parse the MCP response
        response_text = result.content[0].text
        print(f"   [MCP Server Response] {response_text}")
        
        if response_text.startswith("SUCCESS"):
            print(f"🔒 [Action Executor] Confirming COMPLETED on ledger for TX: {tx_id}")
            update_action_status(tx_id, new_status="COMPLETED")
        else:
            print(f"❌ [Action Executor] Execution failed. Marking as FAILED.")
            update_action_status(tx_id, new_status="FAILED_EXECUTION")

async def main():
    print("🤖 Action Layer Client Online. Initializing MCP Server connection...")
    
    # Define how to start the external server
    server_script = os.path.join(os.path.dirname(__file__), "mcp_connectors", "sqlite_server.py")
    server_params = StdioServerParameters(
        command="python", # Use your current python environment
        args=[server_script]
    )

    # Connect to the MCP Server via stdio
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print("✅ Connected to MCP Inventory Server.")
            print("📡 Listening to Hyperledger Fabric...")
            
            try:
                while True:
                    await process_approved_actions(session)
                    await asyncio.sleep(5)
            except asyncio.CancelledError:
                print("\n🛑 Action Layer shutting down.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass