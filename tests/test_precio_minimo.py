"""Pruebas del precio más bajo visto (sin red)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import engines as E  # noqa: E402


def test_precio_mas_bajo_visto():
    assert E.low_price({}, 10.0)["low"] == 10.0
    assert E.low_price({"low": 8.0, "low_at": "a"}, 10.0) == {"low": 8.0, "low_at": "a"}
    assert E.low_price({"low": 12.0, "low_at": "a"}, 10.0)["low"] == 10.0
    assert E.low_price({}, None) == {}
