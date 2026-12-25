"""Relève l'état des stations Vélo'v et ajoute une ligne au fichier du jour.

Usage : python3 releve.py stations.txt DOSSIER_DES_DONNEES
Ligne : minute;_reseau:velos,places,electriques,mecaniques;numero:velos,places,electriques,mecaniques;...
La minute est comptée depuis 1970 (UTC). Une station fermée est notée « numero: ».
"""
import json, os, re, sys, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

URL = os.environ.get("VELOV_URL") or (
    "https://data.grandlyon.com/geoserver/metropole-de-lyon/ows?SERVICE=WFS&VERSION=2.0.0&request=GetFeature"
    "&typename=metropole-de-lyon:jcd_jcdecaux.jcdvelov&SRSNAME=EPSG:4326&outputFormat=application/json")


def telecharger():
    for essai in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "velov-historique"}), timeout=40) as r:
                return json.load(r)["features"]
        except Exception as e:
            print(f"Essai {essai + 1} : {e}", file=sys.stderr)
            if essai == 2:
                raise
            time.sleep(10)


def entier(x):
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return None


def detail(p):
    for k in ("total_stands", "main_stands"):
        x = p.get(k)
        if isinstance(x, str):
            for t in (x, x.replace("'", '"')):
                try:
                    x = json.loads(t)
                    break
                except ValueError:
                    pass
        if isinstance(x, dict) and x.get("availabilities"):
            return x["availabilities"]
    return {}


def station(p):
    if re.search("clos|ferm", str(p.get("status") or ""), re.I):
        return None
    a = detail(p)
    return [entier(p.get("available_bikes")) or 0, entier(p.get("available_bike_stands")) or 0,
            entier(a.get("electricalBikes")), entier(a.get("mechanicalBikes"))]


def texte(v):
    return "" if v is None else ",".join("" if x is None else str(x) for x in v)


def main(liste, dossier):
    suivies = re.findall(r"^\s*(\d+)", Path(liste).read_text(encoding="utf-8"), re.M)
    S = {str(f["properties"].get("number") or f["properties"].get("idstation")): station(f["properties"]) for f in telecharger()}
    if len(S) < 100:
        sys.exit(f"Réponse incomplète : {len(S)} stations seulement, rien n'est enregistré.")
    O = [v for v in S.values() if v]
    det = any(v[2] is not None and v[3] is not None for v in O)
    total = [sum(v[i] or 0 for v in O) if i < 2 or det else None for i in range(4)]
    m = int(time.time() // 60)
    d = datetime.fromtimestamp(m * 60, timezone.utc)
    f = Path(dossier) / "jours" / d.strftime("%Y/%m/%d.csv")
    f.parent.mkdir(parents=True, exist_ok=True)
    with f.open("a", encoding="utf-8") as g:
        g.write(";".join([str(m), "_reseau:" + texte(total)] + [f"{i}:{texte(S[i])}" for i in dict.fromkeys(suivies) if i in S]) + "\n")
    j, jour = Path(dossier) / "jours.txt", d.strftime("%Y-%m-%d")
    connus = j.read_text().split() if j.exists() else []
    if jour not in connus:
        j.write_text("\n".join(connus + [jour]) + "\n")
    inconnues = [i for i in suivies if i not in S]
    if inconnues:
        print("::warning::Stations inconnues dans stations.txt : " + ", ".join(inconnues))
    print(f"{len(S)} stations lues, {len(set(suivies) & set(S))} suivies, total {total}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
