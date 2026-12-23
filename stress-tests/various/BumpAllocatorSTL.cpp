#include "../utilities/template.h"
#include "../../content/various/BumpAllocatorSTL.h"

template<size_t A> struct alignas(A) Aligned {
	ll value = 42;
};

template<size_t A> void checkAlignment() {
	using T = Aligned<A>;
	vector<vector<T, small<T>>> blocks;
	rep(i,1,17) {
		// Mix element sizes and keep earlier allocations alive.
		auto* bytes = small<char>().allocate(size_t(i));
		fill(bytes, bytes + i, char(i));
		blocks.emplace_back(size_t(i));
		auto& v = blocks.back();
		assert((uintptr_t)v.data() % A == 0);
		for (auto& x : v) assert(x.value == 42);
		for (auto& x : v) x.value = i;
		rep(j,0,i) assert(bytes[j] == i);
	}
	rep(i,0,sz(blocks))
		for (auto& x : blocks[i]) assert(x.value == i + 1);
}

int main() {
	small<int> a;
	small<double> b(a);
	assert(a == b && b == a && !(a != b));
	list<int, small<int>> x{1,2,3}, y{4,5};
	x.splice(x.end(), y);
	assert(y.empty());
	assert((vector<int>(all(x)) == vector<int>{1,2,3,4,5}));
	list<int, small<int>> z{0,6};
	x.merge(z);
	assert(z.empty());
	assert((vector<int>(all(x)) == vector<int>{0,1,2,3,4,5,6}));
	vector<int, small<int>> u{1,2,3}, v{4,5};
	u.swap(v);
	assert((vector<int>(all(u)) == vector<int>{4,5}));
	assert((vector<int>(all(v)) == vector<int>{1,2,3}));
	checkAlignment<16>();
	checkAlignment<64>();
	checkAlignment<256>();
	checkAlignment<4096>();
	cout << "Tests passed!" << endl;
}
