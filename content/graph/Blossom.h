/**
 * Author: ei1333 (adapted)
 * Date: 2026-08-20
 * License: CC0
 * Source: https://github.com/ei1333/library GabowEdmonds
 *  (Library Checker general\_matching; qiita.com/Kutimoti\_T)
 * Description: Maximum cardinality matching in general graphs
 *  (Gabow--Edmonds).
 *  0-indexed. \texttt{ae} adds an undirected edge.
 *  After \texttt{solve()}, \texttt{mate[u]} is the partner
 *  of $u$, or $-1$ if unmatched. Returns matching size.
 * Time: $O(NM)$
 * Status: stress-tested
 */
#pragma once

struct Blossom {
	int n;
	vector<vector<pii>> g;
	vector<pii> edges;
	vi mt, label, first, q, mate;
	Blossom(int n) : n(n), g(n + 1), mt(n + 1),
		label(n + 1, -1), first(n + 1) {}
	void ae(int u, int v) {
		if (u == v) return;
		int i = sz(edges) + n + 1;
		edges.emplace_back(++u, ++v);
		g[u].push_back({v,i}); g[v].push_back({u,i});
	}
	int find(int x) {
		int& p = first[x];
		return label[p] < 0 ? p : p = find(p);
	}
	void rematch(int v, int w) {
		int t = exchange(mt[v], w), l = label[v];
		if (mt[t] != v) return;
		if (l <= n) rematch(mt[t] = l, t);
		else {
			auto [x,y] = edges[l-n-1];
			rematch(x,y); rematch(y,x);
		}
	}
	void assign_label(int x, int y, int num) {
		int r = find(x), s = find(y);
		if (r == s) return;
		label[r] = label[s] = -num;
		while (1) {
			if (s) swap(r, s);
			r = find(label[mt[r]]);
			if (label[r] == -num) break;
			label[r] = -num;
		}
		for (int v : {first[x], first[y]})
			for (; v != r; v = first[label[mt[v]]]) {
				q.push_back(v); label[v] = num; first[v] = r;
			}
	}
	bool augment(int u) {
		q = {u}; first[u] = label[u] = 0;
		rep(i,0,sz(q)) {
			int x = q[i];
			for (auto [y,e] : g[x]) {
				int z = mt[y];
				if (!z && y != u) {
					mt[y] = x; rematch(x,y); return 1;
				}
				if (label[y] >= 0) assign_label(x,y,e);
				else if (label[z] < 0) {
					label[z] = x; first[z] = y; q.push_back(z);
				}
			}
		}
		return 0;
	}
	int solve() {
		rep(i,1,n+1) if (!mt[i] && augment(i))
			label.assign(n + 1, -1);
		int ans = 0;
		mate.resize(n);
		rep(i,1,n+1) {
			mate[i-1] = mt[i]-1;
			ans += i < mt[i];
		}
		return ans;
	}
};
