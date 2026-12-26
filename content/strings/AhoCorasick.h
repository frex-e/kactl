/**
 * Author: Simon Lindholm
 * Date: 2015-02-18
 * License: CC0
 * Source: marian's (TC) code
 * Description: Aho-Corasick automaton, used for multiple pattern matching.
 * Initialize with \texttt{AhoCorasick ac(patterns)}; the automaton start node will be at index 0.
 * \texttt{find(word)} returns for each position the index of the longest word that ends there, or -1 if none.
 * \texttt{findAll(pat, word)} finds all words (up to $N \sqrt N$ many if no duplicate patterns)
 * that start at each position (shortest first).
 * Duplicate patterns are allowed; empty patterns are not.
 * To find the longest words that start at each position, reverse all input.
 * For large alphabets, split each symbol into chunks, with sentinel bits for symbol boundaries.
 * Time: construction takes $O(26N)$, where $N =$ sum of length of patterns.
 * \texttt{find(x)} is $O(N)$, where $N =$ length of \texttt{x}. \texttt{findAll} is $O(NM)$.
 * Status: stress-tested
 */
#pragma once

struct AhoCorasick {
	enum {alpha = 26, first = 'A'}; // change this!
	struct Node {
		int back, next[alpha], start = -1, end = -1, nmatches = 0;
		Node(int v) { memset(next, v, sizeof(next)); }
	};
	vector<Node> N;
	vi backp;
	void insert(string& s, int j) {
		assert(!s.empty());
		int n = 0;
		for (char c : s) {
			int& m = N[n].next[c - first];
			if (m == -1) { n = m = sz(N); N.emplace_back(-1); }
			else n = m;
		}
		auto& t = N[n];
		if (t.end == -1) t.start = j;
		backp.push_back(exchange(t.end,j)); t.nmatches++;
	}
	AhoCorasick(vector<string>& pat) : N(1, -1) {
		rep(i,0,sz(pat)) insert(pat[i], i);
		N[0].back = sz(N); N.emplace_back(0);
		vi q = {0};
		rep(j,0,sz(q)) {
			auto& t = N[q[j]];
			rep(i,0,alpha) {
				int &e = t.next[i], y = N[t.back].next[i];
				if (e == -1) { e = y; continue; }
				auto& a = N[e];
				a.back = y; a.nmatches += N[y].nmatches;
				(a.end == -1 ? a.end : backp[a.start]) = N[y].end;
				q.push_back(e);
			}
		}
	}
	vi find(string word) {
		int n = 0; vi res; // ll count = 0;
		for (char c : word) {
			n = N[n].next[c - first];
			res.push_back(N[n].end);
			// count += N[n].nmatches;
		}
		return res;
	}
	vector<vi> findAll(vector<string>& pat, string word) {
		vi r = find(word);
		vector<vi> res(sz(word));
		rep(i,0,sz(word))
			for (int j = r[i]; j != -1; j = backp[j])
				res[i+1-sz(pat[j])].push_back(j);
		return res;
	}
};
