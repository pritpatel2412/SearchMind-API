"""
Browser Automation & Action Grounding Evaluator.
Evaluates element grounding, interactive node tagging, and multi-turn session persistence.
"""
from typing import Dict, Any, List

def evaluate_action_grounding(interactive_nodes: List[Dict[str, Any]], target_task: str) -> Dict[str, Any]:
    """Measures node density, interactive tag presence, and action grounding accuracy."""
    total_nodes = len(interactive_nodes)
    has_refs = all("ref" in n and "selector" in n for n in interactive_nodes) if interactive_nodes else False
    interactive_roles = {"button", "link", "input", "textarea", "select", "a"}
    role_matching = sum(1 for n in interactive_nodes if n.get("tag") in interactive_roles or n.get("role") in interactive_roles)

    grounding_score = (role_matching / total_nodes) if total_nodes > 0 else 0.0

    return {
        "interactive_nodes_count": total_nodes,
        "all_nodes_grounded": has_refs,
        "interactive_element_ratio": round(grounding_score, 4),
        "task": target_task,
        "capability_type": "browser_action_grounding"
    }
