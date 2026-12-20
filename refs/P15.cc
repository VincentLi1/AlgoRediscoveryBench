#include <stdio.h>
#include <string.h>
// Track origins of strands after each row. Query the number crossing a cut.
const int N = 1005, Q = 500005;
char s[N], t[N];
int top[N], rows[N], next[Q], l[Q], r[Q], ans[Q], tree[N], bucket[N], chain[N],
    start[N], link[Q];
void insert(int p) {
    for (++p; p < N; p += p & -p)
        tree[p]++;
}
int count(int p) {
    int v = 0;
    while (p) {
        v += tree[p];
        p -= p & -p;
    }
    return v;
}
int main() {
    int q, i, j, k;
    scanf("%s%s%d", s, t, &q);
    int m = strlen(s), n = strlen(t);
    for (i = 1; i <= q; i++) {
        int a;
        scanf("%d%d%d", &a, l + i, r + i);
        next[i] = rows[a];
        rows[a] = i;
    }
    for (j = 0; j < n; j++)
        top[j] = j;
    for (i = 0; i <= m; i++) {
        if (i) {
            int left = -i;
            for (j = 0; j < n; j++)
                if (s[i - 1] == t[j] || left > top[j]) {
                    int x  = left;
                    left   = top[j];
                    top[j] = x;
                }
        }
        memset(tree, 0, sizeof(tree));
        memset(bucket, 0, sizeof(bucket));
        memset(start, 0, sizeof(start));
        for (k = rows[i]; k; k = next[k]) {
            link[k]      = bucket[l[k]];
            bucket[l[k]] = k;
        }
        for (j = 0; j < n; j++) {
            int b        = top[j] < 0 ? 0 : top[j] + 1;
            chain[j + 1] = start[b];
            start[b]     = j + 1;
        }
        for (j = 0; j <= n; j++) {
            for (k = start[j]; k; k = chain[k])
                insert(k - 1);
            for (k = bucket[j]; k; k = link[k])
                ans[k] = count(r[k]) - count(j);
        }
    }
    for (i = 1; i <= q; i++)
        printf("%d\n", ans[i]);
    return 0;
}
