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
