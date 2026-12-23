#include "../utilities/template.h"

#include "../../content/data-structures/OfflineDynamicConnectivity.h"

struct DSU {
	vi e;
	DSU(int n) : e(n, -1) {}
	int find(int x) {
		return e[x] < 0 ? x : e[x] = find(e[x]);
	}
	void join(int a, int b) {
		a = find(a), b = find(b);
		if (a != b) e[a] = b;
	}
};

int comps(int n, const set<pii>& es) {
	DSU d(n);
	for (auto [a, b] : es) d.join(a, b);
	int c = 0;
	rep(i,0,n) if (d.find(i) == i) c++;
	return c;
}

void test(int n, int ops) {
	vector<pii> events;
	set<pii> live;
	vi expect;
	rep(i,0,ops) {
		int ty = rand() % 3;
		if (ty == 0 || live.empty()) {
			int a = rand() % n, b = rand() % n;
			pii e = {min(a, b), max(a, b)};
			events.push_back({a, b});
			if (live.count(e)) live.erase(e);
			else live.insert(e);
		} else if (ty == 1) {
			auto it = live.begin();
			advance(it, rand() % sz(live));
			events.push_back(*it);
			live.erase(it);
		} else {
			events.push_back({-1, -1});
			expect.push_back(comps(n, live));
		}
	}
	DynCon dc(n, sz(expect));
	for (auto [a, b] : events) {
		if (a < 0) dc.query();
		else dc.toggle(a, b);
	}
	vi got = dc.ans();
	assert(got == expect);
}

void boundaries(int queries) {
	DynCon dc(3, queries);
	dc.toggle(0, 1);
	dc.toggle(1, 0); // Empty lifetime before any query.
	dc.toggle(1, 2);
	rep(i,0,queries) dc.query();
	dc.toggle(2, 1); // Delete after the last query, at t == q.
	dc.toggle(0, 2);
	dc.toggle(2, 0); // Empty lifetime after the last query.
	dc.toggle(0, 1); // Remain open after the last query.
	assert(dc.ans() == vi(queries, 2));
}

int main() {
	rep(n,1,12) rep(it,0,80) test(n, rand() % 25 + 1);
	test(20, 80);
	for (int k : {0, 1, 2, 4, 8, 16}) boundaries(k);
	DynCon dc(3, 3);
	dc.toggle(0, 1);
	dc.query();
	dc.toggle(1, 2);
	dc.query();
	dc.toggle(0, 1);
	dc.query();
	vi got = dc.ans();
	assert((got == vi{2, 1, 2}));
	cout << "Tests passed!" << endl;
}
