"""Decisões locais para um adaptador futuro. O pacote vem de context.handoff."""

from .local import Invalid
from .policy import json_data


BINDING = ("schema", "task", "attempt", "to", "revision", "cursor")


def route(packet, complexity, risk):
    if complexity not in ("simple", "complex") or risk not in ("low", "medium", "high", "critical"):
        raise Invalid("invalid_routing_policy")
    if packet["state"] != "running" or not packet["current"] or packet["more"]:
        return "refresh"
    if risk in ("high", "critical"):
        return "human"
    return "local" if complexity == "simple" and risk == "low" else "remote-review"


def assess(packet, payload, verified):
    """Compara resposta externa com handoff atual e oráculo independente do operador."""
    if packet["state"] != "running" or not packet["current"] or packet["more"]:
        return "refresh"
    if type(payload) is not bytes or len(payload) > 16384:
        return "review"
    try:
        reply = json_data(payload)
    except ValueError:
        return "review"
    if type(reply) is not dict or set(reply) != {*BINDING, "status", "criteria"}:
        return "review"
    if any(type(reply[k]) is not type(packet[k]) or reply[k] != packet[k] for k in BINDING):
        return "refresh"
    if reply["status"] == "limit" and reply["criteria"] == []:
        return "paused"
    ids = sorted(packet["task_data"]["criteria"])
    if (reply["status"] != "ready" or reply["criteria"] != ids or type(verified) is not dict
            or set(verified) != set(ids)
            or not all(verified[k] is True for k in ids)):
        return "review"
    return "verified"


def reference(provider, payload, approved):
    """Uma sugestão só seleciona uma referência já autorizada pelo operador."""
    if provider not in ("context7", "graphify", "openviking", "code-review"):
        raise Invalid("unknown_provider")
    if type(payload) is not bytes or len(payload) > 4096:
        raise Invalid("invalid_reference")
    obj = json_data(payload)
    if (type(obj) is not dict or set(obj) != {"ref"} or type(obj["ref"]) is not str
            or obj["ref"] not in approved):
        raise Invalid("invalid_reference")
    return obj["ref"]
