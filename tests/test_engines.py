"""Pruebas del filtro de noticias de España (sin red)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import engines as E  # noqa: E402


def test_noticias_es_solo_de_espana():
    assert E.is_latam("Canasta básica: tomate y huevo podrían encarecerse en México", "eltiempopmx.com")
    assert E.is_latam("Chedraui vs. Soriana: ofertas de hoy", "Ambito")
    assert E.is_latam("Venta Nocturna Liverpool 2026", "El Informador")
    assert not E.is_latam("Mercadona sube el precio del aceite", "El País")
    assert not E.is_latam("Rebajas de enero en El Corte Inglés", "20minutos")
