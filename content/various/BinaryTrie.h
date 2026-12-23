/**
 * Author: caterpillow, me
 * Date: 2026-08-28
 * License: CC0
 * Source: https://github.com/caterpillow/cactl Trie.h
 * Description: Set of $B$-bit integers. update(x,+1) inserts,
 *  update(x,-1) erases. For $0\le x,k<2^B$, query values
 *  $y=v\oplus x$ over stored $v$: minxor gives the minimum
 *  (0 if empty), mex the first missing, countLess(x,k)
 *  counts $y<k$ (also accepts $k=2^B$). merge empties o.
 *  For XOR-all, XOR a running mask into x on updates and
 *  queries. Merge only with equal masks. Do not copy tries.
 * Usage:
 * int m = (1 << B) - 1; // inside trie
 * m ^ minxor(x ^ m); // max XOR if nonempty
 * cnt - countLess(x, k+1); // count y > k
 * Time: $O(B)$, merge visits only shared prefixes.
 * Status: stress-tested
 */
#pragma once

struct BinaryTrie {
	using T = BinaryTrie;
	static const int B = 30;
	int cnt = 0;
	T *c[2] = {};
	~BinaryTrie() { delete c[0]; delete c[1]; }
	int cc(int b) { return c[b] ? c[b]->cnt : 0; }
	void update(int x, int d, int i = B) {
		// Multiset: use cnt += d here, cnt + o.cnt instead
		// of 1 at merge leaves. mex needs distinct counts.
		if (!i) { cnt = d > 0; return; }
		T*& p = c[x >> --i & 1];
		if (!p && d < 0) return;
		if (!p) p = new T();
		p->update(x, d, i);
		if (!p->cnt) delete p, p = nullptr;
		cnt = cc(0) + cc(1);
	}
	int minxor(int x = 0, int i = B) {
		if (!i || !cnt) return 0;
		int b = x >> --i & 1;
		return c[b] ? c[b]->minxor(x, i) :
			c[!b]->minxor(x, i) | (1 << i);
	}
	int mex(int x = 0, int i = B) {
		if (!cnt || cnt == (1 << i)) return cnt;
		int b = x >> --i & 1;
		if (cc(b) == (1 << i))
			return (1 << i) | (c[!b] ? c[!b]->mex(x, i) : 0);
		return c[b] ? c[b]->mex(x, i) : 0;
	}
	int countLess(int x, int k, int i = B) {
		if (k >= (1 << B)) return cnt;
		if (!i) return 0;
		int b = (x ^ k) >> --i & 1;
		return ((k >> i & 1) ? cc(!b) : 0) +
			(c[b] ? c[b]->countLess(x, k, i) : 0);
	}
	void merge(T& o, int i = B) {
		if (!o.cnt || this == &o) return;
		if (i) rep(b,0,2) {
			if (!c[b]) swap(c[b], o.c[b]);
			else if (o.c[b]) c[b]->merge(*o.c[b], i-1);
			delete o.c[b];
			o.c[b] = nullptr;
		}
		cnt = i ? cc(0) + cc(1) : 1;
		o.cnt = 0;
	}
};
