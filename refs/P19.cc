// Adapted from noshi91's Library Checker static_range_lis_query reference
// https://github.com/yosupo06/library-checker-problems/blob/3fa0e478c1440b8cf2c0c119a49c3bca70b1cfb8/data_structure/static_range_lis_query/sol/correct.cpp
// Apache 2.0 (licenses/Apache-2.0.txt). Rewritten for old GNU C++ with
// arena allocation, explicit contour walks and offline Fenwick queries.
#include <stdio.h>
const int N = 100005;
int mem[40 * N], used;
int* alloc(int n) {
    int* x  = mem + used;
    used   += n;
    return x;
}
void unit(int n, int* a, int* b, int* out) {
    if (n == 1) {
        out[0] = 0;
        return;
    }
    int mark = used, *inv = alloc(n), mid = n / 2, i;
    for (int h = 0; h < 2; h++) {
        int base = h ? mid : 0, len = h ? n - mid : mid, at = used;
        int *u = alloc(len), *v = alloc(len), *x = alloc(len), *y = alloc(len),
            *z = alloc(len), p = 0, q = 0;
        for (i = 0; i < n; i++) {
            if ((a[i] >= mid) == h) {
                u[p]   = a[i] - base;
                x[p++] = i;
            }
            if ((b[i] >= mid) == h) {
                v[q]   = b[i] - base;
                y[q++] = i;
            }
        }
        unit(len, u, v, z);
        for (i = 0; i < len; i++) {
            int j     = y[z[i]];
            out[x[i]] = j;
            inv[j]    = x[i];
        }
        used = at;
    }
    int lo = 0, hi = 0, delta = 0;
    for (i = n; i > 0;) {
        while (hi < n && ((b[hi] < mid) != (inv[hi] >= i)))
            hi++;
        --i;
        if ((a[i] < mid) == (out[i] >= lo))
            delta--;
        while (delta < 0) {
            if ((b[lo] < mid) == (inv[lo] >= i))
                delta++;
            lo++;
        }
        if (lo > hi)
            out[i] = hi;
        // After moving up, the upper contour may need to catch up to the lower.
        if (hi < lo)
            hi = lo;
    }
    used = mark;
}
void compose(int n, int* a, int* b, int* out) {
    int mark = used, *u = alloc(n), *v = alloc(n), *x = alloc(n), *y = alloc(n),
        *z = alloc(n), *inv = alloc(n), i, p = 0, q = 0;
    for (i = 0; i < n; i++)
        inv[i] = -1;
    for (i = 0; i < n; i++)
        if (a[i] >= 0)
            inv[a[i]] = i;
    for (i = 0; i < n; i++)
        if (inv[i] < 0)
            u[p++] = i;
    int offset = p;
    for (i = 0; i < n; i++)
        if (a[i] >= 0) {
            x[p]   = i;
            u[p++] = a[i];
        }
    for (i = 0; i < n; i++)
        inv[i] = -1;
    for (i = 0; i < n; i++)
        if (b[i] >= 0)
            inv[b[i]] = i;
    for (i = 0; i < n; i++)
        if (inv[i] >= 0) {
            y[q]   = i;
            v[q++] = inv[i];
        }
    int size = q;
    for (i = 0; i < n; i++)
        if (b[i] < 0)
            v[q++] = i;
    unit(n, u, v, z);
    for (i = 0; i < n; i++)
        out[i] = -1;
    for (i = offset; i < n; i++)
        if (z[i] < size)
            out[x[i]] = y[z[i]];
    used = mark;
}
void solve(int n, int* p, int* out) {
    if (n == 1) {
        out[0] = -1;
        return;
    }
    int mark = used, *a = alloc(n), *b = alloc(n), i, mid = n / 2;
    for (i = 0; i < n; i++)
        a[i] = b[i] = i;
    for (int h = 0; h < 2; h++) {
        int at = used, *x = alloc(n), *y = alloc(n), *orig = alloc(n),
            *dest = h ? b : a, len = 0;
        for (i = 0; i < n; i++)
            if ((p[i] >= mid) == h) {
                x[len]      = p[i] - (h ? mid : 0);
                orig[len++] = i;
            }
        solve(len, x, y);
        for (i = 0; i < len; i++)
            dest[orig[i]] = y[i] < 0 ? -1 : orig[y[i]];
        used = at;
    }
    compose(n, a, b, out);
    used = mark;
}
int p[N], out[N], head[N], next[N], right[N], ans[N], bit[N];
int main() {
    int n, q, i;
    scanf("%d%d", &n, &q);
    for (i = 0; i < n; i++)
        scanf("%d", p + i);
    solve(n, p, out);
    for (i = 1; i <= q; i++) {
        int l;
        scanf("%d%d", &l, right + i);
        next[i] = head[l];
        head[l] = i;
    }
    for (i = n - 1; i >= 0; i--) {
        if (out[i] >= 0)
            for (int j = out[i] + 1; j <= n; j += j & -j)
                bit[j]++;
        for (int k = head[i]; k; k = next[k]) {
            ans[k] = right[k] - i;
            for (int j = right[k]; j; j -= j & -j)
                ans[k] -= bit[j];
        }
    }
    for (i = 1; i <= q; i++)
        printf("%d\n", ans[i]);
    return 0;
}
