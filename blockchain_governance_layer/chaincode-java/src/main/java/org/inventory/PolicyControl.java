package org.inventory;

import org.hyperledger.fabric.contract.Context;
import org.hyperledger.fabric.contract.ContractInterface;
import org.hyperledger.fabric.contract.annotation.Contract;
import org.hyperledger.fabric.contract.annotation.Transaction;

@Contract(name = "PolicyControl")
public class PolicyControl implements ContractInterface {

    // Whitelisted agents — only these can submit actions
    private static final String[] WHITELISTED_AGENTS = {
        "supervisor_agent",
        "planner_agent",
        "policy_checker_agent"
    };

    // Max quantity allowed in a single restock action
    private static final int MAX_QUANTITY = 1000;

    // Max budget allowed per action
    private static final double MAX_BUDGET = 50000.0;

    @Transaction
    public void initLedger(Context ctx) {
        System.out.println("PolicyControl Contract Initialized");
    }

    // Main function — checks agent whitelist + safety bounds
    @Transaction
    public String checkPolicy(Context ctx,
                               String agentId,
                               String actionId,
                               String quantity,
                               String budget) {

        // Step 1: Is agent whitelisted? (Algorithm 1 - Step 1)
        if (!isWhitelisted(agentId)) {
            return reject(ctx, "UNAUTHORIZED_AGENT", agentId, actionId);
        }

        // Step 2: Parse quantity and budget
        int qty;
        double bgt;
        try {
            qty = Integer.parseInt(quantity);
            bgt = Double.parseDouble(budget);
        } catch (NumberFormatException e) {
            return reject(ctx, "INVALID_PARAM_FORMAT", agentId, actionId);
        }

        // Step 3: Check safety bounds (Algorithm 1 - Step 2)
        if (qty <= 0 || qty > MAX_QUANTITY) {
            return reject(ctx, "QUANTITY_OUT_OF_BOUNDS", agentId, actionId);
        }
        if (bgt <= 0 || bgt > MAX_BUDGET) {
            return reject(ctx, "BUDGET_OUT_OF_BOUNDS", agentId, actionId);
        }

        // Step 4: All checks passed
        String result = String.format(
            "{\"status\":\"COMPLIANT\",\"agentId\":\"%s\",\"actionId\":\"%s\",\"quantity\":%s,\"budget\":%s}",
            agentId, actionId, quantity, budget
        );
        ctx.getStub().setEvent("PolicyPassed", result.getBytes());
        return result;
    }

    // Helper — checks if agentId is in whitelist
    private boolean isWhitelisted(String agentId) {
        for (String agent : WHITELISTED_AGENTS) {
            if (agent.equals(agentId)) return true;
        }
        return false;
    }

    // Helper — emits rejection event and returns error JSON
    private String reject(Context ctx, String reason, String agentId, String actionId) {
        String result = String.format(
            "{\"status\":\"REJECTED\",\"reason\":\"%s\",\"agentId\":\"%s\",\"actionId\":\"%s\"}",
            reason, agentId, actionId
        );
        ctx.getStub().setEvent("PolicyFailed", result.getBytes());
        return result;
    }
}