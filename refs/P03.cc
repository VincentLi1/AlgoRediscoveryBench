#include <stdio.h>
#include <stdlib.h>
// Cyclic Euler tours: each vertex has one weighted token and each edge two zero
// tokens.
typedef long long Int;
const int N = 600010;
int left[N], right[N], parent[N], size[N], count[N], priority[N], n;
Int sum[N], value[N], lazy[N];
void apply(int x, Int d) {
    if (x) {
        sum[x]  += d * count[x];
        lazy[x] += d;
        if (x <= n)
            value[x] += d;
    }
}
void push(int x) {
    if (lazy[x]) {
        apply(left[x], lazy[x]);
        apply(right[x], lazy[x]);
        lazy[x] = 0;
    }
}
int fix(int x) {
    int a = left[x], b = right[x];
    if (a)
        parent[a] = x;
    if (b)
        parent[b] = x;
    size[x]   = size[a] + size[b] + 1;
    count[x]  = count[a] + count[b] + (x <= n);
    sum[x]    = value[x] + sum[a] + sum[b];
    parent[x] = 0;
    return x;
}
int merge(int a, int b) {
    if (!a || !b) {
        parent[a + b] = 0;
        return a + b;
    }
    if (priority[a] < priority[b]) {
        push(a);
        right[a] = merge(right[a], b);
        return fix(a);
    }
    push(b);
    left[b] = merge(a, left[b]);
    return fix(b);
}
void split(int x, int k, int& a, int& b) {
    if (!x) {
        a = b = 0;
        return;
    }
    push(x);
    if (k <= size[left[x]]) {
        split(left[x], k, a, left[x]);
        b = fix(x);
    } else {
        split(right[x], k - size[left[x]] - 1, right[x], b);
        a = fix(x);
    }
}
int position(int x) {
    int z = size[left[x]];
    while (parent[x]) {
        int p = parent[x];
        if (right[p] == x)
            z += 1 + size[left[p]];
        x = p;
    }
    return z;
}
int rotate(int x) {
    int k = position(x), a, b;
    while (parent[x])
        x = parent[x];
    split(x, k, a, b);
    return merge(b, a);
}
const int H = 524288;
int head[H], u[N], v[N], next[N];
int hashEdge(unsigned a, unsigned b) {
    return (a * 2654435761U + b * 97U) % H;
}
void put(int x, int a, int b) {
    int h   = hashEdge(a, b);
    u[x]    = a;
    v[x]    = b;
    next[x] = head[h];
    head[h] = x;
}
int take(int a, int b) {
    int* p = &head[hashEdge(a, b)];
    while (u[*p] != a || v[*p] != b)
        p = &next[*p];
    int x = *p;
    *p    = next[x];
    return x;
}
void join(int a, int b, int x, int y) {
    put(x, a, b);
    put(y, b, a);
    int s = rotate(a), t = rotate(b);
    merge(merge(s, x), merge(t, y));
}
int main() {
    int q, i;
    scanf("%d%d", &n, &q);
    for (i = 1; i <= 3 * n; i++) {
        priority[i] = rand();
        if (i <= n)
            scanf("%lld", &value[i]);
        fix(i);
    }
    for (i = 1; i < n; i++) {
        int a, b;
        scanf("%d%d", &a, &b);
        join(a + 1, b + 1, n + 2 * i - 1, n + 2 * i);
    }
    while (q--) {
        int op, a, b;
        scanf("%d%d%d", &op, &a, &b);
        ++a;
        ++b;
        int x = take(a, b), y = take(b, a), r = rotate(x), s, t, z;
        split(r, 1, x, z);
        split(z, position(y), s, t);
        split(t, 1, y, r);
        if (!op) {
            int c, d;
            scanf("%d%d", &c, &d);
            join(c + 1, d + 1, x, y);
        } else {
            if (op == 1) {
                int d;
                scanf("%d", &d);
                apply(r, d);
            } else
                printf("%lld\n", sum[r]);
            merge(merge(merge(x, s), y), r);
            put(x, a, b);
            put(y, b, a);
        }
    }
    return 0;
}
