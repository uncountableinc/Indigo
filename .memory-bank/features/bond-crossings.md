# Bond crossings

## Problem

In a perspective drawing, such as a metallocene, two bonds can cross on the page while one is in
front of the other in space. ChemDraw and the ACS style leave a small gap in the back bond so the
front bond reads as nearer. A renderer that draws both lines whole cannot show which bond is in
front.

## Interface

Rendering, with no option: every render of a molecule applies it. KET: the optional bond key
`crossing`, `"front"` or `"back"`, overrides the automatic choice for one bond.

## Expected behaviour

- WHEN two drawn lines cross at a point inside both and share no atom THEN the back one is drawn in
  two pieces with a gap around the crossing. A drawn line is a bond from atom centre to atom centre,
  or a haptic line from a metal to the centre of its attachment group.
- WHEN the two bonds carry different `crossing` values THEN the higher one is in front: `front`, then
  no value, then `back`.
- WHEN the values are equal, and one is a haptic line that crosses a bond between two atoms of its own
  group, THEN the bond is in front if the group centre is above the metal on the page, and the haptic
  line is in front if the centre is below. Within 0.05 of a bond length counts as level.
- WHEN no rule above decides THEN the bond that comes later in KET order is in front: the bonds of the
  molecule in order, then the haptic lines.
- WHEN a back bond is single, double, triple, aromatic, any, or a haptic line THEN each of its lines
  loses the same stretch of the bond axis: the part within the half width of the front bond plus 0.1
  bond length of the front centre line, measured across the crossing angle and at most 0.35 bond
  length on each side. The bond length is the mean bond length of the molecule. The gap is never
  narrower than the front line across the crossing angle.
- WHEN a gap would leave a visible piece of the back bond shorter than 0.15 bond length on one side,
  counted from the atom label or atom centre, THEN the piece is dropped and the gap runs to that end
  of the bond, so the clearance past the front line stays.
- WHEN both sides would drop, so the back bond would vanish, THEN the gap narrows until each side keeps
  a piece of 0.15 bond length, and no further than the front line across the crossing angle.
- WHEN the back bond is a wedge, hashed, wavy, bold stereo, dative or hydrogen bond THEN it is drawn
  whole. As a front bond it still cuts the other one.
- WHEN two bonds share an atom, touch at an end, run parallel, or overlap on one line THEN both are
  drawn as before.

## Guarantees

The gap is a missing part of the line, not a mask: SVG, PNG and PDF show it on any background. Each
render pass decides the crossings again from the coordinates, so an edit or a relayout never leaves a
stale gap. A uniform grid finds the candidate pairs, so the cost grows with the number of bonds, not
with its square.

## Limitations

- MOL, CDXML and every format other than KET drop the `crossing` value; such a structure uses the
  automatic rule.
- Two haptic lines that cross take the order rule: a haptic line carries no `crossing` value.
