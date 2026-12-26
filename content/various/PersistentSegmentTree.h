/**
 * Author: me
 * Date: 2026-08-18
 * License: CC0
 * Source: folklore
 * Description: Persistent implicit segment tree with lazy
 *  range updates and point set. Update/set return a new
 *  root; old roots stay valid. No destructor (nodes are
 *  shared). Node bounds $[l,r]$ and update/query bounds
 *  $[ql,qr]$ include both endpoints. For n elements use
 *  $[0,n-1]$. Change \texttt{V}, \texttt{U},
 *  \texttt{id}, \texttt{def}, \texttt{idU}, \texttt{op},
 *  \texttt{apply}, \texttt{merge}. Default is
 *  range add / range max.
 * Time: $O(\log R)$
 * Status: stress-tested
 */
#pragma once

struct Node {
	using V = int; using U = int;
	using T = Node;
	static const V id = INT_MIN, def = 0;
	static const U idU = 0;
	V op(V a, V b) { return max(a, b); }
	V apply(U u, V v) { return v + u; }
	U merge(U oldU, U nw) { return oldU + nw; }
	T *lt = 0, *rt = 0;
	V val = def;
	U lazy = idU;
	void tag(U u) {
		lazy = merge(lazy,u); val = apply(u,val);
	}
	T child(T* p) {
		T t = p ? *p : T();
		t.tag(lazy); return t;
	}
	T* update(int l, int r, int ql, int qr, U u) {
		return change(l,r,ql,qr,u,0);
	}
	T* change(int l, int r, int ql, int qr, U u, V* v) {
		if (qr < l || r < ql) return this;
		T* n = new T(*this);
		n->edit(l,r,ql,qr,u,v); return n;
	}
	T* set(int l, int r, int i, V v) {
		return change(l,r,i,i,idU,&v);
	}
	void edit(int l, int r, int a, int b, U u, V* v) {
		if (a <= l && r <= b) {
			if (v) val = *v, lazy = idU; // point set
			else tag(u);
			return;
		}
		int m = midpoint(l,r);
		lt = new T(child(lt)); rt = new T(child(rt));
		lazy = idU;
		if (a <= m) lt->edit(l,m,a,b,u,v);
		if (b > m) rt->edit(m+1,r,a,b,u,v);
		val = op(lt->val,rt->val);
	}
	V query(int l, int r, int ql, int qr) {
		if (qr < l || r < ql) return id;
		if (ql <= l && r <= qr) return val;
		int m = midpoint(l,r);
		return op(child(lt).query(l,m,ql,qr),
			child(rt).query(m+1,r,ql,qr));
	}
};
