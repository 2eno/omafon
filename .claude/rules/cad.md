---
paths:
  - "cad/**/*.scad"
  - "docs/druckteile*.md"
---
# OpenSCAD housing
- Handset and cradle dimensions only in `cad/omafon_masse.scad`, otherwise the phone no longer fits the cradle.
- Key symbols in a contrasting colour to the cap (`FARBEN`); cap and symbol separate bodies (`farbteil`).
- Parts must render without OpenSCAD warnings (CI fails otherwise); STL in print orientation, no supports.
- Switch plates 1.6 mm (8 layers of 0.2 mm), switch cut-out 14.1 mm, clearance 0.3 mm.
- Ear before keys: handset head + earcup higher than any key cap; during a call the hang-up key only hangs up when held (`hangup_hold_s`).
- Render examples:
  `openscad -D 'teil="ziffer"' -D 'ziffer="5"' -o taste_5.stl cad/omafon_tasten.scad`
  `openscad -D 'variante="hybrid"' -D 'teil="wanne"' -o wanne.stl cad/omafon_gehaeuse.scad`
