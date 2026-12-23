/**
 * Author: Ulf Lundstrom
 * Date: 2009-03-21
 * License: CC0
 * Source: Basic math
 * Description: Returns the signed distance between point
 *  `p` and the line containing points `a` and
 *  `b`. Positive value on left side and negative on
 *  right as seen from `a` towards `b`.
 *  `a==b` gives nan. In 3D use
 *  `(b-a).cross(p-a).dist()/(b-a).dist()` with
 *  `Point3D`; that distance is non-negative.
 * Figure: lineDistance
 * Status: tested
 */
#pragma once

#include "Point.h"

double lineDist(pp a, pp b, pp p) {
	return crossp(b-a, p-a)/dist(b-a);
}
