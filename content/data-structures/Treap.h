/**
 * Author: someone on Codeforces
 * Date: 2026-08-18
 * Source: folklore
 * Description: Implicit treap on a sequence. Split/merge by
 *  index. \texttt{split(t, k)} puts the first $k$ elements
 *  on the left: indices $[0,k)$, k excluded.
 *  Lazy range updates and queries. Index ranges $[l,r)$
 *  include l and exclude r, including \texttt{move}.
 *  Change \texttt{V}, \texttt{U},
 *  \texttt{id}, \texttt{def}, \texttt{idU}, \texttt{op},
 *  \texttt{apply}, \texttt{merge}. Default is
 *  range add/sum.
 * Time: $O(\log N)$
 * Status: stress-tested
 */
#pragma once
struct Node {
	using V = ll; using U = ll;
	static constexpr V id = 0, def = 0;
	static constexpr U idU = 0;
	V op(V a, V b) { return a + b; }
	V apply(U u, V v, int len) { return v + u * len; }
	U merge(U oldU, U nw) { return oldU + nw; }
	Node *l = 0, *r = 0;
	V val = def, agg = def;
	int y, c = 1;
	U lazy = idU;
	Node(V val = def) : val(val), agg(val), y(rand()) {}
	void tag(U u) {
		val = apply(u, val, 1);
		agg = apply(u, agg, c);
		lazy = merge(lazy, u);
	}
	void push() {
		if (lazy == idU) return;
		for (Node* t : {l,r}) if (t) t->tag(lazy);
		lazy = idU;
	}
	void pull();
};
int cnt(Node* n) { return n ? n->c : 0; }
Node::V query(Node* n) { return n ? n->agg : Node::id; }
void Node::pull() {
	c = cnt(l) + cnt(r) + 1;
	agg = op(op(query(l), val), query(r));
}
template<class F> void each(Node* n, F f) {
	if (!n) return;
	n->push(); each(n->l, f);
	f(n->val); each(n->r, f);
}
pair<Node*, Node*> split(Node* n, int k) { // left gets k nodes
	if (!n) return {};
	n->push();
	int m = cnt(n->l);
	Node *a, *b;
	if (k <= m) { // n->val >= k for lower_bound
		tie(a,n->l) = split(n->l,k); b = n;
	} else {
		tie(n->r,b) = split(n->r,k-m-1); a = n; // or k
	}
	n->pull(); return {a,b};
}
Node* merge(Node* l, Node* r) {
	if (!l || !r) return l ? l : r;
	Node* t = l->y > r->y ? l : r;
	t->push();
	if (t == l) l->r = merge(l->r,r);
	else r->l = merge(l,r->l);
	t->pull(); return t;
}
Node* ins(Node* t, Node* n, int pos) {
	auto [l,r] = split(t, pos);
	return merge(merge(l, n), r);
}
// Example application: move the range [l, r) to index k
void move(Node*& t, int l, int r, int k) {
	Node *a, *b, *c;
	tie(a,b) = split(t, l); tie(b,c) = split(b, r - l);
	if (k <= l) t = merge(ins(a, b, k), c);
	else t = merge(a, ins(c, b, k - r));
}
