/**
 * Author: Stanford
 * Date: Unknown
 * Source: Stanford Notebook
 * Description: Min-cost max-flow.
 *  If costs can be negative, call \texttt{setpi} before \texttt{maxflow}, but note that negative cost cycles are not supported.
 *  To obtain the actual flow, look at positive values only.
 * Status: Tested on kattis:mincostmaxflow, stress-tested against another implementation
 * Time: $O(F E \log(V))$ where $F$ is max flow. $O(VE)$ for \texttt{setpi}.
 */
#pragma once
// #include <bits/extc++.h> /// include-line, keep-include
const ll INF = numeric_limits<ll>::max() / 4;
struct MCMF {
	struct edge { int from, to, rev; ll cap, cost, flow; };
	int N;
	vector<vector<edge>> ed;
	vi seen;
	vector<ll> dist, pi;
	vector<edge*> par;
	MCMF(int N) : N(N), ed(N), seen(N), dist(N), pi(N), par(N) {}
	void addEdge(int a, int b, ll cap, ll cost) {
		if (a == b) return;
		ed[a].push_back({a,b,sz(ed[b]),cap,cost,0});
		ed[b].push_back({b,a,sz(ed[a])-1,0,-cost,0});
	}
	void path(int s) {
		fill(all(seen), 0); fill(all(dist), INF);
		dist[s] = 0;
		__gnu_pbds::priority_queue<pair<ll,int>> q;
		vector<decltype(q)::point_iterator> it(N);
		q.push({0,s});
		while (!q.empty()) {
			int u = q.top().second; q.pop(); seen[u] = 1;
			for (auto& e : ed[u]) {
				int v = e.to;
				if (seen[v] || e.flow >= e.cap) continue;
				ll d = dist[u] + pi[u] - pi[v] + e.cost;
				if (d >= dist[v]) continue;
				dist[v] = d; par[v] = &e;
				if (it[v] == q.end()) it[v] = q.push({-d,v});
				else q.modify(it[v], {-d,v});
			}
		}
		rep(i,0,N) pi[i] = min(pi[i] + dist[i], INF);
	}
	pair<ll, ll> maxflow(int s, int t) {
		ll totflow = 0, totcost = 0;
		while (path(s), seen[t]) {
			ll fl = INF;
			for (edge* x = par[t]; x; x = par[x->from])
				fl = min(fl, x->cap - x->flow);
			totflow += fl;
			for (edge* x = par[t]; x; x = par[x->from]) {
				x->flow += fl; ed[x->to][x->rev].flow -= fl;
			}
		}
		rep(i,0,N) for(edge& e : ed[i]) totcost += e.cost * e.flow;
		return {totflow, totcost/2};
	}
	void setpi(int s) { // only for negative costs
		fill(all(pi), INF); pi[s] = 0;
		int it = N, ch = 1; ll v;
		while (ch-- && it--)
			rep(i,0,N) if (pi[i] != INF)
				for (auto& e : ed[i]) if (e.cap)
					if ((v = pi[i] + e.cost) < pi[e.to])
						pi[e.to] = v, ch = 1;
		assert(it >= 0); // negative cost cycle
	}
};
