/**
 * Author: Ulf Lundstrom
 * Date: 2009-03-21
 * License: CC0
 * Source:
 * Description: Returns the shortest distance between point
 *  `p` and the line segment from point `s` to
 *  `e`. Both segment endpoints s and e are included.
 * Figure: SegmentDistance
 * Usage:
 * 	complex<double> a, b(2,2), p(1,1);
 * 	bool onSegment = segDist(a,b,p) < 1e-10;
 * Status: tested
 */
#pragma once

#include "Point.h"

double segDist(pp s, pp e, pp p) {
	if (s==e) return abs(p-s);
	auto d = norm(e-s), t = min(d,max(.0,dotp(p-s, e-s)));
	return abs((p-s)*d-(e-s)*t)/d;
}
