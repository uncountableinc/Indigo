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


def stretches(line, pieces):
    # The stretches of the line axis that its pieces cover, the parallel
    # lines of a double or triple bond included, merged where they overlap.
    _, (ax, ay), (bx, by) = line
    length = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / length, (by - ay) / length
    covered = []
    for piece in pieces:
        s = [(x - ax) * ux + (y - ay) * uy for x, y in piece]
        d = [(x - ax) * uy - (y - ay) * ux for x, y in piece]
        on_axis = abs(d[0]) < 0.2 and abs(d[0] - d[1]) < 0.01
        if on_axis and -0.05 < min(s) and max(s) < length + 0.05:
            covered.append((min(s), max(s)))
    merged = []
    for start, end in sorted(covered):
        if merged and start <= merged[-1][1] + 1e-3:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return length, merged


def gaps(line, pieces):
    # The holes between the stretches that the line draws.
    length, merged = stretches(line, pieces)
    return [
        (before[1] / length, after[0] - before[1])
        for before, after in zip(merged, merged[1:])
    ]


PIECE_FIXTURES = (
    "crossing_labelled.ket",
    "crossing_near_atom.ket",
    "crossing_cubane.ket",
)

# An any bond needs a query molecule.
for name, load in [
    ("crossing_values.ket", indigo.loadMoleculeFromFile),
    ("metallocene.ket", indigo.loadMoleculeFromFile),
    ("crossing.ket", indigo.loadMoleculeFromFile),
    ("crossing_any.ket", indigo.loadQueryMoleculeFromFile),
    ("crossing_labelled.ket", indigo.loadMoleculeFromFile),
    ("crossing_near_atom.ket", indigo.loadMoleculeFromFile),
    ("crossing_cubane.ket", indigo.loadMoleculeFromFile),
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
        # These bonds end at a label or just past the gap, so print the drawn pieces too.
        if name in PIECE_FIXTURES:
            drawn = stretches(line, pieces)[1]
            print(
                "%s: pieces %s"
                % (line[0], " ".join("%.2f" % (e - s) for s, e in drawn))
            )

if isIronPython():
    renderer.Dispose()
    indigo.Dispose()
