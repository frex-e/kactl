#include "../utilities/template.h"

#include "../../content/graph/MinimumVertexCover.h"
#include "../../content/graph/Dinic2.h"

int main() {
	const int MAXN = 20;
	mt19937 rng(17);
	rep(it,0,300'000) {
		int N = rand() % MAXN, M = rand() % MAXN;
		vector<vi> gr(N);
		int co = rand() % 128 < 10 ? 2 : 1;
		rep(_,0,co) {
			int prop = rand();
			if (max(N, M) >= 5 && rand() % 128 < 90) {
				prop /= max(N, M);
				prop *= 2;
			}
			rep(i,0,N) rep(j,0,M) if (rand() < prop) {
				gr[i].push_back(j);
			}
		}
		if (rand() % 128 < 20 && N && M) {
			int paths = rand() % min(N, M);
			vi left(N), right(M);
			rep(i,0,N) left[i] = i;
			rep(i,0,M) right[i] = i;
			rep(_,0,paths) {
				shuffle(all(left), rng);
				shuffle(all(right), rng);
				int len = rand() % min(N, M) + 1;
				if (rand() & 128) gr[left[0]].push_back(right[0]);
				rep(i,1,len-1) {
					gr[left[i]].push_back(right[i-1]);
					gr[left[i]].push_back(right[i]);
				}
				if (len > 1 && (rand() & 128)) gr[left.back()].push_back(right.back());
			}
		}
		rep(i,0,N) {
			// Duplicate edges are okay
			// sort(all(gr[i]));
			// gr[i].erase(unique(all(gr[i])), gr[i].end());
			shuffle(all(gr[i]), rng);
		}
		int source = N + M, sink = source + 1;
		Dinic2 flow(sink + 1);
		rep(i,0,N) {
			flow.addEdge(source, i, 1);
			for (int j : gr[i]) flow.addEdge(i, N + j, 1);
		}
		rep(j,0,M) flow.addEdge(N + j, sink, 1);

		vi chosen = cover(gr, N, M);
		assert(sz(chosen) == flow.calc(source, sink));
		vi seen(N + M);
		for (int x : chosen) seen[x] = 1;
		rep(i,0,N) for (int j : gr[i])
			assert(seen[i] || seen[N + j]);
	}
	cout<<"Tests passed!"<<endl;
}
