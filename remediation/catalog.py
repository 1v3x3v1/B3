REMEDIATION_CATALOG = {
    "high_error_rate": [
        {"action": "rollback_deployment", "requires_approval": True},
        {"action": "restart_pod", "requires_approval": False},
    ],
    "high_latency": [
        {"action": "scale_up", "requires_approval": False},
        {"action": "enable_circuit_breaker", "requires_approval": True},
    ],
}

def is_allowed(action_name, incident_type):
    allowed = [a["action"] for a in REMEDIATION_CATALOG.get(incident_type, [])]
    return action_name in allowed

def get_actions(incident_type):
    return REMEDIATION_CATALOG.get(incident_type, [])
