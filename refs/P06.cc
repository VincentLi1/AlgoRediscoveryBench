#include <stdio.h>
#include <stdlib.h>
const int N = 100005;
int a[N], val[N], idx[N], l[N], r[N], ans[N], cnt[N], freq[N], head[N], prev[N],
    next[N], best;
int cmp(const void* x, const void* y) {
    return *(const int*)x - *(const int*)y;
}
int order(const void* x, const void* y) {
    int i = *(const int*)x, j = *(const int*)y;
    if (l[i] / 317 != l[j] / 317)
        return l[i] - l[j];
    return (l[i] / 317 % 2 ? 1 : -1) * (r[i] - r[j]);
}
void change(int x, int d) {
    int f = freq[x];
    if (f) {
        if (prev[x])
            next[prev[x]] = next[x];
        else
            head[f] = next[x];
        if (next[x])
            prev[next[x]] = prev[x];
    }
    f = freq[x] += d;
    if (f) {
        prev[x] = 0;
        next[x] = head[f];
        if (head[f])
            prev[head[f]] = x;
        head[f] = x;
    }
    if (f > best)
        best = f;
    if (best && !head[best])
        --best;
}
int main() {
    int n, q, i, L = 0, R = 0;
    scanf("%d%d", &n, &q);
    for (i = 0; i < n; i++) {
        scanf("%d", a + i);
        val[i + 1] = a[i];
    }
    qsort(val + 1, n, sizeof(int), cmp);
    for (i = 0; i < n; i++)
        a[i] = (int*)bsearch(a + i, val + 1, n, sizeof(int), cmp) - val;
    for (i = 0; i < q; i++) {
        idx[i] = i;
        scanf("%d%d", l + i, r + i);
    }
    qsort(idx, q, sizeof(int), order);
    for (i = 0; i < q; i++) {
        int j = idx[i];
        while (L > l[j])
            change(a[--L], 1);
        while (R < r[j])
            change(a[R++], 1);
        while (L < l[j])
            change(a[L++], -1);
        while (R > r[j])
            change(a[--R], -1);
        cnt[j] = best;
        ans[j] = val[head[best]];
    }
    for (i = 0; i < q; i++)
        printf("%d %d\n", ans[i], cnt[i]);
    return 0;
}
