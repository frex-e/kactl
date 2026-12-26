#include "../utilities/template.h"

#include "../../content/numerical/XORBasis.h"

struct BitBasis32 {
	unsigned b[32]{};
	bool have[32]{};
	void add(unsigned x) {
		for (int i = 31; i >= 0; i--) if ((x >> i) & 1) {
			if (!have[i]) { b[i] = x; have[i] = true; return; }
			x ^= b[i];
		}
	}
	bool inSpan(unsigned x) {
		for (int i = 31; i >= 0; i--) if ((x >> i) & 1) {
			if (!have[i]) return false;
			x ^= b[i];
		}
		return true;
	}
	int size() {
		int n = 0;
		rep(i,0,32) n += have[i];
		return n;
	}
};

unsigned randU() {
	return (unsigned)rand() ^ ((unsigned)rand() << 15);
}

void testXorBasis() {
	rep(it,0,500) {
		XorBasis xb;
		BitBasis32 ref;
		vector<unsigned> inserted;
		int n = rand() % 40;
		rep(i,0,n) {
			unsigned x = randU();
			xb.add(x);
			ref.add(x);
			inserted.push_back(x);
			assert(sz(xb.basis) == ref.size());
		}
		assert(xb.inSpan(0));
		rep(q,0,80) {
			unsigned x = randU();
			assert(xb.inSpan(x) == ref.inSpan(x));
		}
		for (unsigned x : inserted) assert(xb.inSpan(x));
	}
}

int main() {
	XorBasis empty;
	assert(empty.inSpan(0));
	assert(!empty.inSpan(1));
	XorBasis hi;
	hi.add(1u << 31);
	hi.add((1u << 31) | 4);
	assert(hi.inSpan(1u << 31));
	assert(hi.inSpan(4));
	testXorBasis();
	cout << "Tests passed!" << endl;
}
