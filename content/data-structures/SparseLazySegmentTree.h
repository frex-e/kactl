/**
 * Author: me
 * Date: 2026-12-24
 * License: CC0
 * Source: me
 * Description: Sparse lazy segment tree for range add,
 *  point set and range max. Initially zero on $[0,n-1]$.
 *  Update and query include both endpoints of $[ql,qr]$.
 *  Queries allocate no nodes. An unsplit interval is
 *  uniform, so its max also answers partial queries.
 * Time: $O(\log n)$ amortized per operation.
 * Memory: $O(1 + k \log n)$ for $k$ updates and sets.
 * Status: stress-tested
 */
#pragma once

struct SparseLazySegTree {
	using V = int;
	using U = int;
	static const V id = INT_MIN, def = 0;
	static const U idU = 0;
	V op(V a, V b) { return max(a, b); }
	V apply(U u, V v) { return v + u; }
	U merge(U oldU, U nw) { return oldU + nw; }
	struct Node {
		V val = def;
		U lazy = idU;
		int ch = 0; // children at ch and ch+1
	};
	vector<Node> t;
	int n;
	SparseLazySegTree(int n) : t(1), n(n) {}
	void tag(int i, U u) {
		t[i].val = apply(u, t[i].val);
		t[i].lazy = merge(t[i].lazy, u);
	}
	int push(int i) {
		int c = t[i].ch;
		if (!c) {
			t[i].ch = c = sz(t);
			t.resize(c + 2);
		}
		tag(c, t[i].lazy);
		tag(c + 1, t[i].lazy);
		t[i].lazy = idU;
		return c;
	}
	void update(int i, int l, int r, int ql, int qr, U u) {
		if (qr < l || r < ql) return;
		if (ql <= l && r <= qr) return tag(i, u);
		int c = push(i), m = l + (r - l) / 2;
		update(c, l, m, ql, qr, u);
		update(c + 1, m + 1, r, ql, qr, u);
		t[i].val = op(t[c].val, t[c + 1].val);
	}
	void update(int ql, int qr, U u) {
		if (ql <= qr) update(0, 0, n - 1, ql, qr, u);
	}
	void set(int i, int l, int r, int p, V v) {
		if (l == r) { t[i] = {v}; return; }
		int c = push(i), m = l + (r - l) / 2;
		if (p <= m) set(c, l, m, p, v);
		else set(c + 1, m + 1, r, p, v);
		t[i].val = op(t[c].val, t[c + 1].val);
	}
	void set(int p, V v) {
		if (0 <= p && p < n) set(0, 0, n - 1, p, v);
	}
	V query(int i, int l, int r, int ql, int qr) {
		if (qr < l || r < ql) return id;
		if (!t[i].ch || (ql <= l && r <= qr)) return t[i].val;
		int c = push(i), m = l + (r - l) / 2;
		return op(query(c, l, m, ql, qr),
			query(c + 1, m + 1, r, ql, qr));
	}
	V query(int ql, int qr) {
		return ql > qr ? id : query(0, 0, n - 1, ql, qr);
	}
};
