import subprocess
import hashlib
import json
import os
from datetime import datetime

# ─── Connection Settings ───────────────────────────────────────────────────────
TEST_NETWORK = os.path.expanduser("~/fabric-samples/test-network")
ORDERER_CA = f"{TEST_NETWORK}/organizations/ordererOrganizations/example.com/orderers/orderer.example.com/msp/tlscacerts/tlsca.example.com-cert.pem"
ORG1_TLS = f"{TEST_NETWORK}/organizations/peerOrganizations/org1.example.com/peers/peer0.org1.example.com/tls/ca.crt"
ORG2_TLS = f"{TEST_NETWORK}/organizations/peerOrganizations/org2.example.com/peers/peer0.org2.example.com/tls/ca.crt"
ORG1_MSP = f"{TEST_NETWORK}/organizations/peerOrganizations/org1.example.com/users/Admin@org1.example.com/msp"

CHANNEL_NAME = "mychannel"
CHAINCODE_NAME = "inventory"

def get_env():
    env = os.environ.copy()
    env["FABRIC_CFG_PATH"] = os.path.expanduser("~/fabric-samples/config/")
    env["CORE_PEER_TLS_ENABLED"] = "true"
    env["CORE_PEER_LOCALMSPID"] = "Org1MSP"
    env["CORE_PEER_TLS_ROOTCERT_FILE"] = ORG1_TLS
    env["CORE_PEER_MSPCONFIGPATH"] = ORG1_MSP
    env["CORE_PEER_ADDRESS"] = "localhost:7051"
    env["PATH"] = os.path.expanduser("~/fabric-samples/bin") + ":" + env["PATH"]
    return env

def hash_data(data: dict) -> str:
    data_str = json.dumps(data, sort_keys=True)
    return hashlib.sha256(data_str.encode()).hexdigest()

def log_observation(observation_id: str, metadata: dict) -> dict:
    obs_hash = hash_data(metadata)
    return {
        "status": "LOGGED",
        "observationId": observation_id,
        "obsHash": obs_hash,
        "timestamp": datetime.now().isoformat()
    }

def submit_action(agent_id: str, action_id: str, params: dict, obs_hash: str) -> dict:
    cmd = [
        "peer", "chaincode", "invoke",
        "-o", "localhost:7050",
        "--ordererTLSHostnameOverride", "orderer.example.com",
        "--tls", "--cafile", ORDERER_CA,
        "-C", CHANNEL_NAME, "-n", CHAINCODE_NAME,
        "--peerAddresses", "localhost:7051", "--tlsRootCertFiles", ORG1_TLS,
        "--peerAddresses", "localhost:9051", "--tlsRootCertFiles", ORG2_TLS,
        "-c", json.dumps({
            "function": "ActionRegistry:recordAction",
            "Args": [agent_id, action_id, json.dumps(params), obs_hash, "APPROVED"]
        })
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, env=get_env())
    if result.returncode == 0:
        return {"status": "APPROVED", "actionId": action_id, "agentId": agent_id}
    return {"status": "ERROR", "reason": result.stderr, "actionId": action_id}

def check_status(action_id: str) -> dict:
    cmd = [
        "peer", "chaincode", "query",
        "-C", CHANNEL_NAME, "-n", CHAINCODE_NAME,
        "--peerAddresses", "localhost:7051", "--tlsRootCertFiles", ORG1_TLS,
        "-c", json.dumps({"function": "ActionRegistry:getAction", "Args": [action_id]})
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, env=get_env())
    if result.returncode == 0:
        return json.loads(result.stdout)
    return {"status": "ERROR", "reason": result.stderr}

# NEW: Fetch all actions waiting to be executed
def query_pending_actions(status="APPROVED") -> list:
    cmd = [
        "peer", "chaincode", "query",
        "-C", CHANNEL_NAME, "-n", CHAINCODE_NAME,
        "--peerAddresses", "localhost:7051", "--tlsRootCertFiles", ORG1_TLS,
        "-c", json.dumps({"function": "ActionRegistry:getActionsByStatus", "Args": [status]})
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, env=get_env())
    if result.returncode == 0:
        if not result.stdout.strip():
            return []
        try:
            return json.loads(result.stdout)
        except json.JSONDecodeError:
            return []
    return []

# NEW: Update action to COMPLETED after database update
def update_action_status(action_id: str, new_status: str) -> bool:
    cmd = [
        "peer", "chaincode", "invoke",
        "-o", "localhost:7050",
        "--ordererTLSHostnameOverride", "orderer.example.com",
        "--tls", "--cafile", ORDERER_CA,
        "-C", CHANNEL_NAME, "-n", CHAINCODE_NAME,
        "--peerAddresses", "localhost:7051", "--tlsRootCertFiles", ORG1_TLS,
        "--peerAddresses", "localhost:9051", "--tlsRootCertFiles", ORG2_TLS,
        "-c", json.dumps({
            "function": "ActionRegistry:updateStatus",
            "Args": [action_id, new_status]
        })
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, env=get_env())
    return result.returncode == 0