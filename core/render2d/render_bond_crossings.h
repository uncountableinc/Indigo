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

#ifndef __render_bond_crossings_h__
#define __render_bond_crossings_h__

#include "math/algebra.h"

#include <cmath>
#include <vector>

namespace indigo
{

    // A drawn straight line that can cross another one: a bond from atom centre to atom centre, or a
    // haptic line from a metal to the centre of its attachment group. Positions are canvas positions,
    // with y growing down the page.
    struct CrossingSegment
    {
        Vec2f begin;
        Vec2f end;
        // The atom at each end, or -1 for the centre of a group.
        int beginAtom = -1;
        int endAtom = -1;
        // The crossing value: 1 in front, 0 automatic, -1 behind.
        int rank = 0;
        // Half the width the segment covers when it is in front.
        float halfWidth = 0;
        // Whether the segment is drawn in pieces when it is behind.
        bool cut = true;
        // A haptic line: the members of its group, and which end is the group centre.
        std::vector<int> groupAtoms;
        bool groupAtEnd = true;
        // The length that the atom label at each end hides.
        float hiddenBegin = 0;
        float hiddenEnd = 0;
    };

    // A stretch of a segment that is not drawn, as distances along it from its begin point.
    struct CrossingGap
    {
        float from = 0;
        float to = 0;
    };

    // Finds each pair of segments that cross at an interior point of both and share no atom, and
    // decides which one is in front: the higher rank, then the haptic rule, then the later segment.
    // A gap keeps its clearance past the front line. A visible piece shorter than 0.15 bond length is dropped
    // with the rest of its side, and the gap narrows only when no piece would be left, never below the front line.
    // The segments come in KET order. Returns, for each segment, the sorted gaps it draws behind.
    std::vector<std::vector<CrossingGap>> findCrossingGaps(const std::vector<CrossingSegment>& segments, float bondLength);

    // Draws the line from a to b without the parts that fall into a gap. The gaps are distances along
    // the axis that starts at axisBegin and runs along the unit vector axisDir.
    template <typename DrawLine>
    void drawLineWithGaps(const std::vector<CrossingGap>& gaps, const Vec2f& axisBegin, const Vec2f& axisDir, const Vec2f& a, const Vec2f& b, DrawLine drawLine)
    {
        const float sa = Vec2f::dot(a - axisBegin, axisDir);
        const float sb = Vec2f::dot(b - axisBegin, axisDir);
        if (gaps.empty() || std::abs(sb - sa) < 1e-6f)
        {
            drawLine(a, b);
            return;
        }

        const bool forward = sa < sb;
        const Vec2f& first = forward ? a : b;
        const Vec2f& last = forward ? b : a;
        const float s0 = forward ? sa : sb;
        const float s1 = forward ? sb : sa;
        auto at = [&](float s) { return first + (last - first) * ((s - s0) / (s1 - s0)); };

        float start = s0;
        for (const CrossingGap& gap : gaps)
        {
            if (gap.to <= start || gap.from >= s1)
                continue;
            if (gap.from > start)
                drawLine(at(start), at(gap.from));
            start = gap.to;
        }
        if (start < s1)
            drawLine(at(start), last);
    }

}

#endif
