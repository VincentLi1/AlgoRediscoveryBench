#include <stdio.h>
#include <stdlib.h>
const int N = 200005;
int a[N], val[N], root[N], left[20 * N], right[20 * N], size[20 * N], nodes;
int cmp(const void* x, const void* y) {
    return *(const int*)x - *(const int*)y;
}
int insert(int prev, int l, int r, int x) {
    int v    = ++nodes;
    left[v]  = left[prev];
    right[v] = right[prev];
    size[v]  = size[prev] + 1;
    if (r - l > 1) {
        int mid = (l + r) / 2;
        if (x < mid)
            left[v] = insert(left[v], l, mid, x);
        else
            right[v] = insert(right[v], mid, r, x);
    }
    return v;
}
int main() {
    int n, q, i;
    scanf("%d%d", &n, &q);
    for (i = 0; i < n; i++) {
        scanf("%d", a + i);
        val[i] = a[i];
    }
    qsort(val, n, sizeof(int), cmp);
    for (i = 0; i < n; i++)
        root[i + 1] =
            insert(root[i], 0, n,
                   (int*)bsearch(a + i, val, n, sizeof(int), cmp) - val);
    while (q--) {
        int l, r, k;
        scanf("%d%d%d", &l, &r, &k);
        int u = root[l], v = root[r], lo = 0, hi = n;
        while (hi - lo > 1) {
            int mid = (lo + hi) / 2, c = size[left[v]] - size[left[u]];
            if (k < c) {
                u  = left[u];
                v  = left[v];
                hi = mid;
            } else {
                k  -= c;
                u   = right[u];
                v   = right[v];
                lo  = mid;
            }
        }
        printf("%d\n", val[lo]);
    }
    return 0;
}
