/**
 * Author: Lukas Polacek
 * Date: 2009-10-30
 * License: CC0
 * Source: folklore/TopCoder
 * Description: Point updates and prefix sums.
 *  \texttt{query(pos)} sums $[0,pos)$: 0 included,
 *  pos excluded. Updates add the difference between the
 *  old and new value. With nonnegative values,
 *  \texttt{lower\_bound(sum)} finds the first index pos
 *  whose inclusive prefix $[0,pos]$ sums to at least sum;
 *  returns $n$ if absent, or $-1$ if $\texttt{sum}\le0$.
 *  Requires $n < 2^{30}$ for \texttt{lower\_bound}.
 * Time: Both operations are $O(\log N)$.
 * Status: Stress-tested
 */
#pragma once

struct FT {
	vector<ll> s;
	FT(int n) : s(n) {}
	void update(int pos, ll dif) { // a[pos] += dif
		for (; pos < sz(s); pos |= pos + 1) s[pos] += dif;
	}
	ll query(int pos) { // sum of values in [0, pos)
		ll res = 0;
		for (; pos > 0; pos &= pos - 1) res += s[pos-1];
		return res;
	}
	int lower_bound(ll sum) {// min pos st sum of [0, pos] >= sum
		// Returns n if no sum is >= sum, or -1 if empty sum is.
		if (sum <= 0) return -1;
		int pos = 0;
		for (int pw = 1 << 29; pw; pw >>= 1) {
			if (pos + pw <= sz(s) && s[pos + pw-1] < sum)
				pos += pw, sum -= s[pos-1];
		}
		return pos;
	}
};
