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

#include <cmath>
#include <vector>

#include <gtest/gtest.h>

#include "ring_marker_geometry.h"

using namespace indigo;

namespace
{

    std::vector<Vec2f> hexagon(float x_scale, float y_scale, float rotation = 0)
    {
        std::vector<Vec2f> points;
        for (int i = 0; i < 6; ++i)
        {
            float angle = static_cast<float>(i) * static_cast<float>(M_PI) / 3;
            Vec2f point(x_scale * cos(angle), y_scale * sin(angle));
            point.rotate(rotation);
            points.push_back(point);
        }
        return points;
    }

    float ellipseSupport(const RingMarkerGeometry& geometry, Vec2f normal)
    {
        normal.rotate(-geometry.rotation);
        return sqrt(geometry.radiusX * geometry.radiusX * normal.x * normal.x + geometry.radiusY * geometry.radiusY * normal.y * normal.y);
    }

}

TEST(RingMarkerGeometry, RegularRingUsesCircle)
{
    const auto geometry = fitRingMarkerGeometry(hexagon(1, 1));
    ASSERT_FALSE(geometry.useEllipse);
    ASSERT_NEAR(geometry.radius, 0.866025f, 1e-5f);
}

TEST(RingMarkerGeometry, FlattenedRingUsesEllipse)
{
    const auto geometry = fitRingMarkerGeometry(hexagon(2, 1));
    ASSERT_TRUE(geometry.useEllipse);
    ASSERT_GT(geometry.radiusX, geometry.radiusY);
}

TEST(RingMarkerGeometry, RotationPreservesEllipseOrientation)
{
    const auto geometry = fitRingMarkerGeometry(hexagon(2, 1, static_cast<float>(M_PI) / 4));
    ASSERT_TRUE(geometry.useEllipse);
    ASSERT_NEAR(geometry.rotation, static_cast<float>(M_PI) / 4, 1e-5f);
}

TEST(RingMarkerGeometry, AxisRatioThresholdIsStrict)
{
    ASSERT_FALSE(fitRingMarkerGeometry(hexagon(1, 0.96f)).useEllipse);
    ASSERT_TRUE(fitRingMarkerGeometry(hexagon(1, 0.94f)).useEllipse);
}

TEST(RingMarkerGeometry, FusedRingsFitIndependently)
{
    auto first = hexagon(2, 1);
    auto second = hexagon(2, 1);
    for (auto& point : second)
        point.x += 3;
    ASSERT_TRUE(fitRingMarkerGeometry(first).useEllipse);
    ASSERT_TRUE(fitRingMarkerGeometry(second).useEllipse);
}

TEST(RingMarkerGeometry, NonConvexRingKeepsCircle)
{
    const std::vector<Vec2f> points = {{-2, 0}, {-1, 1}, {0, 0.25f}, {1, 1}, {2, 0}, {0, -1}};
    ASSERT_FALSE(fitRingMarkerGeometry(points).useEllipse);
}

TEST(RingMarkerGeometry, AsymmetricConvexRingKeepsEllipseInsideEveryEdge)
{
    const std::vector<Vec2f> points = {{-2.0f, -0.6f}, {-1.0f, 1.3f}, {0.6f, 1.0f}, {2.1f, 0.2f}, {1.0f, -1.2f}, {-1.4f, -1.0f}};
    const auto geometry = fitRingMarkerGeometry(points);
    ASSERT_TRUE(geometry.useEllipse);

    for (size_t i = 0; i < points.size(); ++i)
    {
        const Vec2f& point = points[i];
        const Vec2f& next = points[(i + 1) % points.size()];
        Vec2f edge(next.x - point.x, next.y - point.y);
        Vec2f normal(-edge.y / edge.length(), edge.x / edge.length());
        float edgeDistance = std::fabs((point.x - geometry.center.x) * normal.x + (point.y - geometry.center.y) * normal.y);
        ASSERT_LE(ellipseSupport(geometry, normal), 0.75f * edgeDistance + 1e-5f);
    }
}
