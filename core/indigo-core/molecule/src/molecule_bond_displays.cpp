/****************************************************************************
 * Copyright (C) from 2009 to Present EPAM Systems.
 *
 * This file is part of Indigo toolkit.
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 * http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 ***************************************************************************/

#include "molecule/molecule_bond_displays.h"

#include "molecule/base_molecule.h"

using namespace indigo;

void MoleculeBondDisplays::clear()
{
    _displays.clear();
}

int MoleculeBondDisplays::getDisplay(const BaseMolecule& mol, int bond_idx) const
{
    auto display = _displays.find(bond_idx);
    if (display == _displays.end())
        return BOND_DISPLAY_NONE;
    if (mol.getBondDirection(bond_idx) != BOND_DIRECTION_MONO || mol.cis_trans.isIgnored(bond_idx))
        return BOND_DISPLAY_NONE;
    int order = mol.getBondOrder(bond_idx);
    if (order < BOND_SINGLE || order > BOND_AROMATIC)
        return BOND_DISPLAY_NONE;
    return display->second;
}

bool MoleculeBondDisplays::exists(const BaseMolecule& mol) const
{
    for (int i = mol.edgeBegin(); i < mol.edgeEnd(); i = mol.edgeNext(i))
        if (getDisplay(mol, i) != BOND_DISPLAY_NONE)
            return true;
    return false;
}

void MoleculeBondDisplays::setDisplay(int bond_idx, int display)
{
    if (display == BOND_DISPLAY_NONE)
        _displays.erase(bond_idx);
    else
        _displays[bond_idx] = display;
}

void MoleculeBondDisplays::removeBond(int bond_idx)
{
    _displays.erase(bond_idx);
}

void MoleculeBondDisplays::moveBond(int src_bond_idx, int dst_bond_idx)
{
    auto display = _displays.find(src_bond_idx);
    if (display != _displays.end())
    {
        _displays[dst_bond_idx] = display->second;
        _displays.erase(display);
    }
}

void MoleculeBondDisplays::copyBond(const MoleculeBondDisplays& source, int src_bond_idx, int dst_bond_idx)
{
    auto display = source._displays.find(src_bond_idx);
    if (display != source._displays.end())
        _displays[dst_bond_idx] = display->second;
}
