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
// Halve the requested index by multiplying numerator and denominator by Q(-x).
int a[N], b[N], c[N], z[N];
int main() {
    int d, i;
    LL k;
    scanf("%d%lld", &d, &k);
    for (i = 0; i < d; i++)
        scanf("%d", a + i);
    b[0] = 1;
    for (i = 1; i <= d; i++) {
        scanf("%d", b + i);
        b[i] = sub(0, b[i]);
    }
    if (k < d) {
        printf("%d\n", a[k]);
        return 0;
    }
    product(a, d, b, d + 1, z);
    memcpy(a, z, d * sizeof(int));
    while (k) {
        for (i = 0; i <= d; i++)
            c[i] = (i & 1) ? sub(0, b[i]) : b[i];
        product(a, d, c, d + 1, z);
        for (i = 0; i < d; i++)
            a[i] = z[2 * i + (int)(k & 1)];
        product(b, d + 1, c, d + 1, z);
        for (i = 0; i <= d; i++)
            b[i] = z[2 * i];
        k /= 2;
    }
    printf("%d\n", a[0]);
    return 0;
}
