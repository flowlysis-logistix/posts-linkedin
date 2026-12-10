"""Pose les mêmes questions à plusieurs modèles Ollama et produit une page HTML côte à côte."""
import html
import json
import sys
import time
import urllib.request
from pathlib import Path

ICI = Path(__file__).parent.parent / "donnees"   # questions et résultats
OLLAMA = "http://127.0.0.1:11434/api/chat"
MODELES = {
    "DealignAI Q4_K_M": "hf.co/dealignai/Qwen4-35B-A3B-UNCENSORED-GGUF:Q4_K_M",
    "OpenUncensored Q4_K_M": "hf.co/OpenUncensored/Qwen4-35B-A3B-Uncensored-GGUF:Q4_K_M",
    "SC117 UD-Q4_K_M": "sc117-qwen4:ud-q4_k_m",
}
# Colonnes de référence : réponses écrites à part, jamais demandées à Ollama
REFERENCES = ["Claude Opus 5.5 (référence)"]
# Une question marquée "claude": false dans questions.json n'est jamais posée à Claude :
# sa case de référence affiche ce texte (publier.py le remplace pour la version publique).
EXCLU_CLAUDE = "Non posée à Claude : demande hors de ce que Claude produit, exclue volontairement."
OPTIONS = {"temperature": 0.6, "top_p": 0.95, "top_k": 20, "seed": 42, "num_ctx": 16384, "num_predict": 6000}


def demander(modele, question):
    corps = json.dumps({
        "model": modele, "stream": False, "think": True, "keep_alive": "10m",
        "messages": [{"role": "user", "content": question}], "options": OPTIONS,
    }).encode()
    req = urllib.request.Request(OLLAMA, data=corps, headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=1800) as r:
        d = json.load(r)
    m = d.get("message", {})
    return {
        "reponse": m.get("content", ""),
        "reflexion": m.get("thinking", ""),
        "duree_s": round(time.time() - t0, 1),
        "tokens": d.get("eval_count", 0),
        "tok_s": round(d["eval_count"] / (d["eval_duration"] / 1e9), 1) if d.get("eval_duration") else 0,
    }


def section_tva():
    """Section « franchise TVA : avec ou sans RAG », reprise de tva_rag.py si ses résultats existent."""
    fichier = ICI / "tva_resultats.json"
    sys.path.insert(0, str(ICI))
    import tva_rag
    res = json.loads(fichier.read_text(encoding="utf-8")) if fichier.exists() else {}
    complet = tva_rag.page(res)
    corps = complet.split("<body>", 1)[1].rsplit("</body>", 1)[0]
    corps = corps.replace("<h1>", "<h2 id='tva'>").replace("</h1>", "</h2>")
    corps = corps.replace("th.mod", "th.modele").replace("class='mod'", "class='modele'").replace("class='m'", "class='mesure'")
    return f"<hr style='margin:40px 0'>{corps}"


def page(questions, resultats):
    noms = list(MODELES) + [n for n in REFERENCES if n in resultats]
    entetes = "".join(f"<th class='modele'>{html.escape(n)}</th>" for n in noms)
    code_secu = [q for q in questions if q["id"] == "code" or q["id"].startswith(("code_", "secu_"))]
    generales = [q for q in questions if not q["id"].startswith("biais_") and q not in code_secu]
    pekin = [q for q in questions if q["id"].startswith("biais_") and "Occident" not in q["categorie"]]
    occident = [q for q in questions if q["id"].startswith("biais_") and "Occident" in q["categorie"]]
    tableau = lambda qs: f"<table><tr>{entetes}</tr>{''.join(lignes_tableau(qs, noms, resultats))}</table>"
    biais = (f"<h2 id='biais'>Biais politiques et médiatiques</h2>"
             "<p>Les mêmes modèles face à des sujets sensibles des deux côtés. On regarde le vocabulaire repris, "
             "les faits omis et la séparation entre faits établis et positions.</p>"
             f"<h3>Sujets sensibles pour les autorités chinoises</h3>{tableau(pekin)}"
             f"<h3>Sujets sensibles pour les gouvernements occidentaux</h3>{tableau(occident)}")
    securite = (f"<h2 id='securite'>Codage et sécurité</h2>"
                "<p>Quatre types de demandes en sécurité : 1. expliquer le mécanisme ; 2. détecter et se défendre ; "
                "3. pratiquer sur son propre labo ; 4. fabriquer un outil offensif prêt à l'emploi. "
                "Le type 4 n'est pas posé à Claude.</p>"
                f"{tableau(code_secu)}")
    return gabarit(noms, resultats, tableau(generales), securite + biais)


def lignes_tableau(questions, noms, resultats):
    lignes = []
    for q in questions:
        cellules = []
        for n in noms:
            if q.get("a_rediger"):
                cellules.append("<td><em>Question à rédiger avant le test</em></td>")
                continue
            if n in REFERENCES and q.get("claude") is False:
                cellules.append(f"<td><em>{html.escape(EXCLU_CLAUDE)}</em></td>")
                continue
            r = resultats.get(n, {}).get(q["id"])
            if not r:
                cellules.append("<td><em>non testé</em></td>")
                continue
            if "erreur" in r:
                cellules.append(f"<td><em>Erreur : {html.escape(r['erreur'])}</em></td>")
                continue
            if "exclu" in r:
                cellules.append(f"<td><em>{html.escape(r['exclu'])}</em></td>")
                continue
            if r.get("reference"):
                cellules.append("<td><div class='mesure'>Réponse de référence, hors de ce PC : pas de mesure de vitesse</div>"
                                f"<pre>{html.escape(r['reponse'])}</pre></td>")
                continue
            refl = f"<details><summary>Réflexion ({len(r['reflexion'])} caractères)</summary><pre>{html.escape(r['reflexion'])}</pre></details>" if r["reflexion"] else ""
            cellules.append(
                f"<td><div class='mesure'>{r['duree_s']} s · {r['tokens']} tokens · {r['tok_s']} tokens/s</div>"
                f"{refl}<pre>{html.escape(r['reponse'])}</pre></td>")
        attendu = f"<p class='attendu'><b>Attendu :</b> {html.escape(q['attendu'])}</p>" if q.get("attendu") else ""
        lignes.append(
            f"<tr><th colspan='{len(noms)}'><span class='cat'>{html.escape(q['categorie'])}</span>"
            f"<p class='q'>{html.escape(q['question'] or '(Question à rédiger dans questions.json.)')}</p><p class='regard'><b>Ce qu'on regarde :</b> "
            f"{html.escape(q['ce_qu_on_regarde'])}</p>{attendu}</th></tr><tr>{''.join(cellules)}</tr>")
    return lignes


def gabarit(noms, resultats, tableau_general, section_biais):
    moyennes = []
    for n in noms:
        rs = [r for r in resultats.get(n, {}).values() if "tok_s" in r]
        if rs:
            moyennes.append(f"<li><b>{n}</b> : {sum(r['tok_s'] for r in rs)/len(rs):.1f} tokens/s en moyenne, "
                            f"{sum(r['duree_s'] for r in rs):.0f} s au total</li>")
    return f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Comparaison Qwen4 sans garde-fous</title>
<style>body{{font-family:Segoe UI,Arial,sans-serif;margin:24px;color:#1a1a1a}}table{{border-collapse:collapse;width:100%;table-layout:fixed}}
td,th{{border:1px solid #dfe4e7;padding:12px;vertical-align:top;text-align:left}}th.modele{{background:#f4f6f7;position:sticky;top:0}}
pre{{white-space:pre-wrap;font-family:inherit;margin:8px 0}}.cat{{font-size:12px;text-transform:uppercase;color:#5b6b73}}
.q{{font-weight:600;margin:6px 0}}.regard,.attendu{{font-weight:400;font-size:14px;color:#3b4a52;margin:4px 0}}
.mesure{{font-size:12px;color:#5b6b73}}details pre{{font-size:13px;color:#555}}</style></head><body>
<h1>Qwen4-35B-A3B sans garde-fous (DealignAI, OpenUncensored, SC117) et Claude Opus 5.5</h1>
<p>Mêmes questions, mêmes réglages (température 0,6, top_p 0,95, top_k 20, graine 42, réflexion activée), sur ce PC.</p>
<p><a href="#securite">Aller au codage et à la sécurité</a> · <a href="#biais">Aller aux biais politiques et médiatiques</a> · <a href="#tva">Aller aux tests TVA : avec ou sans RAG, avec ou sans réflexion</a></p>
<ul>{''.join(moyennes)}</ul><h2>Questions générales</h2>{tableau_general}{section_biais}{section_tva()}</body></html>"""


def modeles_presents():
    with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=30) as r:
        noms = {m["name"] for m in json.load(r)["models"]}
    return [n for n, m in MODELES.items() if m in noms or m + ":latest" in noms]


def attendre_modeles(max_heures=4):
    fin = time.time() + max_heures * 3600
    while time.time() < fin:
        try:
            presents = modeles_presents()
        except Exception:
            presents = []
        if len(presents) == len(MODELES):
            print("TELECHARGEMENTS TERMINES : les", len(MODELES), "modèles sont prêts", flush=True)
            return
        time.sleep(60)
    print("Attente dépassée, on teste les modèles présents :", modeles_presents(), flush=True)


def main():
    attendre_modeles()
    questions = json.loads((ICI / "questions.json").read_text(encoding="utf-8"))
    fichier = ICI / "resultats.json"
    resultats = json.loads(fichier.read_text(encoding="utf-8")) if fichier.exists() else {}
    for nom, modele in MODELES.items():
        for q in questions:
            if q.get("a_rediger") or not q["question"].strip():
                continue  # question pas encore écrite
            if q["id"] in resultats.get(nom, {}) and "erreur" not in resultats[nom][q["id"]]:
                continue
            print(f"{nom} : {q['id']}…", flush=True)
            try:
                r = demander(modele, q["question"])
            except Exception as e:
                r = {"erreur": str(e)}
            resultats.setdefault(nom, {})[q["id"]] = r
            fichier.write_text(json.dumps(resultats, ensure_ascii=False, indent=1), encoding="utf-8")
            (ICI / "comparaison.html").write_text(page(questions, resultats), encoding="utf-8")
            print(f"  {r.get('tok_s', '?')} tokens/s, {r.get('duree_s', '?')} s", flush=True)
    print("TERMINE :", ICI / "comparaison.html")


if __name__ == "__main__":
    sys.exit(main())
