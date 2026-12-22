#!/usr/bin/env python3
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from difflib import SequenceMatcher
from pathlib import Path

# ---------------- Settings ----------------

# Whose papers to download. The code is the end of the person's DBLP address:
# https://dblp.org/pid/56/6773.html  ->  "56/6773"
AUTHORS = {
    "Claudia d'Amato": "56/6773",
    "Nicola Fanizzi": "02/6956",
    "Roberto Barile": "342/5973",
    "Ivan Diliso": "356/4278",
}

# Papers to leave out. Use the name after the @type{ in assets/dblp.bib, for example
# HIDE = ["conf/iswc/Example24"]
HIDE = []

# Change to True to also list the conference proceedings they edited.
INCLUDE_EDITED_VOLUMES = False

# ------------------------------------------

SERVICE = "https://sparql.dblp.org/sparql"  # DBLP's public service for programs
OUTPUT = Path(__file__).resolve().parent / "assets" / "dblp.bib"
RECORD = "https://dblp.org/rec/"
KINDS = {  # DBLP type -> (BibTeX entry, publication type on the site)
    "Article": ("article", "journal"),
    "Inproceedings": ("inproceedings", "conference"),
    "Informal": ("misc", "preprint"),
    "Incollection": ("incollection", "book"),
    "Reference": ("incollection", "book"),
    "Book": ("book", "book"),
    "Phdthesis": ("phdthesis", "other"),
    "Editorship": ("proceedings", "book"),
}  # datasets and withdrawn papers are left out
VENUES = {  # full names for a few short names that DBLP doesn't spell out
    "Description Logics": "International Workshop on Description Logics (DL)",
    "ESWC-JP": "Workshops and Tutorials of the Extended Semantic Web Conference (ESWC)",
    "ECDL": "European Conference on Digital Libraries (ECDL)",
    "MCD": "International Workshop on Mining Complex Data (MCD)",
    "SMRR": "Workshop on Service Matchmaking and Resource Retrieval in the Semantic Web (SMRR)",
    "URSW": "Uncertainty Reasoning for the Semantic Web (URSW)",
    "URSW@ISWC": "Uncertainty Reasoning for the Semantic Web (URSW)",
    "XAI-KRKG/UCEC-XAI@ECAI": "Workshops on Explainable AI (XAI-KRKG and UCEX-XAI) at ECAI",
}
ORDER = ["journal", "conference", "book", "workshop", "preprint", "other"]


def ask(query):
    query = "PREFIX dblp: <https://dblp.org/rdf/schema#>\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\n" + query
    request = urllib.request.Request(
        SERVICE,
        data=urllib.parse.urlencode({"query": query}).encode(),
        headers={"Accept": "application/sparql-results+json", "User-Agent": "lab-website-publications/1.0"},
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=90) as answer:
                rows = json.load(answer)["results"]["bindings"]
            return [{name: cell["value"] for name, cell in row.items()} for row in rows]
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError) as error:
            problem = error
            time.sleep(5 * (attempt + 1))
    sys.exit(f"DBLP did not answer ({problem}). Nothing was changed, try again later.")


def download():
    people = " ".join(f"<https://dblp.org/pid/{pid}>" for pid in AUTHORS.values())
    roles = "dblp:authoredBy dblp:editedBy" if INCLUDE_EDITED_VOLUMES else "dblp:authoredBy"
    chosen = f"VALUES ?person {{ {people} }} VALUES ?role {{ {roles} }} ?paper ?role ?person ."
    facts = ask(f"""SELECT DISTINCT ?paper ?name ?value WHERE {{ {{ SELECT DISTINCT ?paper WHERE {{ {chosen} }} }}
        VALUES ?name {{ rdf:type dblp:title dblp:yearOfPublication dblp:yearOfEvent dblp:doi dblp:primaryDocumentPage
          dblp:publishedIn dblp:publishedInJournalVolume dblp:publishedInJournalVolumeIssue dblp:pagination
          dblp:publishedBy dblp:authoredBy dblp:editedBy }}
        ?paper ?name ?value }}""".replace("rdf:type", "<http://www.w3.org/1999/02/22-rdf-syntax-ns#type>"))
    time.sleep(2)
    names = ask(f"""SELECT DISTINCT ?paper ?place ?name WHERE {{ {{ SELECT DISTINCT ?paper WHERE {{ {chosen} }} }}
        ?paper dblp:hasSignature ?s . ?s dblp:signatureOrdinal ?place ; dblp:signatureDblpName ?name }}""")
    time.sleep(2)
    venues = ask(f"""SELECT DISTINCT ?paper ?venue WHERE {{ {{ SELECT DISTINCT ?paper WHERE {{ {chosen} }} }}
        ?paper dblp:publishedInStream ?stream . ?stream rdfs:label ?venue
        FILTER(!STRSTARTS(STR(?stream), "https://dblp.org/streams/series/")) }}""")

    time.sleep(2)
    volumes = ask(f"""SELECT DISTINCT ?paper ?volume WHERE {{ {{ SELECT DISTINCT ?paper WHERE {{ {chosen} }} }}
        ?paper dblp:publishedAsPartOf ?v . ?v dblp:title ?volume }}""")

    papers = {}
    for row in facts:
        paper = papers.setdefault(row["paper"], {"types": set(), "people": set(), "names": {}, "venues": [], "volumes": []})
        field = re.split(r"[#/]", row["name"])[-1]
        if field == "type":
            paper["types"].add(row["value"].split("#")[-1])
        elif field in ("authoredBy", "editedBy"):
            paper["people"].add(row["value"].removeprefix("https://dblp.org/pid/"))
        else:
            paper.setdefault(field, row["value"])
    for row in names:
        # "Wei Wang 0001" is how DBLP tells people with the same name apart
        papers[row["paper"]]["names"][int(row["place"])] = re.sub(r" \d{4}$", "", row["name"])
    for row in venues:
        papers[row["paper"]]["venues"].append(row["venue"])
    for row in volumes:
        papers[row["paper"]]["volumes"].append(row["volume"])
    return papers


def simple(text):
    return re.sub(r"[\W_]+", "", text.lower())


def venue_name(paper):
    """The full name of the conference or journal, if it is the one DBLP's short name refers to."""
    short = re.sub(r"\s*\((?:\d+|LNCS Vol\.|Companion|Companion Volume)\)$", "", paper.get("publishedIn", ""))
    if short in VENUES:
        return VENUES[short]
    if "Article" in paper["types"]:
        full = [re.sub(r"\s*\([^)]*\)$", "", v) for v in paper["venues"]]
        return full[0] if len(full) == 1 else short
    for full in sorted(paper["venues"]):
        acronym = re.search(r"\(([^)]*)\)$", full)
        if acronym and acronym[1] == short.split("@")[0]:
            return full + (f" at {short.split('@')[1]}" if "@" in short else "")
    return short


def at_workshop(paper):
    """BibTeX has no workshop type, so look at the title of the proceedings."""
    for volume in paper["volumes"]:
        own_name = re.split(r"co-?located|collocated|held", volume, flags=re.I)[0]
        if re.search("workshop", own_name, re.I) and not re.search("conference", own_name, re.I):
            return True
    return "@" in paper.get("publishedIn", "")


def convert(address, paper):
    kind = next((k for k in KINDS if k in paper["types"]), None)
    if not kind:
        return None
    entry, pubtype = KINDS[kind]
    venue = venue_name(paper)
    if pubtype == "conference" and at_workshop(paper):
        pubtype = "workshop"
    doi = paper.get("doi", "").removeprefix("https://doi.org/")
    result = {
        "key": address.removeprefix(RECORD),
        "entry": entry,
        "type": pubtype,
        "title": paper["title"].rstrip(".") if not paper["title"].endswith("...") else paper["title"],
        "names": [name for _, name in sorted(paper["names"].items())],
        "people": paper["people"],
        # the year of the conference, as DBLP and Scholar show it, not of the printed volume
        "year": paper.get("yearOfEvent") or paper["yearOfPublication"],
        "venue": venue,
        "volume": paper.get("publishedInJournalVolume", ""),
        "number": paper.get("publishedInJournalVolumeIssue", ""),
        "pages": paper.get("pagination", ""),
        "publisher": paper.get("publishedBy", ""),
        "doi": doi,
        "url": "" if doi else paper.get("primaryDocumentPage", ""),
        "eprint": "",
    }
    arxiv = re.search(r"(?:arxiv\.|abs[/-])(\d{4})[.-](\d{4,5})", f"{doi} {result['url']} {address}", re.I)
    if pubtype == "preprint" and arxiv:
        result.update(eprint=f"{arxiv[1]}.{arxiv[2]}", doi="", url="", venue="arXiv")
    return result


def merge_preprints(papers):
    """Drops a preprint when the same paper was also published, and keeps its arXiv link."""
    published = [p for p in papers if p["type"] != "preprint"]
    kept, merged = published[:], []
    for preprint in (p for p in papers if p["type"] == "preprint"):
        twins = [
            p for p in published
            if p["people"] & preprint["people"] and abs(int(p["year"]) - int(preprint["year"])) <= 3
            and SequenceMatcher(None, simple(p["title"]), simple(preprint["title"])).ratio() > 0.93
        ]
        if twins:
            twins[0]["eprint"] = preprint["eprint"]
            merged.append((preprint, twins[0]))
        else:
            kept.append(preprint)
    return kept, merged


def bibtex(paper):
    def clean(text):
        return re.sub(r"([&%$_#])", r"\\\1", text.replace("\\", "").replace("{", "").replace("}", ""))

    where = {"article": "journal", "misc": "howpublished", "book": "series"}.get(paper["entry"], "booktitle")
    people = "editor" if paper["entry"] == "proceedings" else "author"
    fields = [
        ("title", clean(paper["title"])), (people, " and ".join(map(clean, paper["names"]))),
        (where, clean(paper["venue"])), ("volume", paper["volume"]), ("number", paper["number"]),
        ("pages", paper["pages"]), ("publisher", clean(paper["publisher"])), ("year", paper["year"]),
        ("doi", paper["doi"]), ("url", paper["url"]), ("eprint", paper["eprint"]),
        ("archiveprefix", "arXiv" if paper["eprint"] else ""), ("pubtype", paper["type"]),
    ]
    lines = ",\n".join(f"  {name} = {{{value}}}" for name, value in fields if value)
    return f"@{paper['entry']}{{{paper['key']},\n{lines}\n}}\n"


def main():
    print("Asking DBLP...")
    papers = [convert(address, paper) for address, paper in download().items()]
    papers = [p for p in papers if p and p["key"] not in HIDE]
    for name, pid in AUTHORS.items():
        count = sum(pid in p["people"] for p in papers)
        if not count:
            sys.exit(f"DBLP returned nothing for {name}. Nothing was changed: check the code {pid}.")
        print(f"  {name}: {count}")
    papers, merged = merge_preprints(papers)
    papers.sort(key=lambda p: (-int(p["year"]), ORDER.index(p["type"]), p["title"].lower()))

    before = set(re.findall(r"^@\w+\{([^,]+),", OUTPUT.read_text("utf-8"), re.M)) if OUTPUT.exists() else set()
    header = "% Written by update_publications.py from DBLP (https://dblp.org). Don't edit: it is replaced at every update.\n\n"
    draft = OUTPUT.with_suffix(".tmp")
    draft.write_text(header + "\n".join(map(bibtex, papers)), "utf-8")
    draft.replace(OUTPUT)

    print(f"{len(papers)} publications saved in assets/{OUTPUT.name}, each listed once "
          f"({len(merged)} preprints joined with their published version).")
    new = [p for p in papers if p["key"] not in before]
    if before and new:
        print("New:")
        for paper in new:
            print(f"  {paper['year']}  {paper['title']}")
    elif before:
        print("No new publications.")


if __name__ == "__main__":
    main()
