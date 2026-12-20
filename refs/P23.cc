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
char text[500001];
int data[500001], sa[500001];
int main() {
    scanf("%s", text);
    int n = strlen(text), i;
    for (i = 0; i < n; i++)
        data[i] = text[i] - 'a' + 1;
    sortSuffix(data, n + 1, 27, sa);
    for (i = 1; i <= n; i++)
        printf("%d\n", sa[i]);
    return 0;
}
