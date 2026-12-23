/**
 * Author: Simon Lindholm
 * Date: 2015-09-12
 * License: CC0
 * Source: me
 * Description: When you need to dynamically allocate many objects and don't care about freeing them.
 * \texttt{new X} otherwise has an overhead of something like 0.05us + 16 bytes per allocation.
 * Capacity must include alignment padding and one reserved
 * alignment block at the start (offset 0 is SmallPtr null).
 * Status: tested
 */
#pragma once

// Either globally or in a single class:
alignas(max_align_t) static char buf[450 << 20];
void* operator new(size_t s) {
	static size_t i = sizeof buf;
	constexpr size_t A = alignof(max_align_t);
	assert(s < i);
	i = (i - s) & ~(A - 1);
	assert(i); // Reserve offset 0 for SmallPtr's null value.
	return buf + i;
}
void operator delete(void*) noexcept {}
