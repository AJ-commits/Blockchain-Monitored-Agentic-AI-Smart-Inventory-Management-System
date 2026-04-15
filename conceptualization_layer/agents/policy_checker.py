def run_inventory_policy_checker(proposed_plan):
    """
    Evaluates a proposed plan against strict, material-specific business rules.
    Prevents the AI from ordering catastrophic quantities of precious metals.
    """
    print("🛡️  Policy Checker: Validating proposed plan against Master Policy Matrix...")
    
    if not isinstance(proposed_plan, dict):
        return {"status": "Rejected", "feedback": "CRITICAL ERROR: Plan must be a JSON dictionary."}
    
    # --- 1. The Real-World Master Policy Matrix ---
    # Keys now PERFECTLY match the reset_warehouse.py database strings
    POLICY_MATRIX = {
        "Copper (Wiring)": {
            "max_qty_per_order": 500.0, 
            "max_cost_per_order": 10000.00
        },
        "Gold (Connectors)": {
            "max_qty_per_order": 50.0,    
            "max_cost_per_order": 50000.00
        },
        "Silver (Solder)": {
            "max_qty_per_order": 200.0, 
            "max_cost_per_order": 15000.00
        },
        "Palladium (Capacitors & Sensors)": {
            "max_qty_per_order": 50.0,     
            "max_cost_per_order": 20000.00
        }
    }
    
    ALLOWED_ACTIONS = ["order_stock", "hold"]
    
    action_type = proposed_plan.get("action")
    if action_type not in ALLOWED_ACTIONS:
        return {"status": "Rejected", "feedback": f"Action '{action_type}' is not permitted."}
        
    # --- THE HOLD BYPASS ---
    # If the AI decides everything is fine, we skip quantity/budget checks
    if action_type == "hold":
        safe_validated_plan = {
            "action": "hold",
            "material": proposed_plan.get("material", "None"),
            "quantity": 0.0,
            "cost": 0.0
        }
        print("✅ Policy Checker: 'Hold' action vetted and approved.")
        return {
            "status": "Approved",
            "feedback": "Hold action requires no budget validation.",
            "validated_plan": safe_validated_plan
        }
        
    material_name = proposed_plan.get("material")
    if material_name not in POLICY_MATRIX:
        return {"status": "Rejected", "feedback": f"Material '{material_name}' is not recognized in the approved supply matrix."}

    material_rules = POLICY_MATRIX[material_name]
    
    # --- 3. Secure Quantity & Budget Validation ---
    try:
        quantity = float(proposed_plan.get("quantity", 0.0))
        if quantity <= 0:
            return {"status": "Rejected", "feedback": "Quantity must be greater than zero for an order."}
            
        if quantity > material_rules["max_qty_per_order"]:
            return {"status": "Rejected", "feedback": f"Quantity ({quantity}) exceeds max limit for {material_name}."}
            
        cost = float(proposed_plan.get("cost", 0.0))
        if cost <= 0:
            return {"status": "Rejected", "feedback": "Cost must be greater than zero for an order."}
            
        if cost > material_rules["max_cost_per_order"]:
            return {"status": "Rejected", "feedback": f"Cost (${cost}) exceeds max budget for {material_name}."}
            
    except (ValueError, TypeError):
        return {"status": "Rejected", "feedback": "Quantity and Cost must be valid numbers."}
        
    # --- 4. Final Sanitization ---
    safe_validated_plan = {
        "action": action_type,
        "material": material_name,
        "quantity": quantity,
        "cost": cost
    }
    
    print(f"✅ Policy Checker: Plan to {action_type} {quantity} units of '{material_name}' rigorously vetted and approved.")
    return {
        "status": "Approved",
        "feedback": "Plan aligns with material-specific business policies.",
        "validated_plan": safe_validated_plan
    }