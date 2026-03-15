"""Shared response helpers for agent tools."""

import json


def success_response(data: dict, msg: str = "") -> str:
    """Serialize a successful tool response to JSON."""
    payload: dict = {"success": True}
    if msg:
        payload["message"] = msg
    payload["data"] = data
    return json.dumps(payload, ensure_ascii=False)


def error_response(msg: str) -> str:
    """Serialize an error tool response to JSON."""
    return json.dumps({"success": False, "message": msg}, ensure_ascii=False)
