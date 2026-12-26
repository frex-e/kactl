#include "../utilities/template.h"
#include "../../content/data-structures/SparseLazySegmentTree.h"

int main() {
	const int n = 1000000000;
	SparseLazySegTree big(n);
	big.update(0, n-1, -7);
	assert(big.query(1, n-2) == -7);
	big.update(3, 2, 5);
	assert(big.query(3, 2) == INT_MIN);
	assert(big.t.size() == 1);
	big.set(n-1, -10);
	big.update(n/2, n-1, 5);
	big.update(0, n-1, 1);
	auto nodes = big.t.size();
	assert(big.query(0, n/2-1) == -6);
	assert(big.query(n/2, n-1) == -1);
	assert(big.query(n-1, n-1) == -4);
	assert(big.query(3, 1) == INT_MIN);
	assert(big.t.size() == nodes);

	rep(len,1,50) {
		SparseLazySegTree tr(len);
		vi a(len);
		rep(it,0,10000) {
			int l = rand() % len, r = rand() % len;
			if (l > r) swap(l, r);
			int x = rand() % 101 - 50;
			if (rand() % 3) {
				tr.update(l, r, x);
				rep(i,l,r+1) a[i] += x;
			} else {
				tr.set(l, x);
				a[l] = x;
			}
			l = rand() % len, r = rand() % len;
			if (l > r) swap(l, r);
			nodes = tr.t.size();
			assert(tr.query(l, r) ==
				*max_element(a.begin()+l, a.begin()+r+1));
			assert(tr.t.size() == nodes);
		}
	}
	cout << "Tests passed!" << endl;
}
