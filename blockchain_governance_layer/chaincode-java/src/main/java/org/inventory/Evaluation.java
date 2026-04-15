package org.inventory;

import org.hyperledger.fabric.contract.Context;
import org.hyperledger.fabric.contract.ContractInterface;
import org.hyperledger.fabric.contract.annotation.Contract;
import org.hyperledger.fabric.contract.annotation.Default;
import org.hyperledger.fabric.contract.annotation.Transaction;

@Contract(name = "Evaluation")
@Default
public class Evaluation implements ContractInterface {

    @Transaction
    public void initLedger(Context ctx) {
        System.out.println("Evaluation Contract Initialized");
    }

    @Transaction
    public String evaluateAction(Context ctx,
                                  String agentId,
                                  String actionId,
                                  String params,
                                  String obsHash) {

        if (isNullOrEmpty(agentId)) {
            return reject(ctx, "MISSING_AGENT_ID", agentId, actionId);
        }
        if (isNullOrEmpty(actionId)) {
            return reject(ctx, "MISSING_ACTION_ID", agentId, actionId);
        }
        if (isNullOrEmpty(params)) {
            return reject(ctx, "MISSING_PARAMS", agentId, actionId);
        }
        if (isNullOrEmpty(obsHash)) {
            return reject(ctx, "MISSING_OBS_HASH", agentId, actionId);
        }
        if (obsHash.length() < 8) {
            return reject(ctx, "INVALID_OBS_HASH", agentId, actionId);
        }

        String result = String.format(
            "{\"status\":\"VALID\",\"agentId\":\"%s\",\"actionId\":\"%s\"}",
            agentId, actionId
        );
        ctx.getStub().setEvent("EvaluationPassed", result.getBytes());
        return result;
    }

    private boolean isNullOrEmpty(String value) {
        return value == null || value.trim().isEmpty();
    }

    private String reject(Context ctx, String reason, String agentId, String actionId) {
        String result = String.format(
            "{\"status\":\"INVALID\",\"reason\":\"%s\",\"agentId\":\"%s\",\"actionId\":\"%s\"}",
            reason, agentId, actionId
        );
        ctx.getStub().setEvent("EvaluationFailed", result.getBytes());
        return result;
    }
}