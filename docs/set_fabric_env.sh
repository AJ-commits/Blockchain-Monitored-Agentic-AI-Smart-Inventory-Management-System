#!/bin/zsh
# How to run:- source set_fabric_env.sh
# Hyperledger Fabric BMAI Project Variables
export FABRIC_CFG_PATH=$HOME/fabric-samples/config/
export PATH=$HOME/fabric-samples/bin:$PATH
export CORE_PEER_TLS_ENABLED=true
export CORE_PEER_LOCALMSPID="Org1MSP"
export CORE_PEER_TLS_ROOTCERT_FILE=$HOME/fabric-samples/test-network/organizations/peerOrganizations/org1.example.com/peers/peer0.org1.example.com/tls/ca.crt
export CORE_PEER_MSPCONFIGPATH=$HOME/fabric-samples/test-network/organizations/peerOrganizations/org1.example.com/users/Admin@org1.example.com/msp
export CORE_PEER_ADDRESS="localhost:7051"

echo "✅ Hyperledger Fabric Environment Variables Loaded for Org1!"