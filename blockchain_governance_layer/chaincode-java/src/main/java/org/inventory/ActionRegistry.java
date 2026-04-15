package org.inventory;

import org.hyperledger.fabric.contract.Context;
import org.hyperledger.fabric.contract.ContractInterface;
import org.hyperledger.fabric.contract.annotation.Contract;
import org.hyperledger.fabric.contract.annotation.Transaction;
import org.hyperledger.fabric.shim.ledger.KeyValue;
import org.hyperledger.fabric.shim.ledger.QueryResultsIterator;
import java.util.ArrayList;
import java.util.List;

@Contract(name = "ActionRegistry")
public class ActionRegistry implements ContractInterface {

    @Transaction
    public void initLedger(Context ctx) {
        System.out.println("ActionRegistry Contract Initialized");
    }

    // Main function — saves approved action to ledger
    @Transaction
    public String recordAction(Context ctx, String agentId, String actionId, String params, String obsHash, String status) {
        String existing = ctx.getStub().getStringState(actionId);
        if (existing != null && !existing.isEmpty()) {
            return reject(ctx, "ACTION_ALREADY_EXISTS", agentId, actionId);
        }

        String record = String.format(
            "{\"agentId\":\"%s\",\"actionId\":\"%s\",\"params\":%s,\"obsHash\":\"%s\",\"status\":\"%s\"}",
            agentId, actionId, params, obsHash, status
        );

        ctx.getStub().putStringState(actionId, record);

        if (status.equals("APPROVED")) {
            ctx.getStub().setEvent("ActionApproved", record.getBytes());
        } else {
            ctx.getStub().setEvent("ActionRejected", record.getBytes());
        }
        return record;
    }

    // Query — retrieve a specific action
    @Transaction
    public String getAction(Context ctx, String actionId) {
        String record = ctx.getStub().getStringState(actionId);
        if (record == null || record.isEmpty()) {
            return String.format("{\"error\":\"ACTION_NOT_FOUND\",\"actionId\":\"%s\"}", actionId);
        }
        return record;
    }

    // NEW: Query — retrieve all actions matching a specific status
    @Transaction
    public String getActionsByStatus(Context ctx, String status) {
        List<String> results = new ArrayList<>();
        QueryResultsIterator<KeyValue> resultsIterator = ctx.getStub().getStateByRange("", "");

        for (KeyValue result : resultsIterator) {
            String record = result.getStringValue();
            if (record.contains("\"status\":\"" + status + "\"")) {
                results.add(record);
            }
        }
        return "[" + String.join(",", results) + "]";
    }

    // NEW: Invoke — update the status of an existing action
    @Transaction
    public String updateStatus(Context ctx, String actionId, String newStatus) {
        String record = ctx.getStub().getStringState(actionId);
        if (record == null || record.isEmpty()) {
            return reject(ctx, "ACTION_NOT_FOUND_FOR_UPDATE", "SYSTEM", actionId);
        }

        String updatedRecord = record.replaceAll("\"status\":\"[^\"]+\"", "\"status\":\"" + newStatus + "\"");
        ctx.getStub().putStringState(actionId, updatedRecord);
        ctx.getStub().setEvent("ActionStatusUpdated", updatedRecord.getBytes());
        
        return updatedRecord;
    }

    // Helper — emits rejection
    private String reject(Context ctx, String reason, String agentId, String actionId) {
        String result = String.format(
            "{\"status\":\"REJECTED\",\"reason\":\"%s\",\"agentId\":\"%s\",\"actionId\":\"%s\"}",
            reason, agentId, actionId
        );
        ctx.getStub().setEvent("ActionRejected", result.getBytes());
        return result;
    }
}