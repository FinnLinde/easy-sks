# Notice

The [MIT License](LICENSE) covers the source code of Easy SKS. It does **not**
cover the official exam content listed below.

## Official SKS exam content

| Files | Source |
| --- | --- |
| `backend/scripts/sks_catalog.json` (`question`, `answer`), `frontend/public/sks_images/` | [Fragenkatalog SKS](https://www.elwis.de/DE/Sportschifffahrt/Sportbootfuehrerscheine/Fragenkatalog-SKS/Fragenkatalog-SKS-node.html), as of 1 July 2006 |
| `backend/scripts/sks_navigation_catalog.json` (except `solution_markdown`) | [Navigationsaufgaben SKS (PDF)](https://www.elwis.de/DE/Sportschifffahrt/Sportbootfuehrerscheine/Navigationsaufgaben-SKS.pdf?__blob=publicationFile&v=3) |

Quelle: www.elwis.de. © Wasserstraßen- und Schifffahrtsverwaltung des Bundes.

The question catalogue was published by the Bundesministerium für Verkehr, Bau
und Stadtentwicklung together with the Wasser- und Schifffahrtsverwaltung des
Bundes, the Deutscher Motoryachtverband and the Deutscher Segler-Verband.

The [ELWIS terms of use](https://www.elwis.de/DE/Service/Haftungsausschluss-und-Nutzungsbedingungen/Haftungsausschluss-und-Nutzungsbedingungen-node)
allow reuse, including commercial reuse, as long as the content stays unchanged
and www.elwis.de is named as the source. Keep this notice and the in-app page
*Rechtliches* if you redistribute the project, and do not edit the official
wording.

## Additions by this project

These parts are not official and are covered by the MIT License:

- `short_answer`: condensed key points used for grading
- `exam_sheets`: assignment of questions to exam sheets
- `solution_markdown`: the official solutions reformatted for display, with a few
  explanatory phrases; the unmodified text is kept in `full_text`
- `[image: ...]` markers that position the official images in the text

## Not included

The chart tasks require *Übungskarte 49 (INT 1463)*, *Karte 1/INT 1* and the
*Begleitheft*. These are separate publications and are not part of this project.

## Third-party software

Dependencies are installed from npm and PyPI under their own licenses and are
not part of this repository. If you distribute built Docker images, you also
distribute these packages and must include their license texts, in particular
for `sharp`/`libvips` (LGPL-3.0-or-later), `certifi` (MPL-2.0), `caniuse-lite`
(CC-BY-4.0) and the Geist font (SIL OFL 1.1).
