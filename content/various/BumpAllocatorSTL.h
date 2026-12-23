/**
 * Author: Simon Lindholm
 * Date: 2016-07-23
 * License: CC0
 * Source: me
 * Description: Shared-arena bump allocator for STL containers,
 * including over-aligned elements. Allocations plus alignment
 * padding must fit in buf. Deallocation reclaims no space.
 * Usage: vector<vector<int, small<int>>> ed(N);
 * Status: stress-tested
 */
#pragma once

char buf[450 << 20] alignas(16);
size_t buf_ind = sizeof buf;

template<class T> struct small {
	typedef T value_type;
	small() {}
	template<class U> small(const U&) {}
	template<class U>
	bool operator==(const small<U>&) const { return true; }
	T* allocate(size_t n) {
		buf_ind -= n * sizeof(T);
		buf_ind -= (uintptr_t)(buf + buf_ind) % alignof(T);
		return (T*)(buf + buf_ind);
	}
	void deallocate(T*, size_t) {}
};
