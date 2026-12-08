"""Pruebas sin red de scripts/motores_web.py (usan una carpeta temporal con HTML de prueba)."""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import motores_web as mw  # noqa: E402

BUENA = """<!doctype html><html lang="es"><head><title>Página de prueba correcta</title>
<meta name="description" content="Una descripción de prueba que tiene la longitud justa para pasar la revisión.">
<link rel="canonical" href="https://promozia.com/"><script type="application/ld+json">{"@context":"https://schema.org","@type":"WebSite","name":"x"}</script>
</head><body><h1>Hola</h1><a href="/otra/">otra</a><a href="https://x.com/no">ext</a><a href="#a">a</a>
<script>var s='<a href="'+u+'">';var t=`<img src="${x}">`;</script></body></html>"""


@pytest.fixture
def raiz(tmp_path, monkeypatch):
    monkeypatch.setenv("PZ_ROOT", str(tmp_path))
    (tmp_path / "data").mkdir()
    (tmp_path / "otra").mkdir()
    (tmp_path / "index.html").write_text(BUENA.replace("</body>", "<script>fetch('data/a.json')</script></body>"), encoding="utf-8")
    (tmp_path / "otra" / "index.html").write_text(BUENA, encoding="utf-8")
    (tmp_path / "extra.js").write_text("// extra", encoding="utf-8")
    (tmp_path / "data" / "a.json").write_text("[]", encoding="utf-8")
    (tmp_path / "sitemap.xml").write_text("<urlset><url><loc>https://promozia.com/</loc></url><url><loc>https://promozia.com/otra/</loc></url></urlset>")
    (tmp_path / "sitemap-us.xml").write_text("<urlset></urlset>")
    return tmp_path


def test_enlaces_ok_y_roto(raiz):
    assert mw.motor_enlaces_internos()["valor"] == 0
    (raiz / "otra" / "index.html").write_text(BUENA.replace("</body>", '<img src="falta.png"></body>'), encoding="utf-8")
    r = mw.motor_enlaces_internos()
    assert r["valor"] == 1 and not r["ok"] and "falta.png" in r["detalle"]


def test_seo_ok_y_fallos(raiz):
    r = mw.motor_seo_paginas()
    assert r["ok"] and r["valor"] == 100.0
    (raiz / "otra" / "index.html").write_text("<html><head><title>x</title></head><h1>a</h1><h1>b</h1>", encoding="utf-8")
    r = mw.motor_seo_paginas()
    assert not r["ok"] and r["valor"] == 50.0 and "otra/index.html" in r["detalle"]


def test_seo_sitemap_sin_archivo(raiz):
    (raiz / "sitemap.xml").write_text("<urlset><url><loc>https://promozia.com/no-existe/</loc></url></urlset>")
    r = mw.motor_seo_paginas()
    assert not r["ok"] and "no-existe" in r["detalle"]


def test_datos_estructurados(raiz):
    assert mw.motor_datos_estructurados()["valor"] == "2/2"
    (raiz / "otra" / "index.html").write_text(BUENA.replace('"@type":"WebSite",', ""), encoding="utf-8")
    r = mw.motor_datos_estructurados()
    assert r["valor"] == "1/2" and not r["ok"]
    (raiz / "otra" / "index.html").write_text(BUENA.replace('{"@context"', '{roto'), encoding="utf-8")
    assert mw.motor_datos_estructurados()["valor"] == "1/2"


def test_peso_web_e_historial(raiz):
    r = mw.motor_peso_web()
    assert r["ok"] and r["valor"] > 0
    (raiz / "data" / "grande.json").write_text("x" * (900 * 1024))
    r = mw.motor_peso_web()
    assert not r["ok"] and "grande.json" in r["detalle"]
    hist = json.loads((raiz / "data" / "peso_historial.json").read_text())
    assert len(hist) == 1 and hist[0]["portada_kb"] == r["valor"]


def test_certificado_simulado(monkeypatch):
    from datetime import datetime, timedelta, timezone
    caduca = datetime.now(timezone.utc) + timedelta(days=60)
    monkeypatch.setattr(mw, "pedir_certificado", lambda h: {"notAfter": caduca.strftime("%b %d %H:%M:%S %Y GMT")})
    r = mw.motor_certificado_dominio()
    assert r["ok"] and 58 <= r["valor"] <= 60
    caduca = datetime.now(timezone.utc) + timedelta(days=5)
    monkeypatch.setattr(mw, "pedir_certificado", lambda h: {"notAfter": caduca.strftime("%b %d %H:%M:%S %Y GMT")})
    assert not mw.motor_certificado_dominio()["ok"]


def test_certificado_sin_red(monkeypatch):
    def falla(h):
        raise OSError("sin red")
    monkeypatch.setattr(mw, "pedir_certificado", falla)
    r = mw.motor_certificado_dominio()
    assert r["ok"] is False and r["valor"] is None


def test_main_guarda_json_y_no_falla(raiz, monkeypatch):
    def rompe():
        raise RuntimeError("boom")
    monkeypatch.setattr(mw, "pedir_certificado", lambda h: (_ for _ in ()).throw(OSError("x")))
    monkeypatch.setattr(mw, "MOTORES", [mw.motor_enlaces_internos, rompe, mw.motor_certificado_dominio])
    assert mw.main() == 0
    datos = json.loads((raiz / "data" / "motores_web.json").read_text())
    assert len(datos["motores"]) == 3 and datos["motores"][1]["ok"] is False
    assert set(datos["motores"][0]) == {"id", "nombre", "ok", "metrica", "valor", "detalle"}


def test_inventario_de_motores_sin_duplicados():
    import json
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    d = json.load(open(os.path.join(raiz, "data", "motores.json"), encoding="utf-8"))
    ids = [m["id"] for m in d["motores"]]
    funciones = [m["funcion"] for m in d["motores"]]
    assert len(ids) == len(set(ids)) == d["total"]
    assert len(funciones) == len(set(funciones))
    assert all(m["medida"] for m in d["motores"])
