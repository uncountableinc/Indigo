import os
import sys

sys.path.append(
    os.path.normpath(
        os.path.join(os.path.abspath(__file__), "..", "..", "..", "common")
    )
)
from env_indigo import *  # noqa
from rendering import checkImageSimilarity

indigo = Indigo()
renderer = IndigoRenderer(indigo)
indigo.setOption("render-output-format", "svg")
indigo.setOption("render-svg-unique-id", False)
indigo.setOption("render-fonts", "[]")
indigo.setOption("render-background-color", "255, 255, 255")

KET_TEMPLATE = """{
  "root": { "nodes": [ { "$ref": "mol0" } ] },
  "mol0": {
    "type": "molecule",
    "atoms": [
      { "label": "C", "location": [0.0, 0.0, 0.0] },
      { "label": "C", "location": [1.0, 0.0, 0.0] },
      { "label": "O", "location": [2.0, 0.0, 0.0] }
    ],
    "bonds": [ { "type": 1, "atoms": [0, 1] }, { "type": 1, "atoms": [1, 2] } ],
    "sgroups": [ SGROUP ]
  }
}"""


def render_svg(sgroup):
    mol = indigo.loadMolecule(KET_TEMPLATE.replace("SGROUP", sgroup))
    return bytes(renderer.renderToBuffer(mol)).decode("utf-8")


def render_png(sgroup, filename):
    indigo.setOption("render-output-format", "png")
    mol = indigo.loadMolecule(KET_TEMPLATE.replace("SGROUP", sgroup))
    renderer.renderToFile(mol, joinPathPy("out/" + filename, __file__))
    result = checkImageSimilarity(filename, shared=True)
    indigo.setOption("render-output-format", "svg")
    return result


def render_paths(sgroup):
    return render_svg(sgroup).count("<path")


# Cairo draws each label character as one <use> of a shared glyph path, so a
# longer label adds a <use> but can add no <path>.
def render_glyphs(sgroup):
    return render_svg(sgroup).count("<use")


baseline = render_paths('{ "type": "MON", "atoms": [0, 1, 2] }')

CASES = (
    ("COM", '{ "type": "COM", "atoms": [0, 1, 2], "componentOrder": 2 }'),
    (
        "COM subscript",
        '{ "type": "COM", "atoms": [0, 1, 2], "componentOrder": 2, "subscript": "c" }',
    ),
    (
        "COM legacy compno",
        '{ "type": "COM", "atoms": [0, 1, 2], "compno": 2 }',
    ),
    ("MIX", '{ "type": "MIX", "atoms": [0, 1, 2] }'),
    (
        "MIX subscript",
        '{ "type": "MIX", "atoms": [0, 1, 2], "subscript": "mix" }',
    ),
)

print("*** formulation s-groups render brackets and a label ***")
for name, sgroup in CASES:
    print(
        "{0}: more paths than MON = {1}".format(
            name, render_paths(sgroup) > baseline
        )
    )

# Ketcher saves the "c" subscript with each component, so the order must follow it.
unnumbered = render_glyphs(
    '{ "type": "COM", "atoms": [0, 1, 2], "subscript": "c" }'
)

print("*** a component label shows its order after the subscript ***")
for name, sgroup in CASES[:3]:
    print(
        "{0}: more glyphs than unnumbered COM = {1}".format(
            name, render_glyphs(sgroup) > unnumbered
        )
    )

print("*** nested formulation brackets leave space for the inner bracket ***")
SAME_ATOM_CASES = (
    (
        "MIX first",
        '{ "type": "MIX", "atoms": [0, 1, 2] }, { "type": "COM", "atoms": [0, 1, 2], "componentOrder": 1 }',
    ),
    (
        "COM first",
        '{ "type": "COM", "atoms": [0, 1, 2], "componentOrder": 1 }, { "type": "MIX", "atoms": [0, 1, 2] }',
    ),
    (
        "Two components",
        '{ "type": "MIX", "atoms": [0, 1, 2] }, { "type": "COM", "atoms": [0, 1], "componentOrder": 1 }, '
        '{ "type": "COM", "atoms": [2], "componentOrder": 2 }',
    ),
)
for name, sgroup in SAME_ATOM_CASES:
    filename = "nested-%s.png" % name.lower().replace(" ", "-")
    print(
        "{0}: {1}".format(
            name,
            render_png(sgroup, filename),
        )
    )
