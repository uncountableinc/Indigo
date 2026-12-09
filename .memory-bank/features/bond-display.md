# Bond display

## Problem

ChemDraw draws a perspective ring, such as the cyclopentadienyl ring of a metallocene, with bold
front edges. Bold is a display: it changes how a bond is drawn and nothing about the chemistry. A
wedge cannot stand in for it, because a wedge is stereo.

## Interface

KET: an optional bond key `display` with the single value `"bold"`.

## Expected behaviour

- WHEN a KET bond has `"display": "bold"`, type 1 to 4 and no stereo THEN it loads as that bond with
  a bold display, and a KET save writes the key back.
- WHEN a KET bond has no `display` key THEN the saved KET has none either: files without bold are
  written exactly as before.
- WHEN `display` holds another value THEN the load fails with `bond #<n> has an unsupported display
  value`.
- WHEN a bold bond has stereo, a custom query, or a type outside 1 to 4 THEN the load fails with
  `bond #<n>: a bold display needs a single, double, triple or aromatic bond without stereo`.
- WHEN a molecule is cloned, cut to a submolecule, merged, laid out, cleaned, aromatized,
  dearomatized, or has its hydrogens unfolded and folded THEN each surviving bond keeps its display.
- WHEN a bold bond is removed, or loses an atom, THEN a bond that later takes its place is not bold.
- WHEN a bold bond gains stereo or another type THEN it reads and saves as an ordinary bond.

## Guarantees

Canonical SMILES, InChI, formula, aromaticity and search ignore the display.

## Limitations

V3000, CDX, CDXML and the renderer do not read or write the display yet. V2000, SMILES and the other
formats have no place for it and drop it.
