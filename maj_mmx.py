"""Récupère la trajectoire de MMX chez JPL Horizons et écrit data.json."""
import datetime as dt, json, re, sys, urllib.parse, urllib.request

API = "https://ssd.jpl.nasa.gov/api/horizons.api?"
FIN = "2031-07-01"

def demande(fin):
    q = {"format": "text", "COMMAND": "'MMX'", "EPHEM_TYPE": "VECTORS", "CENTER": "'500@10'",
         "START_TIME": "'2026-10-21'", "STOP_TIME": f"'{fin}'", "STEP_SIZE": "'5d'",
         "VEC_TABLE": "'2'", "CSV_FORMAT": "'YES'", "OUT_UNITS": "'KM-S'", "OBJ_DATA": "'NO'"}
    with urllib.request.urlopen(API + urllib.parse.urlencode(q), timeout=60) as r:
        return r.read().decode()

def points(texte):
    bloc = texte.split("$$SOE")[1].split("$$EOE")[0].strip()
    sortie = []
    for ligne in bloc.splitlines():
        c = ligne.split(",")
        sortie.append([float(c[0])] + [float(x) for x in c[2:8]])
    return sortie

def main():
    texte = demande(FIN)
    if "$$SOE" not in texte:
        # JPL indique jusqu'où va la trajectoire publiée : on redemande jusque-là
        m = re.search(r"after A\.D\. (\d{4}-[A-Z]{3}-\d{2})", texte)
        if not m:
            sys.exit("Réponse inattendue de JPL :\n" + texte)
        fin = dt.datetime.strptime(m.group(1).title(), "%Y-%b-%d") - dt.timedelta(days=1)
        texte = demande(fin.strftime("%Y-%m-%d"))
    if "$$SOE" not in texte:
        sys.exit("Aucune donnée :\n" + texte)
    releve = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    pts = points(texte)
    with open("data.json", "w") as f:
        json.dump({"releve": releve, "points": pts}, f, separators=(",", ":"))
    print(len(pts), "points enregistrés")

if __name__ == "__main__":
    main()
