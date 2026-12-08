"""Pruebas sin red de los 5 motores de calidad de datos (datos de prueba en carpeta temporal)."""
import json
import os
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import motores_datos as m  # noqa: E402


def ahora(dias=0):
    return (datetime.now(timezone.utc) - timedelta(days=dias)).isoformat()


def escribir(tmp, nombre, datos):
    (tmp / nombre).write_text(json.dumps(datos), encoding="utf-8")


def leer(tmp, nombre):
    return json.loads((tmp / nombre).read_text(encoding="utf-8"))


def entorno(tmp, monkeypatch, seco=False):
    monkeypatch.setenv("PZ_DATA", str(tmp))
    if seco:
        monkeypatch.setenv("SECO", "1")
    else:
        monkeypatch.delenv("SECO", raising=False)


def test_enlaces_vivos_quita_404_dos_veces(tmp_path, monkeypatch):
    entorno(tmp_path, monkeypatch)
    escribir(tmp_path, "offers.json", {"count": 2, "offers": [
        {"id": "a", "url": "https://x.test/vivo"}, {"id": "b", "url": "https://x.test/muerto"}]})
    escribir(tmp_path, "coupons.json", {"items": []})
    escribir(tmp_path, "free.json", {"items": []})
    monkeypatch.setattr(m, "peticion", lambda url, metodo="HEAD", extra=None: 404 if "muerto" in url else 200)
    r1 = m.motor_enlaces_vivos()
    assert r1["ok"] and r1["valor"] == 50.0
    assert len(leer(tmp_path, "offers.json")["offers"]) == 2  # una sola vez: aún no se quita
    m.motor_enlaces_vivos()
    d = leer(tmp_path, "offers.json")
    assert [o["id"] for o in d["offers"]] == ["a"] and d["count"] == 1


def test_enlaces_405_usa_get_y_seco_no_quita(tmp_path, monkeypatch):
    entorno(tmp_path, monkeypatch, seco=True)
    escribir(tmp_path, "offers.json", {"offers": [{"id": "b", "url": "https://x.test/muerto"}]})
    llamadas = []

    def falsa(url, metodo="HEAD", extra=None):
        llamadas.append(metodo)
        return 405 if metodo == "HEAD" else 404

    monkeypatch.setattr(m, "peticion", falsa)
    m.motor_enlaces_vivos()
    m.motor_enlaces_vivos()
    assert "GET" in llamadas
    assert len(leer(tmp_path, "offers.json")["offers"]) == 1


def test_enlaces_sin_red_ok_false(tmp_path, monkeypatch):
    entorno(tmp_path, monkeypatch)
    escribir(tmp_path, "offers.json", {"offers": [{"id": "a", "url": "https://x.test/a"}]})
    monkeypatch.setattr(m, "peticion", lambda *a, **k: 0)
    assert m.motor_enlaces_vivos()["ok"] is False
    assert len(leer(tmp_path, "offers.json")["offers"]) == 1


def test_duplicados(tmp_path, monkeypatch):
    entorno(tmp_path, monkeypatch)
    t = "Samsung Galaxy Watch8 40mm Bluetooth Gris"
    escribir(tmp_path, "offers.json", {"count": 3, "offers": [
        {"id": "viejo", "region": "es", "store_id": "amazon", "title": t, "last_seen": "2026-12-01"},
        {"id": "nuevo", "region": "es", "store_id": "amazon", "title": t + " (oferta)", "last_seen": "2026-12-08"},
        {"id": "otro", "region": "us", "store_id": "amazon", "title": t, "last_seen": "2026-12-01"}]})
    r = m.motor_duplicados()
    d = leer(tmp_path, "offers.json")
    assert r["valor"] == 1 and d["count"] == 2
    assert {o["id"] for o in d["offers"]} == {"nuevo", "otro"}


def test_cupones_caducados(tmp_path, monkeypatch):
    entorno(tmp_path, monkeypatch)
    escribir(tmp_path, "coupons.json", {"items": [
        {"id": "1", "title": "Cupón bueno", "date": ahora(1)},
        {"id": "2", "title": "Cupón viejo", "date": ahora(10)},
        {"id": "3", "title": "Código EXPIRADO", "date": ahora(0)},
        {"id": "4", "title": "Sin fecha vieja", "last_seen": ahora(9)}]})
    r = m.motor_cupones_caducados()
    assert r["valor"] == 3
    assert [c["id"] for c in leer(tmp_path, "coupons.json")["items"]] == ["1"]


def test_imagenes_mide_y_usa_logo(tmp_path, monkeypatch):
    entorno(tmp_path, monkeypatch)
    escribir(tmp_path, "offers.json", {"offers": [
        {"id": "1", "store_id": "amazon", "image": ""}, {"id": "2", "store_id": "otra", "image": "http://x/a.jpg"}]})
    escribir(tmp_path, "coupons.json", {"items": [{"id": "3", "image": "https://x/a.jpg"}]})
    escribir(tmp_path, "free.json", {"items": []})
    escribir(tmp_path, "stores_directory.json", {"es": [{"id": "amazon", "logo": "https://l/amazon.png"}], "us": []})
    r = m.motor_imagenes()
    assert r["valor"] == round(200 / 3, 1)
    assert leer(tmp_path, "offers.json")["offers"][0]["image"] == "https://l/amazon.png"
    assert leer(tmp_path, "offers.json")["offers"][1]["image"] == "http://x/a.jpg"  # sin logo: no se inventa


def test_imagenes_sin_logo_solo_mide(tmp_path, monkeypatch):
    entorno(tmp_path, monkeypatch)
    escribir(tmp_path, "offers.json", {"offers": [{"id": "1", "store_id": "amazon"}]})
    escribir(tmp_path, "stores_directory.json", {"es": [{"id": "amazon"}], "us": []})
    assert m.motor_imagenes()["valor"] == 0.0
    assert "image" not in leer(tmp_path, "offers.json")["offers"][0]


def test_temporada(tmp_path, monkeypatch):
    entorno(tmp_path, monkeypatch)
    hoy = datetime.now(timezone.utc).date()
    escribir(tmp_path, "campaigns.json", {"campaigns": [
        {"id": "navidad-x", "region": "both", "date": hoy.isoformat(), "days": 3, "name_es": "Navidad", "name_en": "Christmas", "live": False},
        {"id": "reyes-x", "region": "es", "date": "2099-01-06", "days": 1, "name_es": "Reyes Magos", "name_en": "Kings", "live": False}]})
    escribir(tmp_path, "offers.json", {"count": 3, "offers": [
        {"id": "1", "region": "us", "title": "LEGO Christmas Table Decoration"},
        {"id": "2", "region": "es", "title": "Adorno de Navidad"},
        {"id": "3", "region": "es", "title": "Reyes Magos juguete"}]})
    r = m.motor_temporada()
    o = {x["id"]: x for x in leer(tmp_path, "offers.json")["offers"]}
    assert r["valor"] == 2 and o["1"]["campaign"] == "navidad-x" and o["2"]["campaign"] == "navidad-x"
    assert "campaign" not in o["3"]


def test_main_no_rompe_si_un_motor_falla(tmp_path, monkeypatch):
    entorno(tmp_path, monkeypatch)
    monkeypatch.setattr(m, "MOTORES", [("a", "A", lambda: 1 / 0), ("b", "B", lambda: m.resultado("b", "B", True, "x", 1, ""))])
    salida = m.main()
    assert salida[0]["ok"] is False and salida[1]["ok"] is True
    assert len(leer(tmp_path, "motores_datos.json")["motores"]) == 2
