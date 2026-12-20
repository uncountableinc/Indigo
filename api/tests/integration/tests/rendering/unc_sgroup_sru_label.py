import errno
import hashlib
import json
import os
import re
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


def load_sru(label):
    ket = {
        "root": {"nodes": [{"$ref": "mol0"}]},
        "mol0": {
            "type": "molecule",
            "atoms": [
                {"label": "C", "location": [0, 0, 0]},
                {"label": "C", "location": [1, 0, 0]},
                {"label": "C", "location": [2, 0, 0]},
                {"label": "C", "location": [3, 0, 0]},
            ],
            "bonds": [
                {"type": 1, "atoms": [0, 1]},
                {"type": 1, "atoms": [1, 2]},
                {"type": 1, "atoms": [2, 3]},
            ],
            "sgroups": [
                {
                    "type": "SRU",
                    "atoms": [1, 2],
                    "subscript": label,
                    "connectivity": "HT",
                }
            ],
        },
    }
    return indigo.loadMolecule(json.dumps(ket))


output_dir = joinPathPy("out", __file__)
if not os.path.exists(output_dir):
    try:
        os.makedirs(output_dir)
    except OSError as error:
        if error.errno != errno.EEXIST:
            raise

indigo.setOption("render-svg-unique-id", False)
for label, filename in (
    ("7-9", "unc_sru_range.png"),
    ("%s%n", "unc_sru_percent.png"),
):
    molecule = load_sru(label)
    indigo.setOption("render-output-format", "png")
    renderer.renderToFile(molecule, os.path.join(output_dir, filename))
    print(
        checkImageSimilarity(filename, "sgroup_label/" + filename, shared=True)
    )

    indigo.setOption("render-output-format", "svg")
    svg = "".join(chr(b & 0xFF) for b in renderer.renderToBuffer(molecule))
    glyphs = re.findall('href="#glyph-([0-9]+-[0-9]+)"', svg)
    print("%s glyphs: %s" % (label, " ".join(glyphs)))
    outlines = re.findall(
        '<g id="glyph-[0-9]+-[0-9]+">.*?</g>', svg, re.DOTALL
    )
    digest = hashlib.sha256("".join(outlines).encode("utf-8")).hexdigest()
    print("%s glyph outlines: %s" % (label, digest))

if isIronPython():
    renderer.Dispose()
    indigo.Dispose()
