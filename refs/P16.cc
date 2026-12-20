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
// Sum x*y*(x-y)^2 for aligned characters. Two moduli cover the entire range.
char text[N], pattern[N];
int a[N], b[N], z[N], sum[N], bad[N];
int code(char c) {
    return c == '*' ? 0 : c - 'a' + 1;
}
int main() {
    scanf("%s%s", text, pattern);
    int n = strlen(text), m = strlen(pattern), i;
    for (int pass = 0; pass < 2; pass++) {
        if (pass)
            P = 1004535809;
        memset(sum, 0, sizeof(sum));
        for (int k = 1; k <= 3; k++) {
            for (i = 0; i < n; i++)
                a[i] = power(code(text[i]), k);
            for (i = 0; i < m; i++)
                b[i] = power(code(pattern[m - 1 - i]), 4 - k);
            product(a, n, b, m, z);
            for (i = 0; i <= n - m; i++) {
                int t  = z[i + m - 1];
                sum[i] = k == 2 ? sub(sum[i], add(t, t)) : add(sum[i], t);
            }
        }
        for (i = 0; i <= n - m; i++)
            if (sum[i])
                bad[i] = 1;
    }
    for (i = 0; i <= n - m; i++)
        printf("%d\n", 1 - bad[i]);
    return 0;
}
