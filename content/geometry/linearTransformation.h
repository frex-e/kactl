/**
 * Author: Per Austrin, Ulf Lundstrom
 * Date: 2009-04-09
 * License: CC0
 * Source:
 * Description: Apply the linear transformation (translation,
 *  rotation and scaling) which takes line
 *  `p0`-`p1` to line `q0`-`q1` to
 *  point `r`.
 * Figure: linearTransformation
 * Status: not tested
 */
#pragma once

#include "Point.h"

pp linearTransformation(pp p0, pp p1, pp q0, pp q1, pp r) {
	return q0 + (r-p0) * (q1-q0) / (p1-p0);
}
