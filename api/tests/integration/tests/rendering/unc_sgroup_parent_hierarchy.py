import errno
import json
import os
import sys

sys.path.append(
    os.path.normpath(
        os.path.join(os.path.abspath(__file__), "..", "..", "..", "common")
    )
)
from env_indigo import Indigo, IndigoRenderer, joinPathPy
from rendering import checkImageSimilarity

indigo = Indigo()
renderer = IndigoRenderer(indigo)
indigo.setOption("render-output-format", "png")
indigo.setOption("render-fonts", "[]")
indigo.setOption("render-background-color", "255, 255, 255")
out_dir = joinPathPy("out", __file__)
if not os.path.exists(out_dir):
    try:
        os.makedirs(out_dir)
    except OSError as error:
        if error.errno != errno.EEXIST:
            raise

ATOMS = [0, 1, 2]
COMPONENT = {"id": 1, "type": "COM", "atoms": ATOMS, "componentOrder": 1}
REPEAT = {"id": 2, "parentId": 1, "type": "SRU", "atoms": ATOMS}
MIXTURE = {"id": 3, "parentId": 2, "type": "MIX", "atoms": ATOMS}
OTHER_COMPONENT = {
    "id": 2,
    "type": "COM",
    "atoms": ATOMS,
    "componentOrder": 2,
}
OTHER_MIXTURE = {"id": 3, "parentId": 2, "type": "MIX", "atoms": ATOMS}
FIRST_MIXTURE = {"id": 4, "parentId": 1, "type": "MIX", "atoms": ATOMS}


def render(groups, filename):
    document = {
        "root": {"nodes": [{"$ref": "mol0"}]},
        "mol0": {
            "type": "molecule",
            "atoms": [
                {"label": "C", "location": [0.0, 0.0, 0.0]},
                {"label": "C", "location": [1.0, 0.0, 0.0]},
                {"label": "O", "location": [2.0, 0.0, 0.0]},
            ],
            "bonds": [
                {"type": 1, "atoms": [0, 1]},
                {"type": 1, "atoms": [1, 2]},
            ],
            "sgroups": groups,
        },
    }
    molecule = indigo.loadMolecule(json.dumps(document))
    path = joinPathPy("out/" + filename, __file__)
    renderer.renderToFile(molecule, path)
    with open(path, "rb") as image:
        return image.read()


first = render([COMPONENT, REPEAT, MIXTURE], "unc-parent-root-first.png")
second = render([REPEAT, COMPONENT, MIXTURE], "unc-parent-middle-first.png")
print(
    checkImageSimilarity(
        "unc-parent-root-first.png", "unc-parent-tree.png", shared=True
    )
)
print(
    "Explicit parents render the same in both orders = {}".format(
        first == second
    )
)
first = render(
    [COMPONENT, OTHER_COMPONENT, OTHER_MIXTURE, FIRST_MIXTURE],
    "unc-parent-trees-first.png",
)
second = render(
    [OTHER_MIXTURE, COMPONENT, OTHER_COMPONENT, FIRST_MIXTURE],
    "unc-parent-trees-second.png",
)
print(
    checkImageSimilarity(
        "unc-parent-trees-first.png", "unc-parent-trees.png", shared=True
    )
)
print(
    "Separate parent trees render the same in both orders = {}".format(
        first == second
    )
)
