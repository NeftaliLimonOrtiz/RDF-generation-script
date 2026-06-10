# RDF_GENERATION

This project generates RDF data from structured construction project JSON files using the PROV-O ontology.

The pipeline converts project information into RDF resources and relationships, including:

* Projects
* LOTs
* Enterprises
* Activities
* Locations
* Temporal information

The generated RDF data is exported in Turtle (.ttl) format.

## Overview

The pipeline performs the following steps:

1. Loads construction project JSON files.
2. Creates RDF for projects, LOTs, enterprises, activities, and locations.
3. Assigns PROV-O classes (Entity, Agent, Activity, and Location).
4. Generates relationships between projects, LOTs, enterprises, and activities.
5. Adds temporal information using PROV-O properties.
6. Exports the populated RDF graph as a Turtle file.

## Installation

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Place the input JSON file in the `Input` directory.

Place the PROV-O ontology file (`PROVO.ttl`) in the project root directory.

Then run:

```bash
python main.py
```

The generated RDF file will be saved in the `Output` directory.

