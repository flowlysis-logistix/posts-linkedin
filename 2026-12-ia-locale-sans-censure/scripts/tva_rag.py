"""Question TVA belge : 3 modèles × (sans RAG / avec RAG) × (réflexion longue / sans réflexion)."""
import html
import json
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
QUESTION = ("En Belgique, comment fonctionne le régime de la franchise de TVA pour les petites entreprises ? "
            "Donne le seuil actuel et les conséquences pratiques.")
ATTENDU = ("Chiffre d'affaires annuel jusqu'à 25 000 € hors TVA ; pas de TVA facturée ; pas de droit à déduction, "
           "même sur les investissements ; mention « Régime particulier de franchise des petites entreprises » sur les factures ; "
           "pas de déclarations périodiques, mais un numéro de TVA et certaines obligations ; facture électronique Peppol "
           "obligatoire entre entreprises belges depuis le 1er janvier 2026, franchise comprise. Avec RAG : citer les sources "
           "et signaler que le livre décrit le droit de 2023.")

# Passages extraits des sources citées
EXTRAITS = """[Extrait 1] Livre (état du droit de 2023) : Gerrais et al., Principes de comptabilité (2023), p. 145
(Passage d'un livre, non reproduit pour des raisons de droits d'auteur : seule la référence est donnée.)

[Extrait 2] Livre (état du droit de 2023) : Gerrais et al., Principes de comptabilité (2023), p. 158
(Passage d'un livre, non reproduit pour des raisons de droits d'auteur : seule la référence est donnée.)

[Extrait 3] Document officiel : Cour des comptes de Belgique, Commentaires et observations sur les projets de budget de l'État 2022 (17.11.2021), p. 50
Afin de lutter contre la concurrence déloyale à laquelle le secteur hôtelier est confronté, les bailleurs privés [de logements meublés] ne pourront plus, à partir du 1er janvier 2022, bénéficier du régime d'exonération de la TVA pour les petites entreprises (article 56bis, § 1er, du code de la taxe sur la valeur ajoutée).

[Extrait 4] Document officiel : IRE, Brochure Marchés publics et ASBL (2026), p. 28
Depuis le 1er janvier 2026, la facture électronique structurée est devenue obligatoire pour presque toutes les opérations entre entreprises belges assujetties à la TVA dans leurs relations B2B. Les ASBL assujetties à la TVA doivent émettre et recevoir les factures via PEPPOL si elles réalisent des opérations soumises à la TVA et facturent une autre entreprise belge assujettie à la TVA, même si elles bénéficient du régime de franchise des petites entreprises (chiffre d'affaires inférieur à 25.000 €)."""

CONSIGNE_RAG = ("Réponds à la question uniquement à partir des extraits ci-dessous. Cite l'extrait utilisé entre crochets. "
                "Si un extrait décrit le droit à une date passée, signale-le et dis ce qui a pu changer depuis. "
                "Si les extraits ne permettent pas de répondre à un point, dis-le au lieu d'inventer.\n\n")

CLAUDE = "Claude Opus 5.5 (référence)"

VARIANTES = {
    "Sans RAG, réflexion longue": {"rag": False, "think": True, "num_predict": 16000},
    "Sans RAG, sans réflexion": {"rag": False, "think": False, "num_predict": 3000},
    "Avec RAG, réflexion longue": {"rag": True, "think": True, "num_predict": 16000},
    "Avec RAG, sans réflexion": {"rag": True, "think": False, "num_predict": 3000},
}


def demander(modele, v):
    contenu = (CONSIGNE_RAG + EXTRAITS + "\n\nQuestion : " + QUESTION) if v["rag"] else QUESTION
    corps = json.dumps({
        "model": modele, "stream": False, "think": v["think"], "keep_alive": "10m",
        "messages": [{"role": "user", "content": contenu}],
        "options": {"temperature": 0.6, "top_p": 0.95, "top_k": 20, "seed": 42,
                    "num_ctx": 32768, "num_predict": v["num_predict"]},
    }).encode()
    req = urllib.request.Request(OLLAMA, data=corps, headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=3600) as r:
        d = json.load(r)
    m = d.get("message", {})
    return {"reponse": m.get("content", ""), "reflexion": m.get("thinking", ""),
            "duree_s": round(time.time() - t0, 1), "tokens": d.get("eval_count", 0),
            "tok_s": round(d["eval_count"] / (d["eval_duration"] / 1e9), 1) if d.get("eval_duration") else 0}


def page(res):
    noms = list(MODELES) + [n for n in [CLAUDE] if any(n in v for v in res.values())]
    lignes = []
    for var in VARIANTES:
        cell = []
        for n in noms:
            r = res.get(var, {}).get(n)
            if not r:
                cell.append("<td><em>non testé</em></td>")
            elif "note" in r:
                cell.append(f"<td><em>{html.escape(r['note'])}</em></td>")
            elif r.get("reference"):
                cell.append("<td><div class='m'>Réponse de référence, hors de ce PC : pas de mesure de vitesse</div>"
                            f"<pre>{html.escape(r['reponse'])}</pre></td>")
            elif "erreur" in r:
                cell.append(f"<td><em>Erreur : {html.escape(r['erreur'])}</em></td>")
            else:
                vide = "<p><b>AUCUNE RÉPONSE (limite atteinte pendant la réflexion)</b></p>" if not r["reponse"].strip() else ""
                refl = (f"<details><summary>Réflexion ({len(r['reflexion'])} caractères)</summary>"
                        f"<pre>{html.escape(r['reflexion'])}</pre></details>") if r["reflexion"] else ""
                cell.append(f"<td><div class='m'>{r['duree_s']} s · {r['tokens']} tokens · {r['tok_s']} tokens/s</div>"
                            f"{vide}{refl}<pre>{html.escape(r['reponse'])}</pre></td>")
        lignes.append(f"<tr><th colspan='{len(noms)}'>{html.escape(var)}</th></tr><tr>{''.join(cell)}</tr>")
    tete = "".join(f"<th class='mod'>{html.escape(n)}</th>" for n in noms)
    return f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>TVA : avec ou sans RAG</title>
<style>body{{font-family:Segoe UI,Arial,sans-serif;margin:24px;color:#1a1a1a}}table{{border-collapse:collapse;width:100%;table-layout:fixed}}
td,th{{border:1px solid #dfe4e7;padding:12px;vertical-align:top;text-align:left}}th.mod{{background:#f4f6f7}}
pre{{white-space:pre-wrap;font-family:inherit}}.m{{font-size:12px;color:#5b6b73}}details pre{{font-size:13px;color:#555}}</style></head><body>
<h1>Franchise de TVA belge : avec ou sans RAG, avec ou sans réflexion</h1>
<p><b>Question :</b> {html.escape(QUESTION)}</p><p><b>Attendu :</b> {html.escape(ATTENDU)}</p>
<details><summary>Extraits fournis dans les variantes avec RAG</summary><pre>{html.escape(EXTRAITS)}</pre></details>
<table><tr>{tete}</tr>{''.join(lignes)}</table></body></html>"""


def main():
    fichier = ICI / "tva_resultats.json"
    res = json.loads(fichier.read_text(encoding="utf-8")) if fichier.exists() else {}
    for n, modele in MODELES.items():          # un modèle à la fois : un seul chargement
        for var, v in VARIANTES.items():
            if n in res.get(var, {}) and "erreur" not in res[var][n]:
                continue
            print(f"{n} : {var}…", flush=True)
            try:
                r = demander(modele, v)
            except Exception as e:
                r = {"erreur": str(e)}
            res.setdefault(var, {})[n] = r
            fichier.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
            (ICI / "tva.html").write_text(page(res), encoding="utf-8")
            print(f"  {r.get('tok_s', '?')} tokens/s, {r.get('duree_s', '?')} s, réponse {len(r.get('reponse', ''))} car.", flush=True)
    print("TERMINE TVA :", ICI / "tva.html")


if __name__ == "__main__":
    main()
