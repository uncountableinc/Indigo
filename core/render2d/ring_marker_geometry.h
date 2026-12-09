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

#ifndef __ring_marker_geometry_h__
#define __ring_marker_geometry_h__

#include "math/algebra.h"

#include <vector>

namespace indigo
{

    struct RingMarkerGeometry
    {
        Vec2f center;
        float radius = 0;
        bool useEllipse = false;
        float radiusX = 0;
        float radiusY = 0;
        float rotation = 0;
    };

    RingMarkerGeometry fitRingMarkerGeometry(const std::vector<Vec2f>& points);

}

#endif
