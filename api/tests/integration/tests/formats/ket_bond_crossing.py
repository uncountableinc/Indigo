import json
import os
import sys

sys.path.append(
    os.path.normpath(
        os.path.join(os.path.abspath(__file__), "..", "..", "..", "common")
    )
)
from env_indigo import (  # noqa
    Indigo,
    IndigoException,
    getIndigoExceptionText,
    joinPathPy,
)

indigo = Indigo()
indigo.setOption("json-saving-pretty", True)
indigo.setOption("json-use-native-precision", True)
indigo.setOption("json-set-native-precision", 3)
indigo.setOption("molfile-saving-skip-date", True)

root = joinPathPy("molecules/", __file__)


def load(name):
    return indigo.loadMoleculeFromFile(os.path.join(root, name + ".ket"))


def crossing_bonds(obj):
    ket = json.loads(obj.json())
    result = []
    for node in ket["root"]["nodes"]:
        name = node["$ref"]
        for bond in ket[name].get("bonds", []):
            crossing = bond.get("crossing")
            if crossing is not None:
                atoms = bond["atoms"]
                result.append(
                    "%s:%d-%d(%s)"
                    % (name, atoms[0], atoms[1], crossing)
                )
    return ", ".join(result) or "none"


print("*** KET bond crossing ***")

mol = load("bond_crossing")
print("loaded: " + crossing_bonds(mol))

plain_json = json.loads(mol.json())
for node in plain_json["root"]["nodes"]:
    for bond in plain_json[node["$ref"]].get("bonds", []):
        bond.pop("crossing", None)
plain = indigo.loadMolecule(json.dumps(plain_json))
print("file without crossing: " + crossing_bonds(plain))
print("plain output has a crossing key: %s" % ('"crossing"' in plain.json()))
print(
    "canonical SMILES equal: %s"
    % (mol.canonicalSmiles() == plain.canonicalSmiles())
)
print("molfile output has a crossing key: %s" % ("crossing" in mol.molfile()))
print("CDXML output has a crossing key: %s" % ("crossing" in mol.cdxml()))

query = indigo.loadQueryMoleculeFromFile(
    os.path.join(root, "bond_crossing.ket")
)
print("query: " + crossing_bonds(query))
print("clone: " + crossing_bonds(mol.clone()))
cleared = load("bond_crossing")
cleared.clear()
print("clear: " + crossing_bonds(cleared))
print("submolecule: " + crossing_bonds(mol.getSubmolecule([2, 1]).clone()))

merged = plain.clone()
merged.merge(load("bond_crossing"))
print("merge: " + crossing_bonds(merged))

edited = load("bond_crossing")
edited.removeBonds([0])
print("front bond removed: " + crossing_bonds(edited))
edited.removeBonds([1])
edited.getAtom(1).addBond(edited.getAtom(2), 1)
print("bond removed and re-added: " + crossing_bonds(edited))

edited = load("bond_crossing")
edited.removeAtoms([0])
edited.addAtom("C").addBond(edited.getAtom(1), 1)
print("atom removed and re-added: " + crossing_bonds(edited))

for action in ["layout", "clean2d", "aromatize", "dearomatize"]:
    acted = load("bond_crossing")
    getattr(acted, action)()
    print("%s: %s" % (action, crossing_bonds(acted)))

hydrogens = load("bond_crossing")
hydrogens.unfoldHydrogens()
print("unfold hydrogens: " + crossing_bonds(hydrogens))
hydrogens.foldHydrogens()
print("fold hydrogens: " + crossing_bonds(hydrogens))
print(
    "canonical SMILES after hydrogens: %s"
    % (hydrogens.canonicalSmiles() == plain.canonicalSmiles())
)

indigo.setOption("json-saving-add-stereo-desc", True)
print("CIP: " + crossing_bonds(load("bond_crossing")))
indigo.setOption("json-saving-add-stereo-desc", False)

print("*** KET bond crossing errors ***")
for error_name, value in [("unknown", "sideways"), ("non_string", 1)]:
    crossing = json.loads(
        open(os.path.join(root, "bond_crossing.ket"), "r").read()
    )
    crossing["mol0"]["bonds"][0]["crossing"] = value
    try:
        indigo.loadMolecule(json.dumps(crossing))
        print("bond_crossing_%s: no error" % error_name)
    except IndigoException as e:
        print(
            "bond_crossing_%s: %s"
            % (error_name, getIndigoExceptionText(e))
        )
