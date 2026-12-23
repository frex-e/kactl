#include "../utilities/template.h"
#include <sys/wait.h>
#include <unistd.h>
#include "../../content/various/SmallPtr.h"

void testNullOffset() {
	pid_t pid = fork();
	assert(pid >= 0);
	if (pid == 0) {
		// Fill the arena down to its first valid aligned address.
		constexpr size_t A = alignof(max_align_t);
		// Prevent allocation elision and builtin alias assumptions.
		void* (*volatile allocate)(size_t) = ::operator new;
		auto* top = (char*)allocate(1);
		auto* p = (char*)allocate(size_t(top-buf) - A);
		if (p != buf + A) _exit(1);
		ptr<char> q(p), nil;
		if (!q || nil || q.operator->() != p) _exit(1);
		// Alignment of one more byte would yield reserved offset 0.
		close(STDERR_FILENO);
		(void)allocate(1);
		_exit(0); // Must have failed the capacity assertion.
	}
	int status;
	assert(waitpid(pid, &status, 0) == pid);
	assert(WIFSIGNALED(status) && WTERMSIG(status) == SIGABRT);
}

int main() {
	testNullOffset();
	constexpr size_t A = alignof(max_align_t);
	vector<pair<unsigned char*, size_t>> blocks;
	rep(i,1,257) {
		size_t n = size_t(i);
		auto* p = (unsigned char*)::operator new(n);
		assert(reinterpret_cast<uintptr_t>(p) % A == 0);
		memset(p, i % 251, n);
		blocks.emplace_back(p, n);
		// An ordinary byte allocation must not misalign an atomic.
		auto* mem = ::operator new(sizeof(atomic<ll>));
		auto* value = ::new (mem) atomic<ll>(42);
		assert(value->fetch_add(1) == 42);
		assert(value->load() == 43);
		value->~atomic<ll>();
		::operator delete(mem);
	}
	for (auto [p, n] : blocks) {
		rep(j,0,int(n)) assert(p[j] == n % 251);
		::operator delete(p);
	}
	cout << "Tests passed!" << endl;
}
