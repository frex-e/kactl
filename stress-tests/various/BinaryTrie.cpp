#include "../utilities/template.h"
#include "../../content/various/BinaryTrie.h"

constexpr int limit = 1 << BinaryTrie::B, mask = limit - 1;

void check(BinaryTrie& t, const set<int>& vals, int x, int k, int lazy = 0) {
	assert(t.cnt == sz(vals));
	set<int> ys;
	for (int v : vals) ys.insert(v ^ x);
	int m = 0;
	while (ys.count(m)) ++m;
	assert(t.mex(x ^ lazy) == m);
	assert(t.minxor(x ^ lazy) == (ys.empty() ? 0 : *ys.begin()));
	if (!ys.empty())
		assert((mask ^ t.minxor(x ^ lazy ^ mask)) == *ys.rbegin());
	assert(t.countLess(x ^ lazy, 0) == 0);
	assert(t.countLess(x ^ lazy, limit) == sz(vals));
	assert(t.countLess(x ^ lazy, k) == distance(ys.begin(), ys.lower_bound(k)));
	assert(t.cnt - t.countLess(x ^ lazy, k + 1) ==
		distance(ys.upper_bound(k), ys.end()));
}

void boundaries() {
	BinaryTrie a;
	set<int> vals;
	check(a, vals, mask, mask);
	for (int v : {0, 1, limit / 2, mask, mask}) {
		a.update(v, 1);
		vals.insert(v);
	}
	for (int x : {0, 1, limit / 2, mask})
		for (int k : {0, 1, limit / 2, mask}) check(a, vals, x, k);
	a.merge(a);
	check(a, vals, 0, 0);
	for (int v : {mask, mask, 0, 1, limit / 2}) {
		a.update(v, -1);
		vals.erase(v);
		check(a, vals, 0, mask);
	}
	assert(!a.c[0] && !a.c[1]);

	// Use an 8-bit subtree to exercise a full universe.
	rep(v,0,256) a.update(v, 1, 8);
	assert(a.mex(127, 8) == 256);
	rep(v,0,256) {
		a.update(v, -1, 8);
		assert(a.mex(127, 8) == (v ^ 127));
		a.update(v, 1, 8);
	}
}

int main() {
	boundaries();
	mt19937 rng(17);
	auto randomKey = [&]() -> int {
		int bits = rng() % 5 ? 63 : mask;
		return int(rng()) & bits;
	};
	rep(it,0,80) {
		BinaryTrie a;
		set<int> vals;
		int lazy = 0;
		rep(q,0,300) {
			int v = randomKey(), op = int(rng() % 10);
			if (op < 5) {
				a.update(v ^ lazy, 1);
				vals.insert(v);
			} else if (op < 8) {
				a.update(v ^ lazy, -1);
				vals.erase(v);
			} else if (op == 8) {
				lazy ^= v;
				set<int> next;
				for (int y : vals) next.insert(y ^ v);
				vals.swap(next);
			} else {
				BinaryTrie b;
				int n = int(rng() % 12);
				rep(j,0,n) {
					int y = randomKey();
					b.update(y ^ lazy, 1);
					vals.insert(y);
				}
				a.merge(b);
				check(b, {}, 0, mask);
				b.update(v, 1);
				check(b, {v}, v, 1);
			}
			int x = randomKey(), k = randomKey();
			check(a, vals, x, k, lazy);
			check(a, vals, 0, v, lazy);
		}
	}
	cout << "Tests passed!" << endl;
}
