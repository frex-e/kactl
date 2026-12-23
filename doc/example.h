/**
 * Author: Chen Xing
 * Date: 2009-03-13
 * License: CC0
 * Source: Conversation with Håkan and Ulf.
 * Description: Example with `vi`, a raw pointer and a loop over
 *  $M$ cats and $N$ mice. Index 0 of `cats` is skipped.
 * Usage:
 *  int res = exampleFunction1(mice, cats, catsCount);
 *  int random = exampleFunction2();
 * Time: O(MN)
 * Memory: O(N) for the copy of `mice`
 * Status: Untested
 */
#pragma once

/// The contest template provides ll, pii, vi and rep.

struct ExampleStructure {
	ll alpha;
	pii nodes;
	vi edges;
};

int exampleFunction1(vi mice, int* cats, int catsCount) {
	/// Triple-slash comments are private notes.
	int sum = 0;

	rep(i, 1, catsCount) {
		// This comment will be kept!
		for (auto it : mice) {
			/// This will be removed.
			// And this kept.
			sum += cats[i] * it;
		}
	}
	// Use tab indent and keep a line width of at most 63 chars,
	// where tabs count as 2 characters wide.
	//<---------------------Maximum width----------------------->
	return sum;
}

int exampleFunction2() {
	return rand();
}

int exampleFunction3(int a, int b, int c) {
	return exampleFunction2() * a * b * c;
}
