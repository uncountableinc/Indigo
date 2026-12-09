import json
import os
import sys

sys.path.append(
    os.path.normpath(
        os.path.join(os.path.abspath(__file__), "..", "..", "..", "common")
    )
)
from env_indigo import Indigo, joinPathPy  # noqa

indigo = Indigo()
indigo.setOption("json-saving-pretty", True)
indigo.setOption("molfile-saving-skip-date", True)


def bold_bonds(obj):
    ket = json.loads(obj.json())
    result = []
    for node in ket["root"]["nodes"]:
        name = node.get("$ref")
        if name is None:
            continue
        for bond in ket[name].get("bonds", []):
            if bond.get("display") == "bold":
                atoms = bond["atoms"]
                result.append("%s:%d-%d" % (name, atoms[0], atoms[1]))
    return ", ".join(result) or "none"


molecule_path = joinPathPy("molecules/bond_display_bold.ket", __file__)
reaction_path = joinPathPy("reactions/bond_display_bold.ket", __file__)

print("*** V3000 molecule bond display ***")
molecule = indigo.loadMoleculeFromFile(molecule_path)
indigo.setOption("molfile-saving-mode", "auto")
molecule_auto = molecule.molfile()
print("auto version: %s" % ("V3000" in molecule_auto))
print("auto display: %s" % ("DISP=BOLD" in molecule_auto))
print("auto round trip: " + bold_bonds(indigo.loadMolecule(molecule_auto)))

indigo.setOption("molfile-saving-mode", "2000")
molecule_v2000 = molecule.molfile()
print("V2000 display: %s" % ("DISP=BOLD" in molecule_v2000))
print("V2000 round trip: " + bold_bonds(indigo.loadMolecule(molecule_v2000)))

print("*** V3000 reaction bond display ***")
reaction = indigo.loadReactionFromFile(reaction_path)
indigo.setOption("molfile-saving-mode", "auto")
reaction_auto = reaction.rxnfile()
print("auto version: %s" % ("$RXN V3000" in reaction_auto))
print("auto display: %s" % ("DISP=BOLD" in reaction_auto))
print("auto round trip: " + bold_bonds(indigo.loadReaction(reaction_auto)))

indigo.setOption("molfile-saving-mode", "2000")
reaction_v2000 = reaction.rxnfile()
print("V2000 display: %s" % ("DISP=BOLD" in reaction_v2000))
print("V2000 round trip: " + bold_bonds(indigo.loadReaction(reaction_v2000)))
