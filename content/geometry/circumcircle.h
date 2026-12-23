/**
 * Author: Ulf Lundstrom
 * Date: 2009-04-11
 * License: CC0
 * Source: http://en.wikipedia.org/wiki/Circumcircle
 * Description: The circumcircle of a triangle is the circle
 *  intersecting all three vertices. `ccRadius` returns
 *  the radius of the circle going through points A, B and C
 *  and `ccCenter` returns the center of the same
 *  circle.
 * Figure: circumcircle
 * Status: tested
 */
#pragma once

#include "Point.h"

double ccRadius(pp A, pp B, pp C) {
	return abs(B-A)*abs(C-B)*abs(A-C)/
			abs(crossp(B-A, C-A))/2.0;
}
pp ccCenter(pp A, pp B, pp C) {
	pp b = C-A, c = B-A;
	return A + perp(b*norm(c)-c*norm(b))/crossp(b, c)/2.0;
}
