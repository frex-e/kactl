#include "../utilities/template.h"

#ifndef LINKCUT_CUSTOM_HEADER
#include "../../content/various/LinkCutTree.h"

// Noncommutative aggregate: sum and sum(i * value[i]).
// Position-dependent affine tags: x[i] = m*x[i] + a+d*i.
// m=0 also tests assignment and noncommuting composition.
struct PathOps {
	struct V {
		ll n, sum, weighted;
		bool operator==(const V&) const = default;
	};
	struct U {
		ll m, a, d;
		bool operator==(const U&) const = default;
	};
	static constexpr V id{0, 0, 0}, def{1, 0, 0};
	static constexpr U idU{1, 0, 0};
	V binop(V a, V b) {
		return {a.n + b.n, a.sum + b.sum,
			a.weighted + b.weighted + a.n * b.sum};
	}
	V rev(V a) {
		return {a.n, a.sum, (a.n - 1) * a.sum - a.weighted};
	}
	U shiftUpdate(U u, int k) {
		return {u.m, u.a + u.d * k, u.d};
	}
	U reverseUpdate(U u, int n) {
		return {u.m, u.a + u.d * (n - 1), -u.d};
	}
	V applyUpdate(U u, V v, int n) {
		assert(v.n == n);
		ll s1 = 1LL * n * (n - 1) / 2;
		ll s2 = 1LL * n * (n - 1) * (2 * n - 1) / 6;
		return {n, u.m * v.sum + u.a * n + u.d * s1,
			u.m * v.weighted + u.a * s1 + u.d * s2};
	}
	U mergeUpdate(U old, U next) {
		return {next.m * old.m, next.m * old.a + next.a,
			next.m * old.d + next.d};
	}
};

int main() {
	// Compile the actual snippet with only its fillers replaced.
	return system(R"SH(python3 - <<'PY'
from pathlib import Path
import subprocess
import tempfile

source = Path("stress-tests/various/LinkCutTreeHooks.cpp").resolve()
root = source.parents[2]
header = (root / "content/various/LinkCutTree.h").read_text()
hooks = source.read_text().split("struct PathOps {\n", 1)[1]
hooks = hooks.split("\n};", 1)[0]
start = header.index("\tusing V =", header.index("struct LinkCut {"))
end = header.index("\tstruct N {", start)

with tempfile.TemporaryDirectory(prefix="linkcut-hooks-") as tmp:
    custom = Path(tmp) / "LinkCutTree.h"
    binary = Path(tmp) / "test"
    custom.write_text(header[:start] + hooks + "\n" + header[end:])
    subprocess.run(
        ["bash", "-c", 'source doc/scripts/cxx.sh\nexec "$CXX" "$@"',
         "compile", "-std=c++20", "-O2", "-Wall", "-Wfatal-errors",
         "-Wconversion", f'-DLINKCUT_CUSTOM_HEADER="{custom}"',
         str(source), "-o", str(binary)],
        cwd=root, check=True,
    )
    subprocess.run([str(binary)], cwd=root, check=True)
PY
)SH") ? 1 : 0;
}
#else
#include LINKCUT_CUSTOM_HEADER

struct Oracle {
	LinkCut lc;
	vector<vi> adj;
	vector<ll> val;
	vector<pii> edges;
	Oracle(int n) : lc(n), adj(n), val(n) {}
	vi path(int u, int v) {
		vi par(sz(adj), -1), q{u};
		par[u] = u;
		rep(i,0,sz(q)) for (int x : adj[q[i]])
			if (par[x] < 0) par[x] = q[i], q.push_back(x);
		if (par[v] < 0) return {};
		vi p{v};
		while (p.back() != u) p.push_back(par[p.back()]);
		reverse(all(p));
		return p;
	}
	void link(int u, int v) {
		lc.link(u, v);
		adj[u].push_back(v); adj[v].push_back(u);
		edges.emplace_back(u, v);
	}
	void cut(int e, bool reversed) {
		auto [u, v] = edges[e];
		lc.cut(reversed ? v : u, reversed ? u : v);
		adj[u].erase(find(all(adj[u]), v));
		adj[v].erase(find(all(adj[v]), u));
		edges[e] = edges.back(); edges.pop_back();
	}
	void update(int u, int v, LinkCut::U tag) {
		vi p = path(u, v);
		assert(!p.empty());
		lc.update(u, v, tag);
		rep(i,0,sz(p))
			val[p[i]] = tag.m * val[p[i]] + tag.a + tag.d*i;
	}
	void set(int u, ll x) {
		lc.set(u, {1, x, 0}); val[u] = x;
	}
	void check(int u, int v) {
		vi p = path(u, v);
		if (p.empty()) {
			assert(!lc.connected(u, v));
			return;
		}
		LinkCut::V expected{sz(p), 0, 0};
		rep(i,0,sz(p)) {
			expected.sum += val[p[i]];
			expected.weighted += i * val[p[i]];
		}
		assert(lc.query(u, v) == expected);
	}
};

int main() {
	{
		Oracle o(7);
		rep(i,0,6) o.link(i, i+1);
		o.update(0, 6, {1, 2, 3}); // 2,5,8,11,14,17,20
		o.update(6, 0, {0, 10, -2}); // overwrite backwards
		o.update(1, 5, {-1, 4, 2});
		o.lc.makeRoot(4); o.lc.makeRoot(0);
		o.cut(3, true); o.link(1, 5);
		o.update(6, 3, {1, -3, 4});
		o.set(5, 19);
		rep(i,0,7) rep(j,0,7) o.check(i, j);
	}
	mt19937 rng(61429);
	auto draw = [&](int n) { return int(rng() % unsigned(n)); };
	rep(trial,0,500) {
		int n = 2 + draw(39);
		Oracle o(n);
		rep(i,0,n) o.set(i, draw(21) - 10);
		rep(i,1,n) o.link(i, draw(i));
		rep(step,0,1000) {
			int u = draw(n), v = draw(n), op = draw(11);
			vi p = o.path(u, v);
			if (op <= 3 && !p.empty()) {
				o.update(u, v, {draw(3)-1, draw(21)-10, draw(11)-5});
			} else if (op == 4) {
				o.set(u, draw(41)-20);
			} else if (op == 5 && !o.edges.empty()) {
				o.cut(draw(sz(o.edges)), draw(2));
			} else if (op == 6 && p.empty()) {
				o.link(u, v);
			} else if (op == 7) {
				o.lc.makeRoot(u);
			} else if (op == 8) {
				o.lc.findRoot(u);
			} else if (op == 9 && !p.empty()) {
				int r = draw(n);
				vi a = o.path(r, u), b = o.path(r, v);
				if (!a.empty()) {
					int k = 0;
					while (k < min(sz(a), sz(b)) && a[k] == b[k]) k++;
					assert(o.lc.lca(r, u, v) == a[k-1]);
				}
			} else {
				o.check(u, v); o.check(v, u);
			}
		}
		rep(u,0,n) {
			assert((o.lc.get(u) == LinkCut::V{1, o.val[u], 0}));
			rep(v,0,n) o.check(u, v);
		}
	}
	cout << "Tests passed!" << endl;
}
#endif
