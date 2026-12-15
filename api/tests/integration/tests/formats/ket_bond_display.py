import json
import os
import sys

sys.path.append(
    os.path.normpath(
        os.path.join(os.path.abspath(__file__), "..", "..", "..", "common")
    )
)
from common.util import compare_diff  # noqa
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

root = joinPathPy("molecules/", __file__)
ref_path = joinPathPy("ref/", __file__)


def load(name):
    return indigo.loadMoleculeFromFile(os.path.join(root, name + ".ket"))


def bold_bonds(obj):
    ket = json.loads(obj.json())
    result = []
    for node in ket["root"]["nodes"]:
        if "$ref" not in node:
            continue
        name = node["$ref"]
        for bond in ket[name].get("bonds", []):
            if bond.get("display") == "bold":
                atoms = bond["atoms"]
                result.append(
                    "%s:%d-%d(type %d)"
                    % (name, atoms[0], atoms[1], bond["type"])
                )
    return ", ".join(result) or "none"


print("*** KET bond display ***")

mol = load("bond_display_bold")
compare_diff(ref_path, "bond_display_bold.ket", mol.json())
print("loaded: " + bold_bonds(mol))

external = indigo.loadMoleculeFromFile(
    os.path.join(root, "cdxml2", "960_bug_superatom.cdxml")
)
print("CDXML imported: " + bold_bonds(external))

cdxml = mol.cdxml()
compare_diff(ref_path, "bond_display_bold.cdxml", cdxml)
print("CDXML roundtrip: " + bold_bonds(indigo.loadMolecule(cdxml)))

non_ring_cdxml = indigo.loadMolecule(load("bond_display_bold_chain").cdxml())
print(
    "non-ring CDXML roundtrip: %s, stereo: %d"
    % (bold_bonds(non_ring_cdxml), non_ring_cdxml.getBond(0).bondStereo())
)

cdx = mol.b64cdx()
compare_diff(ref_path, "bond_display_bold.b64cdx", cdx)
print("CDX roundtrip: " + bold_bonds(indigo.loadMolecule(cdx)))

plain = load("bond_display_plain")
print("plain output has a display key: %s" % ('"display"' in plain.json()))
print(
    "canonical SMILES equal: %s"
    % (mol.canonicalSmiles() == plain.canonicalSmiles())
)

query = indigo.loadQueryMoleculeFromFile(
    os.path.join(root, "bond_display_bold.ket")
)
print("query: " + bold_bonds(query))

print("clone: " + bold_bonds(mol.clone()))
print("submolecule: " + bold_bonds(mol.getSubmolecule([3, 4, 5, 0]).clone()))

merged = load("bond_display_plain")
merged.merge(load("bond_display_bold"))
print("merge: " + bold_bonds(merged))

edited = load("bond_display_bold")
edited.removeBonds([2])
print("plain bond removed: " + bold_bonds(edited))
edited.removeBonds([4])
edited.getAtom(4).addBond(edited.getAtom(5), 1)
print("bold bond removed and re-added: " + bold_bonds(edited))

edited = load("bond_display_bold")
edited.removeAtoms([4])
edited.addAtom("C").addBond(edited.getAtom(3), 1)
print("atom removed and re-added: " + bold_bonds(edited))

for action in ["layout", "clean2d", "aromatize", "dearomatize"]:
    acted = load("bond_display_bold")
    getattr(acted, action)()
    print("%s: %s" % (action, bold_bonds(acted)))

hydrogens = load("bond_display_bold")
hydrogens.unfoldHydrogens()
print("unfold hydrogens: " + bold_bonds(hydrogens))
hydrogens.foldHydrogens()
print("fold hydrogens: " + bold_bonds(hydrogens))
print(
    "canonical SMILES after hydrogens: %s"
    % (hydrogens.canonicalSmiles() == plain.canonicalSmiles())
)

indigo.setOption("json-saving-add-stereo-desc", True)
print("CIP: " + bold_bonds(load("bond_display_bold")))
indigo.setOption("json-saving-add-stereo-desc", False)

print("*** KET bond display errors ***")
errors = [
    ("bond_display_unknown", indigo.loadMoleculeFromFile),
    ("bond_display_stereo", indigo.loadMoleculeFromFile),
    ("bond_display_any_bond", indigo.loadQueryMoleculeFromFile),
]
for name, loader in errors:
    try:
        loader(os.path.join(root, name + ".ket"))
        print("%s: no error" % name)
    except IndigoException as e:
        print("%s: %s" % (name, getIndigoExceptionText(e)))
