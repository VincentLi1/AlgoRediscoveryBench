#include <stdio.h>
typedef long long T;
const T INF = 4000000000000000000LL;
T low(T a, T b) {
    return a < b ? a : b;
}
T high(T a, T b) {
    return a > b ? a : b;
}
struct Node {
    T sum, mn, mx, secondMin, secondMax, delta;
    int n, nmin, nmax;
    void add(T d) {
        sum += n * d;
        mn  += d;
        mx  += d;
        if (secondMin != INF)
            secondMin += d;
        if (secondMax != -INF)
            secondMax += d;
        delta += d;
    }
    void cap(T x) {
        if (mx <= x)
            return;
        sum += (x - mx) * nmax;
        if (mn == mx)
            mn = x;
        else if (secondMin == mx)
            secondMin = x;
        mx = x;
    }
    void floorAt(T x) {
        if (mn >= x)
            return;
        sum += (x - mn) * nmin;
        if (mx == mn)
            mx = x;
        else if (secondMax == mn)
            secondMax = x;
        mn = x;
    }
} tree[800005];
void combine(int k) {
    Node &a = tree[k], &l = tree[2 * k], &r = tree[2 * k + 1];
    a.n         = l.n + r.n;
    a.sum       = l.sum + r.sum;
    a.mn        = low(l.mn, r.mn);
    a.mx        = high(l.mx, r.mx);
    a.nmin      = (l.mn == a.mn ? l.nmin : 0) + (r.mn == a.mn ? r.nmin : 0);
    a.nmax      = (l.mx == a.mx ? l.nmax : 0) + (r.mx == a.mx ? r.nmax : 0);
    a.secondMin = low(l.mn == a.mn ? l.secondMin : l.mn,
                      r.mn == a.mn ? r.secondMin : r.mn);
    a.secondMax = high(l.mx == a.mx ? l.secondMax : l.mx,
                       r.mx == a.mx ? r.secondMax : r.mx);
}
void build(int k, int l, int r) {
    Node& a = tree[k];
    if (l + 1 == r) {
        scanf("%lld", &a.sum);
        a.mn = a.mx = a.sum;
        a.n = a.nmin = a.nmax = 1;
        a.secondMin           = INF;
        a.secondMax           = -INF;
        return;
    }
    int m = (l + r) / 2;
    build(2 * k, l, m);
    build(2 * k + 1, m, r);
    combine(k);
}
T visit(int k, int l, int r, int b, int e, int op, T x) {
    if (b >= r || e <= l)
        return 0;
    Node& a = tree[k];
    if (b <= l && e >= r) {
        if (op == 3)
            return a.sum;
        if (op == 2) {
            a.add(x);
            return 0;
        }
        if (op == 0 && x > a.secondMax) {
            a.cap(x);
            return 0;
        }
        if (op == 1 && x < a.secondMin) {
            a.floorAt(x);
            return 0;
        }
    }
    for (int i = 2 * k; i <= 2 * k + 1; i++) {
        tree[i].add(a.delta);
        tree[i].cap(a.mx);
        tree[i].floorAt(a.mn);
    }
    a.delta = 0;
    int m   = (l + r) / 2;
    T ans =
        visit(2 * k, l, m, b, e, op, x) + visit(2 * k + 1, m, r, b, e, op, x);
    combine(k);
    return ans;
}
int main() {
    int n, q;
    scanf("%d%d", &n, &q);
    build(1, 0, n);
    while (q--) {
        int op, l, r;
        T x = 0;
        scanf("%d%d%d", &op, &l, &r);
        if (op != 3)
            scanf("%lld", &x);
        T ans = visit(1, 0, n, l, r, op, x);
        if (op == 3)
            printf("%lld\n", ans);
    }
    return 0;
}
