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

#ifndef __molecule_bond_displays__
#define __molecule_bond_displays__

#include <map>

#include "base_c/defs.h"

#ifdef _WIN32
#pragma warning(push)
#pragma warning(disable : 4251)
#endif

namespace indigo
{
    class BaseMolecule;

    class DLLEXPORT MoleculeBondDisplays
    {
    public:
        void clear();

        // A display applies only to a single, double, triple or aromatic bond without stereo:
        // on any other bond the stored value reads as BOND_DISPLAY_NONE.
        int getDisplay(const BaseMolecule& mol, int bond_idx) const;
        bool exists(const BaseMolecule& mol) const;
        void setDisplay(int bond_idx, int display);

        void removeBond(int bond_idx);
        void moveBond(int src_bond_idx, int dst_bond_idx);
        void copyBond(const MoleculeBondDisplays& source, int src_bond_idx, int dst_bond_idx);

    private:
        std::map<int, int> _displays;
    };

} // namespace indigo

#ifdef _WIN32
#pragma warning(pop)
#endif

#endif
