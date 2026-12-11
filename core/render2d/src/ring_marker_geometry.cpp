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

#include "ring_marker_geometry.h"

#include <cmath>

using namespace indigo;

namespace
{

    constexpr float RING_MARKER_AXIS_RATIO_THRESHOLD = 0.95f;
    constexpr float RING_MARKER_EPSILON = 1e-6f;
    constexpr float RING_MARKER_SCALE = 0.75f;

    bool isConvex(const std::vector<Vec2f>& points)
    {
        float sign = 0;
        for (size_t i = 0; i < points.size(); ++i)
        {
            const Vec2f& a = points[i];
            const Vec2f& b = points[(i + 1) % points.size()];
            const Vec2f& c = points[(i + 2) % points.size()];
            float cross = (b.x - a.x) * (c.y - b.y) - (b.y - a.y) * (c.x - b.x);
            if (std::fabs(cross) < RING_MARKER_EPSILON)
                continue;
            if (sign == 0)
                sign = cross;
            else if (sign * cross < 0)
                return false;
        }
        return sign != 0;
    }
}

RingMarkerGeometry indigo::fitRingMarkerGeometry(const std::vector<Vec2f>& points)
{
    RingMarkerGeometry geometry;
    if (points.empty())
        return geometry;

    for (const Vec2f& point : points)
    {
        geometry.center.x += point.x;
        geometry.center.y += point.y;
    }
    geometry.center.x /= static_cast<float>(points.size());
    geometry.center.y /= static_cast<float>(points.size());

    float minEdgeDistance = -1;
    for (size_t i = 0; i < points.size(); ++i)
    {
        const Vec2f& point = points[i];
        Vec2f offset(point.x - geometry.center.x, point.y - geometry.center.y);
        const Vec2f& next = points[(i + 1) % points.size()];
        Vec2f edge(next.x - point.x, next.y - point.y);
        float edgeLength = edge.length();
        if (edgeLength == 0)
            return geometry;
        Vec2f normal(-edge.y / edgeLength, edge.x / edgeLength);
        float distance = std::fabs(offset.x * normal.x + offset.y * normal.y);
        if (minEdgeDistance < 0 || distance < minEdgeDistance)
            minEdgeDistance = distance;
    }
    geometry.radius = minEdgeDistance;

    if (points.size() < 3 || !isConvex(points))
        return geometry;

    float covarianceXX = 0;
    float covarianceXY = 0;
    float covarianceYY = 0;
    for (const Vec2f& point : points)
    {
        float x = point.x - geometry.center.x;
        float y = point.y - geometry.center.y;
        covarianceXX += x * x;
        covarianceXY += x * y;
        covarianceYY += y * y;
    }
    covarianceXX /= static_cast<float>(points.size());
    covarianceXY /= static_cast<float>(points.size());
    covarianceYY /= static_cast<float>(points.size());

    float discriminant = sqrt((covarianceXX - covarianceYY) * (covarianceXX - covarianceYY) + 4 * covarianceXY * covarianceXY);
    float eigenvalueMax = (covarianceXX + covarianceYY + discriminant) / 2;
    float eigenvalueMin = (covarianceXX + covarianceYY - discriminant) / 2;
    if (eigenvalueMax <= 0 || eigenvalueMin <= 0 || sqrt(eigenvalueMin / eigenvalueMax) >= RING_MARKER_AXIS_RATIO_THRESHOLD)
        return geometry;

    float majorAxisLength = sqrt(eigenvalueMax);
    float minorAxisLength = sqrt(eigenvalueMin);
    float minScale = -1;
    for (size_t i = 0; i < points.size(); ++i)
    {
        const Vec2f& point = points[i];
        const Vec2f& next = points[(i + 1) % points.size()];
        Vec2f edge(next.x - point.x, next.y - point.y);
        float edgeLength = edge.length();
        Vec2f normal(-edge.y / edgeLength, edge.x / edgeLength);
        float normalVariance = (normal.x * normal.x * covarianceXX) + (2 * normal.x * normal.y * covarianceXY) + (normal.y * normal.y * covarianceYY);
        if (normalVariance <= 0)
            return geometry;
        float scale = std::fabs((point.x - geometry.center.x) * normal.x + (point.y - geometry.center.y) * normal.y) / sqrt(normalVariance);
        if (minScale < 0 || scale < minScale)
            minScale = scale;
    }
    if (minScale <= 0)
        return geometry;

    float scale = RING_MARKER_SCALE * minScale;
    geometry.useEllipse = true;
    geometry.radiusX = scale * majorAxisLength;
    geometry.radiusY = scale * minorAxisLength;
    geometry.rotation = 0.5f * atan2(2 * covarianceXY, covarianceXX - covarianceYY);
    return geometry;
}
