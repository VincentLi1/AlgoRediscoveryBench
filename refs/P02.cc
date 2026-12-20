#include <stdio.h>
#include <string.h>
typedef long long LL;
const int N = 1 << 20;
int P       = 998244353;
int mul(int x, int y) {
    return (LL)x * y % P;
}
int power(int a, int n) {
    int r = 1;
    for (; n; n /= 2, a = mul(a, a))
        if (n & 1)
            r = mul(r, a);
    return r;
}
int add(int a, int b) {
    int x = a + b;
    return x >= P ? x - P : x;
}
int sub(int a, int b) {
    return a >= b ? a - b : a + P - b;
}
void transform(int* a, int n, int inv) {
    int i, j = 0, k;
    for (i = 1; i < n; ++i) {
        int bit = n / 2;
        while (j & bit) {
            j   ^= bit;
            bit /= 2;
        }
        j ^= bit;
        if (i < j) {
            int t = a[i];
            a[i]  = a[j];
            a[j]  = t;
        }
    }
    for (int h = 1; h < n; h *= 2) {
        int w = power(3, (P - 1) / (2 * h));
        if (inv)
            w = power(w, P - 2);
        for (i = 0; i < n; i += 2 * h) {
            int x = 1;
            for (k = i; k < i + h; ++k) {
                int u = a[k], v = mul(a[k + h], x);
                a[k]     = add(u, v);
                a[k + h] = sub(u, v);
                x        = mul(x, w);
            }
        }
    }
    if (inv) {
        int z = power(n, P - 2);
        for (i = 0; i < n; ++i)
            a[i] = mul(a[i], z);
    }
}
int xbuf[N], ybuf[N];
void product(int* a, int n, int* b, int m, int* out) {
    int l = 1, i;
    while (l < n + m - 1)
        l *= 2;
    for (i = 0; i < l; i++) {
        xbuf[i] = i < n ? a[i] : 0;
        ybuf[i] = i < m ? b[i] : 0;
    }
    transform(xbuf, l, 0);
    transform(ybuf, l, 0);
    for (i = 0; i < l; i++)
        xbuf[i] = mul(xbuf[i], ybuf[i]);
    transform(xbuf, l, 1);
    memcpy(out, xbuf, (n + m - 1) * sizeof(int));
}
// Logarithmic derivative of the generating product, followed by online
// convolution.
int coeff[N], freq[N], g[N], z[N], inverse[N];
void solve(int l, int r) {
    if (r - l <= 48) {
        for (int i = l; i < r; i++) {
            if (i)
                coeff[i] = mul(coeff[i], inverse[i]);
            for (int j = i + 1; j < r; j++)
                coeff[j] = add(coeff[j], mul(coeff[i], g[j - i]));
        }
        return;
    }
    int m = (l + r) / 2;
    solve(l, m);
    product(coeff + l, m - l, g, r - l, z);
    for (int j = m; j < r; j++)
        coeff[j] = add(coeff[j], z[j - l]);
    solve(m, r);
}
int main() {
    int n, t, i, j, x;
    scanf("%d%d", &n, &t);
    while (n--) {
        scanf("%d", &x);
        freq[x]++;
    }
    inverse[1] = 1;
    for (i = 1; i <= t; i++) {
        if (i > 1)
            inverse[i] = P - mul(P / i, inverse[P % i]);
        if (freq[i]) {
            x = mul(i, freq[i]);
            for (j = i; j <= t; j += i) {
                g[j] = add(g[j], x);
                x    = P - x;
            }
        }
    }
    coeff[0] = 1;
    solve(0, t + 1);
    for (i = 1; i <= t; ++i)
        printf("%d\n", coeff[i]);
    return 0;
}
