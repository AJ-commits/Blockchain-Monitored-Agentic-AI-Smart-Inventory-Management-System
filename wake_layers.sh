#!/bin/bash

echo "⚡ Waking up All Layers..."

PROJECT_ROOT="$HOME/Desktop/Agentic_Blockchain_BMAI_System"

# 1. Environment Setup
echo "🔧 Setting up environment..."
source "$PROJECT_ROOT/venv/bin/activate"
source "$PROJECT_ROOT/set_fabric_env.sh"

# 2. Cleanup old processes to prevent conflicts
echo "🧹 Cleaning up old processes..."
pkill -f "sqlite_server.py"
pkill -f "action_executor.py"
pkill -f "streamlit"
sleep 1

# 3. Launch MCP SQLite Server (Layer 4 - MCP)
echo "🗄️  Starting MCP SQLite Server..."
python "$PROJECT_ROOT/action_layer_mcp/sqlite_server.py" > "$PROJECT_ROOT/mcp.log" 2>&1 &
sleep 2

# 4. Launch Blockchain Executor (Layer 4 - Action)
echo "⛓️  Starting Blockchain Executor..."
python "$PROJECT_ROOT/action_layer_mcp/action_executor.py" > "$PROJECT_ROOT/executor.log" 2>&1 &
sleep 2

# 5. Launch Streamlit Frontend (Layer 5)
echo "🖥️  Launching Frontend Dashboard..."
streamlit run "$PROJECT_ROOT/frontend/app.py" > "$PROJECT_ROOT/streamlit.log" 2>&1 &
sleep 2

echo ""
echo "✅ All Layers are LIVE!"
echo ""
echo "📋 Monitor logs:"
echo "   MCP Server:  tail -f $PROJECT_ROOT/mcp.log"
echo "   Executor:    tail -f $PROJECT_ROOT/executor.log"
echo "   Streamlit:   tail -f $PROJECT_ROOT/streamlit.log"
echo ""
echo "🌐 Open browser at: http://localhost:8501"