# Diagram tooling

`c4_lib.py` writes C4 elements (person, software system, container, database, boundary, relationship) as draw.io
`<object>` cells with `c4*` attributes and placeholder labels, so every element stays editable through draw.io's
"Edit Data". Files are uncompressed XML and open in draw.io desktop or app.diagrams.net.

`render.py` renders every page of a `.drawio` file to PNG. There is no draw.io CLI on this machine, so each page is
embedded in a small HTML document that loads the diagrams.net viewer script and headless Google Chrome takes a
screenshot (device scale factor 2).

Requirements: Python 3.9+, Google Chrome at `/Applications/Google Chrome.app`, network access to
`viewer.diagrams.net` for the viewer script.

## Task 1: C4 diagrams and Eisenhower matrix

`gen_c4.py` holds the content of the target-state context and container diagrams of "Future 2.0". Colours: blue —
domain services, light blue — UI channels, purple — the cloud data platform, green — governance and security
blocks, grey — legacy and external systems. Yellow badges S1…S6 mark the business scenario a container supports.

`gen_matrix.py` draws the Eisenhower matrix of the Task 1 problems; the quadrant contents are data in the script.

```bash
python3 tools/diagram/gen_c4.py Task1
python3 tools/diagram/gen_matrix.py Task1
python3 tools/diagram/render.py Task1/*.drawio
```

## Task 2: domain map and data flow diagrams

`dfd_lib.py` is a small builder for Gane-Sarson data flow diagrams (external entities, processes, stores,
flows, boundaries, callout notes, off-page connectors). `gen_domains.py` draws the context map of the domains;
`gen_dfd.py` writes one draw.io file with five pages: level 0 and one level 1 page per business scenario.

```bash
python3 tools/diagram/gen_domains.py Task2
python3 tools/diagram/gen_dfd.py Task2
python3 tools/diagram/render.py Task2/*.drawio
```

## Task 3: technology radar and roadmap

`gen_radar.py` draws the technology radar (four quadrants, four rings; blips are data in the script, the polar
layout is computed). `gen_radar_table.py` writes the blip register table into `Task3/01-tech-radar.md` from the
same list, so numbers on the picture and in the table always match. `gen_roadmap.py` draws the swimlane roadmap
from the list of stages.

```bash
python3 tools/diagram/gen_radar_table.py Task3   # also regenerates the radar .drawio
python3 tools/diagram/gen_roadmap.py Task3
python3 tools/diagram/render.py Task3/*.drawio
```

## Task 4: deployment diagram and log rendering

`gen_deploy.py` (Yandex Cloud) and `gen_deploy_localstack.py` (AWS provider against LocalStack) draw the deployment automation diagrams (manual bootstrap vs Terraform-managed resources, with the
Terraform dependency graph); the PNG is published as `Task4/diagram.png`. `../render_log.py` renders a command log to
a PNG with headless Chrome, used for `Task4/plan.png` and `Task4/apply-attempt.png`.

```bash
python3 tools/diagram/gen_deploy.py Task4 && python3 tools/diagram/render.py Task4/deployment.drawio \
  && mv Task4/deployment-1-deployment.png Task4/diagram.png
python3 tools/render_log.py Task4/plan.log Task4/plan.png "terraform plan"
```
