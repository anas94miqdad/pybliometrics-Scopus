# Ausfuehren im Uni-Netz/VPN:
#   pip install pybliometrics
#   SCOPUS_API_KEY=<Ihr Key> python scopus_suche_ris.py [ausgabe.ris]
# Ausserhalb des Uni-Netzes zusaetzlich SCOPUS_INSTTOKEN=<Institutional Token> setzen.
import os, sys, getpass
from pathlib import Path
import pybliometrics
from pybliometrics.scopus import ScopusSearch

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("scopus_KI_Krankenversicherung_Europa.ris")
SP = Path(__file__).resolve().parent
_tok = os.environ.get("SCOPUS_INSTTOKEN")  # optional: Institutional Token fuer Zugriff ausserhalb des Uni-Netzes
pybliometrics.init(config_path=SP / "pyb.cfg", keys=[os.environ.get("SCOPUS_API_KEY") or getpass.getpass("Scopus API-Key: ")],
                  inst_tokens=[_tok] if _tok else None)

# LIMIT-TO() is not supported by the Scopus Search API -> LANGUAGE() field instead
QUERY = ('TITLE-ABS-KEY(("artificial intelligence" OR "machine learning" OR "deep learning" OR "neural network*" OR "random forest*" OR boosting OR "elastic net" OR "statistical learning" OR "natural language processing" OR "large language model*" OR "generative AI" OR "data mining" OR "anomaly detection") '
         'AND ("health insurance" OR "health insurer*" OR "insurance claim*" OR "claims data" OR "claims database*" OR "sickness fund*" OR "statutory health insurance" OR "social health insurance" OR "mandatory health insurance" OR payer*) '
         'AND (German* OR Netherlands OR Dutch OR France OR French OR Belgi* OR Austria* OR Switzerland OR Swiss OR Luxembourg* OR Czech* OR Slovak* OR Hungar* OR Poland OR Polish OR Sloven* OR Croatia* OR Eston* OR Lithuania* OR Latvia* OR Romania* OR Bulgaria* OR Europe* OR "sickness fund*" OR "statutory health insurance" OR "social health insurance")) '
         'AND PUBYEAR > 2015 AND (LANGUAGE(english) OR LANGUAGE(german))')

n = ScopusSearch(QUERY, download=False, subscriber=False).get_results_size()
print("Treffer laut Scopus:", n)

try:
    s = ScopusSearch(QUERY, subscriber=True, view="COMPLETE", verbose=True)
    view = "COMPLETE"
except Exception as e:
    print("COMPLETE view nicht verfügbar:", type(e).__name__, e)
    s = ScopusSearch(QUERY, subscriber=False, view="STANDARD", verbose=True)
    view = "STANDARD"
res = s.results or []
print("View:", view, "- abgerufen:", len(res))

TY = {"ar": "JOUR", "re": "JOUR", "le": "JOUR", "ed": "JOUR", "no": "JOUR", "sh": "JOUR",
      "er": "JOUR", "dp": "JOUR", "cp": "CPAPER", "ch": "CHAP", "bk": "BOOK", "cr": "CONF"}

def w(f, tag, val):
    if val not in (None, ""):
        f.write(f"{tag}  - {str(val).strip()}\n")

with OUT.open("w", encoding="utf-8") as f:
    for d in res:
        w(f, "TY", TY.get(d.subtype, "GEN"))
        w(f, "TI", d.title)
        if d.author_names:
            for a in d.author_names.split(";"):
                w(f, "AU", a)
        else:
            w(f, "AU", d.creator)
        if d.coverDate:
            w(f, "PY", d.coverDate[:4]); w(f, "DA", d.coverDate.replace("-", "/"))
        w(f, "T2", d.publicationName)
        w(f, "JO", d.publicationName)
        w(f, "VL", d.volume); w(f, "IS", d.issueIdentifier)
        if d.pageRange and "-" in d.pageRange:
            sp_, ep = d.pageRange.split("-", 1); w(f, "SP", sp_); w(f, "EP", ep)
        else:
            w(f, "SP", d.pageRange or d.article_number)
        w(f, "SN", d.issn); w(f, "SN", d.eIssn)
        w(f, "DO", d.doi)
        if d.doi: w(f, "UR", f"https://doi.org/{d.doi}")
        w(f, "AB", d.description)
        if d.authkeywords:
            for k in d.authkeywords.split("|"):
                w(f, "KW", k)
        w(f, "AD", d.affilname)
        w(f, "M3", d.subtypeDescription)
        w(f, "AN", d.eid)
        w(f, "C1", f"PMID: {d.pubmed_id}" if d.pubmed_id else None)
        w(f, "N1", f"Scopus EID: {d.eid}; Cited by: {d.citedby_count}")
        w(f, "DB", "Scopus")
        f.write("ER  - \n\n")
print("RIS geschrieben:", OUT)
