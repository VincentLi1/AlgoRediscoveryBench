#include <stdio.h>
#include <string.h>
// Induced suffix sorting with an explicit unique zero sentinel.
void induce(int* s, int n, int alpha, int* sa, int* kind, int* p, int m) {
    int *cnt = new int[alpha], *end = new int[alpha], i, j;
    memset(cnt, 0, alpha * sizeof(int));
    for (i = 0; i < n; i++) {
        sa[i] = -1;
        cnt[s[i]]++;
    }
    for (i = 1; i < alpha; i++)
        cnt[i] += cnt[i - 1];
    memcpy(end, cnt, alpha * sizeof(int));
    for (i = m - 1; i >= 0; --i)
        sa[--end[s[p[i]]]] = p[i];
    for (i = 0; i < alpha; i++)
        end[i] = i ? cnt[i - 1] : 0;
    for (i = 0; i < n; i++) {
        j = sa[i] - 1;
        if (j >= 0 && !kind[j])
            sa[end[s[j]]++] = j;
    }
    for (i = n - 1; i >= 0; i--) {
        j = sa[i] - 1;
        if (j >= 0 && kind[j])
            sa[--cnt[s[j]]] = j;
    }
    delete[] cnt;
    delete[] end;
}
void sortSuffix(int* s, int n, int alpha, int* sa) {
    if (n == 1) {
        sa[0] = 0;
        return;
    }
    int *kind = new int[n], *id = new int[n], *p = new int[n], i, m = 0;
    kind[n - 1] = 1;
    for (i = n - 2; i >= 0; i--)
        kind[i] = s[i] == s[i + 1] ? kind[i + 1] : s[i] < s[i + 1];
    for (i = 0; i < n; i++) {
        id[i] = -1;
        if (i && kind[i] && !kind[i - 1]) {
            id[i]  = m;
            p[m++] = i;
        }
    }
    induce(s, n, alpha, sa, kind, p, m);
    int *small = new int[m], *order = new int[m], *sorted = new int[m],
        last = -1, rank = -1;
    for (i = 0; i < n; i++) {
        int v = sa[i];
        if (id[v] < 0)
            continue;
        int diff = last < 0;
        if (last >= 0)
            for (int k = 0;; k++) {
                if (s[last + k] != s[v + k] || kind[last + k] != kind[v + k]) {
                    diff = 1;
                    break;
                }
                if (k && (id[last + k] >= 0 || id[v + k] >= 0)) {
                    diff = (id[last + k] >= 0) != (id[v + k] >= 0);
                    break;
                }
            }
        if (diff)
            rank++;
        small[id[v]] = rank;
        last         = v;
    }
    if (rank + 1 == m) {
        for (i = 0; i < m; i++)
            order[small[i]] = i;
    } else
        sortSuffix(small, m, rank + 1, order);
    for (i = 0; i < m; i++)
        sorted[i] = p[order[i]];
    induce(s, n, alpha, sa, kind, sorted, m);
    delete[] sorted;
    delete[] order;
    delete[] small;
    delete[] p;
    delete[] id;
    delete[] kind;
}
#include <stdlib.h>
const int N = 200005;
char text[N];
int n, seq[N], sa[N], ranked[N], stack[N];
int smaller(int a, int b) {
    return a < b ? a : b;
}
struct LCE {
    int pos[N], tree[2 * N];
    void build(int rev) {
        int i, k = 0;
        for (i = 0; i < n; i++)
            seq[i] = text[rev ? n - 1 - i : i] - 'a' + 1;
        sortSuffix(seq, n + 1, 27, sa);
        for (i = 0; i < n; i++)
            pos[sa[i + 1]] = i;
        for (i = 0; i < n; i++) {
            int j = pos[i];
            if (!j) {
                k = 0;
                continue;
            }
            int x = sa[j];
            while (i + k < n && x + k < n && seq[i + k] == seq[x + k])
                ++k;
            tree[n + j] = k;
            if (k)
                k--;
        }
        for (i = n - 1; i > 0; --i)
            tree[i] = smaller(tree[2 * i], tree[2 * i + 1]);
    }
    int common(int a, int b) {
        if (a >= n || b >= n)
            return 0;
        int l = pos[a] + n, r = pos[b] + n, v = n;
        if (l > r) {
            int t = l;
            l     = r;
            r     = t;
        }
        for (l++, r++; l < r; l /= 2, r /= 2) {
            if (l & 1)
                v = smaller(v, tree[l++]);
            if (r & 1)
                v = smaller(v, tree[--r]);
        }
        return v;
    }
} forward, backward;
struct Run {
    int p, l, r;
} result[2 * N];
int total;
int cmp(const void* a, const void* b) {
    const Run &x = *(const Run*)a, &y = *(const Run*)b;
    if (x.p != y.p)
        return x.p - y.p;
    if (x.l != y.l)
        return x.l - y.l;
    return x.r - y.r;
}
int main() {
    scanf("%s", text);
    n = strlen(text);
    forward.build(0);
    backward.build(1);
    for (int pass = 0; pass < 2; pass++) {
        int i, top = 0;
        for (i = 0; i < n; i++)
            seq[i] = pass ? 'z' - text[i] + 1 : text[i] - 'a' + 1;
        sortSuffix(seq, n + 1, 27, sa);
        for (i = 0; i <= n; i++)
            ranked[sa[i]] = i;
        for (i = n - 1; i >= 0; --i) {
            while (top && ranked[stack[top - 1]] > ranked[i])
                --top;
            if (top) {
                int j = stack[top - 1], p = j - i,
                    l = i - backward.common(n - i, n - j),
                    r = j + forward.common(i, j);
                if (r - l >= 2 * p) {
                    Run& x = result[total++];
                    x.p    = p;
                    x.l    = l;
                    x.r    = r;
                }
            }
            stack[top++] = i;
        }
    }
    qsort(result, total, sizeof(Run), cmp);
    for (int j = 0; j < total; j++)
        if (!j || cmp(result + j, result + j - 1))
            printf("%d %d %d\n", result[j].p, result[j].l, result[j].r);
    return 0;
}
