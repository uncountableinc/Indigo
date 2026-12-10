import math
import os
import re
import sys

sys.path.append(
    os.path.normpath(
        os.path.join(os.path.abspath(__file__), "..", "..", "..", "common")
    )
)
from env_indigo import *  # noqa

indigo = Indigo()
renderer = IndigoRenderer(indigo)
indigo.setOption("render-output-format", "svg")
indigo.setOption("render-label-mode", "hetero")
indigo.setOption("ignore-stereochemistry-errors", True)

# cairo writes each stroked line as one path of a move and a line, in the
# coordinates the renderer drew it in: y down the page, mean bond length 1.
LINE = re.compile(r'd="M (\S+) (\S+) L (\S+) (\S+) "')


def drawn_lines(mol):
    # Each bond in KET order, then each haptic line, from end to end.
    xyz = dict((a.index(), a.xyz()) for a in mol.iterateAtoms())
    bonds = [
        (b.source().index(), b.destination().index())
        for b in mol.iterateBonds()
    ]
    scale = len(bonds) / sum(
        math.hypot(xyz[a][0] - xyz[b][0], xyz[a][1] - xyz[b][1])
        for a, b in bonds
    )
    left = min(p[0] for p in xyz.values())
    top = max(p[1] for p in xyz.values())
    pos = dict(
        (i, ((p[0] - left) * scale, (top - p[1]) * scale))
        for i, p in xyz.items()
    )
    lines = [("bond %d-%d" % (a, b), pos[a], pos[b]) for a, b in bonds]
    for bond in mol.iterateHapticBonds():
        ends = [bond.hapticBondBegin(), bond.hapticBondEnd()]
        group = [e for e in ends if e.isAttachmentGroup()][0]
        metal = [e for e in ends if not e.isAttachmentGroup()][0].index()
        members = [pos[a.index()] for a in group.iterateAtoms()]
        centre = tuple(sum(c) / len(members) for c in zip(*members))
        lines.append(("haptic %d" % metal, pos[metal], centre))
    return lines


def gaps(line, pieces):
    # The stretches of the line axis that its pieces cover, the parallel
    # lines of a double or triple bond included, and the holes between them.
    _, (ax, ay), (bx, by) = line
    length = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / length, (by - ay) / length
    stretches = []
    for piece in pieces:
        s = [(x - ax) * ux + (y - ay) * uy for x, y in piece]
        d = [(x - ax) * uy - (y - ay) * ux for x, y in piece]
        on_axis = abs(d[0]) < 0.2 and abs(d[0] - d[1]) < 0.01
        if on_axis and -0.05 < min(s) and max(s) < length + 0.05:
            stretches.append((min(s), max(s)))
    holes = []
    covered = None
    for start, end in sorted(stretches):
        if covered is not None and start > covered + 1e-3:
            holes.append((covered / length, start - covered))
        covered = end if covered is None else max(covered, end)
    return holes


# An any bond needs a query molecule.
for name, load in [
    ("crossing_values.ket", indigo.loadMoleculeFromFile),
    ("metallocene.ket", indigo.loadMoleculeFromFile),
    ("crossing.ket", indigo.loadMoleculeFromFile),
    ("crossing_any.ket", indigo.loadQueryMoleculeFromFile),
    ("crossing_v2000.mol", indigo.loadMoleculeFromFile),
    ("crossing_v3000.mol", indigo.loadMoleculeFromFile),
    ("crossing.cdxml", indigo.loadMoleculeFromFile),
    ("metallocene_v3000.mol", indigo.loadMoleculeFromFile),
    ("metallocene.cdxml", indigo.loadMoleculeFromFile),
]:
    path = joinPathPy("molecules/crossing_bonds/" + name, __file__)
    mol = load(path)
    svg = "".join(chr(b & 0xFF) for b in renderer.renderToBuffer(mol))
    pieces = [
        ((float(m[0]), float(m[1])), (float(m[2]), float(m[3])))
        for m in LINE.findall(svg)
    ]
    print("*** %s ***" % name)
    for line in drawn_lines(mol):
        for start, length in gaps(line, pieces):
            print("%s: gap %.2f from %.2f" % (line[0], length, start))

if isIronPython():
    renderer.Dispose()
    indigo.Dispose()
