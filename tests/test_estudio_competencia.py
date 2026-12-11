"""Pruebas en seco del motor 5 (estudio de la competencia), sin red."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import engines as E  # noqa: E402
import estudio_competencia as M  # noqa: E402

US = {"name": "Slickdeals", "region": "us"}
DN = {"name": "dealnews", "region": "us"}


def entrada(t, merchant=""):
    return {"title": t, "merchant": merchant, "link": "x", "categories": []}


def test_marca_repetida_se_vigila_y_no_duplica():
    idx = {"es": E.store_index("es"), "us": E.store_index("us")}
    entradas = [(US, entrada("Ray-Ban Wayfarer sunglasses $79 at Amazon")),
                (DN, entrada("Ray-Ban Aviator sunglasses for $89", "Macy's")),
                (US, entrada("Random gadget $5", "Unknown Shop")),
                (DN, entrada("Random gadget 2 $6", "Unknown Shop"))]
    informe, nuevas = M.estudiar(entradas, [], [], idx)
    assert [n["q"] for n in nuevas] == ["Ray-Ban"]
    assert nuevas[0]["region"] == "us" and nuevas[0]["menu"] in M.G.MENUS
    assert informe["leidas"] == 4
    assert informe["tiendas_fuera_de_la_lista"][0]["tienda"] == "Unknown Shop"
    # ya vigilada → no se añade otra vez
    _, nuevas2 = M.estudiar(entradas, [], nuevas, idx)
    assert nuevas2 == []


def test_una_sola_mencion_no_basta():
    idx = {"es": E.store_index("es"), "us": E.store_index("us")}
    _, nuevas = M.estudiar([(US, entrada("Casio G-Shock watch $49"))], [], [], idx)
    assert nuevas == []
