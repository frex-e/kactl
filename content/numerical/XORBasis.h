/**
 * Author: me
 * Date: 2026-08-16
 * License: CC0
 * Source: me
 * Description: Incremental XOR basis (span of vectors over
 *  $\mathbb F_2$). Insert online; \texttt{x} is in the span iff it
 *  reduces to 0. Span size is $2^{|\texttt{basis}|}$.
 *  For wider values, use a bitset with XOR, a zero test
 *  and comparison from the most significant word down.
 *  For RREF up to row order, uncomment the loop in
 *  \texttt{add}. Insert rows of $[A \mid b]$ with $b$ in
 *  bit 0. A row equal to 1 means no solution. Otherwise
 *  set free variables to 0. In each row the highest set
 *  bit identifies the pivot variable and bit 0 gives
 *  its value.
 * Time: $O(1 + |basis|)$ per insert or query for unsigned
 * Status: stress-tested
 */
#pragma once

struct XorBasis {
	vector<unsigned> basis;
	void add(unsigned x) {
		rep(i,0,sz(basis)) x = min(x, x ^ basis[i]);
		// for (auto& v : basis) v = min(v, v ^ x);
		if (x) basis.push_back(x);
	}
	bool inSpan(unsigned x) {
		rep(i,0,sz(basis)) x = min(x, x ^ basis[i]);
		return x == 0;
	}
};
