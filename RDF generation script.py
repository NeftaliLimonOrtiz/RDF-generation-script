import os
import re
import json
import unicodedata
from pathlib import Path
from typing import Any

from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS, XSD


BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR /"Input"
OUTPUT_FILE = BASE_DIR /"Output"

PROVO_ONTOLOGY = BASE_DIR / "PROVO.ttl"
PROV = Namespace("http://www.w3.org/ns/prov#")
EX = Namespace("http://example.org/construction/#")


def slugify(text: Any) -> str:
    text = str(text or "").strip().lower()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"[^a-z0-9]+", "_", text)
    text = re.sub(r"_+", "_", text)
    return text.strip("_") or "unknown"


def uri(prefix: str, value: Any) -> URIRef:
    return EX[f"{prefix}_{slugify(value)}"]


def add_label(g: Graph, subject: URIRef, label: Any):
    if label:
        g.add((subject, RDFS.label, Literal(str(label))))


def add_date(g: Graph, subject: URIRef, predicate: URIRef, date_value: str):
    if date_value:
        g.add((subject, predicate, Literal(date_value, datatype=XSD.date)))


def populate_from_json(project_data: dict, g: Graph):
    project_name = project_data.get("project", "Unknown Project")

    project_uri = uri("project", project_name)

    g.add((project_uri, RDF.type, PROV.Entity))
    add_label(g, project_uri, project_name)

    for lot_data in project_data.get("lots", []):
        lot_name = lot_data.get("lot")
        enterprise_name = lot_data.get("enterprise")

        lot_uri = uri("lot", f"{project_name}_{lot_name}")
        enterprise_uri = uri("enterprise", enterprise_name)

        g.add((lot_uri, RDF.type, PROV.Entity))
        add_label(g, lot_uri, lot_name)

        if enterprise_name:
            g.add((enterprise_uri, RDF.type, PROV.Agent))
            add_label(g, enterprise_uri, enterprise_name)

            g.add((lot_uri, PROV.wasAttributedTo, enterprise_uri))

        g.add((lot_uri, PROV.wasDerivedFrom, project_uri))

        for task_data in lot_data.get("tasks", []):
            task_name = task_data.get("task")
            location_name = task_data.get("location")
            start_date = task_data.get("start_date")
            end_date = task_data.get("end_date")

            activity_id = (
                f"{project_name}_{lot_name}_{enterprise_name}_"
                f"{task_name}_{location_name}_{start_date}_{end_date}"
            )

            activity_uri = uri("activity", activity_id)

            g.add((activity_uri, RDF.type, PROV.Activity))
            add_label(g, activity_uri, task_name)

            g.add((activity_uri, PROV.used, lot_uri))

            if enterprise_name:
                g.add((activity_uri, PROV.wasAssociatedWith, enterprise_uri))

            if location_name:
                location_uri = uri("location", f"{project_name}_{location_name}")

                g.add((location_uri, RDF.type, PROV.Location))
                add_label(g, location_uri, location_name)
                g.add((activity_uri, PROV.atLocation, location_uri))

            add_date(g, activity_uri, PROV.startedAtTime, start_date)
            add_date(g, activity_uri, PROV.endedAtTime, end_date)


def main():
    g = Graph()

    g.bind("prov", PROV)
    g.bind("ex", EX)
    g.bind("rdfs", RDFS)
    g.bind("xsd", XSD)

    if not PROVO_ONTOLOGY.exists():
        raise FileNotFoundError(f"PROV-O ontology not found: {PROVO_ONTOLOGY}")

    g.parse(PROVO_ONTOLOGY, format="turtle")

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, list):
        for item in data:
            populate_from_json(item, g)
    else:
        populate_from_json(data, g)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    g.serialize(destination=OUTPUT_FILE, format="turtle")

if __name__ == "__main__":
    main()
