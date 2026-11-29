#!/usr/bin/env python3
"""
Rastreador de Precios - Motor de mantenimiento automático.

Revisa la web varias veces al día y arregla solo lo que es seguro arreglar:
  * Archivos de datos (JSON) dañados  -> los restaura desde la última versión buena.
  * Archivos imprescindibles que faltan -> los restaura desde la última versión.
  * Scripts de Python con errores      -> lo avisa (no toca código a ciegas).
  * Motor de precios parado (>8 h)     -> lo vuelve a lanzar.
  * Automatización que ha fallado       -> la vuelve a intentar una vez.
  * Web caída o incompleta             -> lo avisa.
Guarda el resultado en data/health.json (se ve en el Panel del dueño).
Solo librería estándar.
"""

import glob
import json
import os
import py_compile
import subprocess
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
SITE = os.environ.get("SITE_URL", "https://ivanjalda.github.io/Rastreador-de-Precios/").rstrip("/") + "/"
REPO = os.environ.get("GITHUB_REPOSITORY", "")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
API = "https://api.github.com/repos/" + REPO
REQUIRED = ["index.html", "extra.js", "assets/logo.png", "assets/og.png",
            "scripts/deal_radar_engine.py", "scripts/engines.py", "data/watchlist.json", "data/stores.json",
            "data/stores_directory.json"]
WATCHED_WORKFLOWS = ["radar_update.yml", "social_daily.yml", "motores.yml", "improve_daily.yml"]

checks, fixes, warnings = [], [], []


def now():
    return datetime.now(timezone.utc)


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def restore_from_history(path):
    """Busca en las últimas 30 versiones una copia buena del archivo."""
    log = git("log", "--format=%H", "-n", "30", "--", path).stdout.split()
    for sha in log:
        out = git("show", "%s:%s" % (sha, path))
        if out.returncode != 0:
            continue
        if path.endswith(".json"):
            try:
                json.loads(out.stdout)
            except ValueError:
                continue
        with open(os.path.join(ROOT, path), "w", encoding="utf-8") as fh:
            fh.write(out.stdout)
        return sha[:7]
    return None


def api(method, url, body=None):
    if not TOKEN or not REPO:
        return None
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + TOKEN,
                                          "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        txt = resp.read().decode()
        return json.loads(txt) if txt else {}


def check_json():
    bad = 0
    for path in sorted(glob.glob(os.path.join(DATA, "*.json"))):
        rel = os.path.relpath(path, ROOT)
        try:
            with open(path, "r", encoding="utf-8") as fh:
                json.load(fh)
        except ValueError:
            bad += 1
            sha = restore_from_history(rel)
            if sha:
                fixes.append("Restaurado %s desde la versión %s" % (rel, sha))
            else:
                warnings.append("%s está dañado y no hay copia buena" % rel)
    checks.append({"name": "Archivos de datos", "ok": bad == 0 or len(warnings) == 0})


def check_required():
    missing = [p for p in REQUIRED if not os.path.exists(os.path.join(ROOT, p))]
    for p in missing:
        sha = restore_from_history(p)
        if sha:
            fixes.append("Recuperado %s desde la versión %s" % (p, sha))
        else:
            warnings.append("Falta %s" % p)
    checks.append({"name": "Archivos imprescindibles", "ok": not missing})


def check_scripts():
    errs = []
    for path in glob.glob(os.path.join(ROOT, "scripts", "*.py")):
        try:
            py_compile.compile(path, doraise=True)
        except py_compile.PyCompileError as exc:
            errs.append(os.path.basename(path))
            warnings.append("Error en %s: %s" % (os.path.basename(path), str(exc)[:160]))
    checks.append({"name": "Motores (código)", "ok": not errs})


def check_site():
    ok = False
    try:
        with urllib.request.urlopen(SITE + "?health=" + now().strftime("%H%M"), timeout=30) as resp:
            body = resp.read().decode("utf-8", "ignore")
            ok = resp.status == 200 and "Rastreador" in body and "extra.js" in body
        if not ok:
            warnings.append("La web responde pero le falta contenido")
    except Exception as exc:  # noqa: BLE001
        warnings.append("La web no responde: %s" % exc)
    checks.append({"name": "Web en línea", "ok": ok})


def check_engine_fresh():
    status_path = os.path.join(DATA, "status.json")
    fresh = False
    try:
        with open(status_path, "r", encoding="utf-8") as fh:
            last = datetime.fromisoformat(json.load(fh)["last_run"])
        fresh = now() - last < timedelta(hours=8)
    except Exception:  # noqa: BLE001
        pass
    if not fresh:
        try:
            api("POST", API + "/actions/workflows/radar_update.yml/dispatches", {"ref": "main"})
            fixes.append("Motor de precios parado: relanzado")
        except Exception as exc:  # noqa: BLE001
            warnings.append("No se pudo relanzar el motor de precios: %s" % exc)
    checks.append({"name": "Motor de precios al día", "ok": fresh})


def check_failed_runs():
    failed = []
    for wf in WATCHED_WORKFLOWS:
        try:
            runs = api("GET", API + "/actions/workflows/%s/runs?per_page=1" % wf) or {}
            run = (runs.get("workflow_runs") or [None])[0]
            if run and run.get("conclusion") == "failure":
                failed.append(wf)
                if run.get("run_attempt", 1) < 2:
                    api("POST", API + "/actions/runs/%s/rerun-failed-jobs" % run["id"], {})
                    fixes.append("Reintentada la automatización %s" % wf)
                else:
                    warnings.append("La automatización %s sigue fallando" % wf)
        except Exception as exc:  # noqa: BLE001
            warnings.append("No se pudo revisar %s: %s" % (wf, exc))
    checks.append({"name": "Automatizaciones", "ok": not failed})


def main():
    for step in (check_required, check_json, check_scripts, check_site, check_engine_fresh, check_failed_runs):
        try:
            step()
        except Exception as exc:  # noqa: BLE001
            warnings.append("%s: %s" % (step.__name__, exc))

    path = os.path.join(DATA, "health.json")
    history = []
    try:
        with open(path, "r", encoding="utf-8") as fh:
            history = json.load(fh).get("history", [])
    except Exception:  # noqa: BLE001
        pass
    report = {"date": now().isoformat(), "ok": all(c["ok"] for c in checks) and not warnings,
              "checks": checks, "fixes": fixes, "warnings": warnings}
    history = (history + [{"date": report["date"], "ok": report["ok"], "fixes": len(fixes)}])[-60:]
    report["history"] = history
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print(json.dumps({k: report[k] for k in ("ok", "fixes", "warnings")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
