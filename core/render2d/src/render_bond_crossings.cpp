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

#include "render_bond_crossings.h"

#include <algorithm>
#include <cmath>
#include <unordered_map>

using namespace indigo;

namespace
{

    // All lengths are fractions of the bond length.
    constexpr float GAP_CLEARANCE = 0.1f;
    constexpr float GAP_MAX_HALF_LENGTH = 0.35f;
    constexpr float GAP_MIN_PIECE_LENGTH = 0.15f;
    constexpr float HAPTIC_LEVEL_TOLERANCE = 0.05f;
    constexpr float ENDPOINT_TOLERANCE = 0.01f;
    constexpr float PARALLEL_SINE = 1e-6f;
    constexpr float MAX_CELLS_PER_SEGMENT = 16;

    bool shareAtom(const CrossingSegment& a, const CrossingSegment& b)
    {
        return (a.beginAtom >= 0 && (a.beginAtom == b.beginAtom || a.beginAtom == b.endAtom)) ||
               (a.endAtom >= 0 && (a.endAtom == b.beginAtom || a.endAtom == b.endAtom));
    }

    bool inGroup(const CrossingSegment& haptic, int atom)
    {
        return std::find(haptic.groupAtoms.begin(), haptic.groupAtoms.end(), atom) != haptic.groupAtoms.end();
    }

    // The haptic rule for a haptic line and a bond of its own group: the bond is in front when the group
    // centre is above the metal, the line when it is below. 0 when it does not apply or the heights match.
    int hapticFront(const CrossingSegment& haptic, const CrossingSegment& bond, float bondLength)
    {
        if (haptic.groupAtoms.empty() || !bond.groupAtoms.empty() || !inGroup(haptic, bond.beginAtom) || !inGroup(haptic, bond.endAtom))
            return 0;
        const Vec2f& centre = haptic.groupAtEnd ? haptic.end : haptic.begin;
        const Vec2f& metal = haptic.groupAtEnd ? haptic.begin : haptic.end;
        const float rise = metal.y - centre.y;
        if (std::abs(rise) <= HAPTIC_LEVEL_TOLERANCE * bondLength)
            return 0;
        return rise > 0 ? -1 : 1;
    }

    // True when segment a is in front of segment b, which comes later in KET order.
    bool isFront(const CrossingSegment& a, const CrossingSegment& b, float bondLength)
    {
        if (a.rank != b.rank)
            return a.rank > b.rank;
        int haptic = hapticFront(a, b, bondLength);
        if (haptic == 0)
            haptic = -hapticFront(b, a, bondLength);
        return haptic > 0;
    }

    long long cellKey(int x, int y)
    {
        return (static_cast<long long>(x) << 32) ^ static_cast<unsigned int>(y);
    }

    void cellRange(const CrossingSegment& segment, float cell, int& x0, int& y0, int& x1, int& y1)
    {
        x0 = static_cast<int>(std::floor(std::min(segment.begin.x, segment.end.x) / cell));
        y0 = static_cast<int>(std::floor(std::min(segment.begin.y, segment.end.y) / cell));
        x1 = static_cast<int>(std::floor(std::max(segment.begin.x, segment.end.x) / cell));
        y1 = static_cast<int>(std::floor(std::max(segment.begin.y, segment.end.y) / cell));
    }

    void addGap(const CrossingSegment& back, const CrossingSegment& front, float t, float sine, float bondLength, std::vector<CrossingGap>& gaps)
    {
        const float length = Vec2f::dist(back.begin, back.end);
        const float at = t * length;
        const float footprint = front.halfWidth / sine;
        const float clearance = front.halfWidth + GAP_CLEARANCE * bondLength;
        const float half = std::max(footprint, std::min(clearance / sine, GAP_MAX_HALF_LENGTH * bondLength));
        const float piece = GAP_MIN_PIECE_LENGTH * bondLength;
        const float spareBegin = at - back.hiddenBegin - piece;
        const float spareEnd = length - back.hiddenEnd - at - piece;
        const float needed = std::max(spareBegin, spareEnd) >= half ? half : footprint;
        const bool vanishes = std::max(spareBegin, spareEnd) < needed;
        const bool keepsBegin = vanishes || spareBegin >= needed;
        const bool keepsEnd = vanishes || spareEnd >= needed;
        const float from = keepsBegin ? at - std::clamp(spareBegin, footprint, half) : 0.0f;
        const float to = keepsEnd ? at + std::clamp(spareEnd, footprint, half) : length;
        gaps.push_back({std::max(0.0f, from), std::min(length, to)});
    }

    void mergeGaps(std::vector<CrossingGap>& gaps)
    {
        std::sort(gaps.begin(), gaps.end(), [](const CrossingGap& a, const CrossingGap& b) { return a.from < b.from; });
        std::vector<CrossingGap> merged;
        for (const CrossingGap& gap : gaps)
        {
            if (!merged.empty() && gap.from <= merged.back().to)
                merged.back().to = std::max(merged.back().to, gap.to);
            else
                merged.push_back(gap);
        }
        gaps.swap(merged);
    }

}

std::vector<std::vector<CrossingGap>> indigo::findCrossingGaps(const std::vector<CrossingSegment>& segments, float bondLength)
{
    std::vector<std::vector<CrossingGap>> gaps(segments.size());
    if (segments.size() < 2 || bondLength <= 0)
        return gaps;

    // A cell spans a bond length, or a sixteenth of the longest segment, so one stray long bond covers few cells.
    float cell = bondLength;
    for (const CrossingSegment& segment : segments)
        cell = std::max(cell, Vec2f::dist(segment.begin, segment.end) / MAX_CELLS_PER_SEGMENT);

    std::unordered_map<long long, std::vector<int>> grid;
    for (int i = 0; i < static_cast<int>(segments.size()); ++i)
    {
        int x0, y0, x1, y1;
        cellRange(segments[i], cell, x0, y0, x1, y1);
        for (int x = x0; x <= x1; ++x)
            for (int y = y0; y <= y1; ++y)
                grid[cellKey(x, y)].push_back(i);
    }

    const float endpointTolerance = ENDPOINT_TOLERANCE * bondLength;
    std::vector<int> testedWith(segments.size(), -1);
    for (int i = 0; i < static_cast<int>(segments.size()); ++i)
    {
        const CrossingSegment& a = segments[i];
        const Vec2f r = a.end - a.begin;
        const float lengthA = r.length();
        if (lengthA <= endpointTolerance)
            continue;

        int x0, y0, x1, y1;
        cellRange(a, cell, x0, y0, x1, y1);
        for (int x = x0; x <= x1; ++x)
            for (int y = y0; y <= y1; ++y)
                for (int j : grid[cellKey(x, y)])
                {
                    if (j <= i || testedWith[j] == i)
                        continue;
                    testedWith[j] = i;

                    const CrossingSegment& b = segments[j];
                    if (shareAtom(a, b))
                        continue;
                    const Vec2f s = b.end - b.begin;
                    const float lengthB = s.length();
                    if (lengthB <= endpointTolerance)
                        continue;
                    const float denominator = Vec2f::cross(r, s);
                    const float sine = std::abs(denominator) / (lengthA * lengthB);
                    if (sine < PARALLEL_SINE)
                        continue;

                    const Vec2f q = b.begin - a.begin;
                    const float t = Vec2f::cross(q, s) / denominator;
                    const float u = Vec2f::cross(q, r) / denominator;
                    if (t * lengthA <= endpointTolerance || (1 - t) * lengthA <= endpointTolerance || u * lengthB <= endpointTolerance ||
                        (1 - u) * lengthB <= endpointTolerance)
                        continue;

                    if (isFront(a, b, bondLength))
                    {
                        if (b.cut)
                            addGap(b, a, u, sine, bondLength, gaps[j]);
                    }
                    else if (a.cut)
                        addGap(a, b, t, sine, bondLength, gaps[i]);
                }
    }

    for (std::vector<CrossingGap>& segmentGaps : gaps)
        mergeGaps(segmentGaps);
    return gaps;
}
