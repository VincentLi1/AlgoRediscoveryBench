#include <stdio.h>
const int P = 998244353, N = 1 << 20;
int a[21][N], b[21][N], c[N], ans[N], bits[N], n;
void transform(int* v, int inverse) {
    for (int h = 1; h < n; h *= 2)
        for (int i = 0; i < n; i += 2 * h)
            for (int j = i; j < i + h; ++j) {
                int x = v[j + h] + (inverse ? -v[j] : v[j]);
                if (x < 0)
                    x += P;
                if (x >= P)
                    x -= P;
                v[j + h] = x;
            }
}
int main() {
    int i, k, j, x;
    scanf("%d", &n);
    for (i = 0; i < n; ++i) {
        bits[i] = bits[i / 2] + (i & 1);
        scanf("%d", &x);
        a[bits[i]][i] = x;
    }
    for (i = 0; i < n; ++i) {
        scanf("%d", &x);
        b[bits[i]][i] = x;
    }
    for (k = 0; (1 << k) <= n; ++k) {
        transform(a[k], 0);
        transform(b[k], 0);
        for (i = 0; i < n; ++i) {
            long long s = 0;
            for (j = 0; j <= k; ++j) {
                s += (long long)a[j][i] * b[k - j][i];
                if ((j & 7) == 7)
                    s %= P;
            }
            c[i] = s % P;
        }
        transform(c, 1);
        for (i = 0; i < n; ++i)
            if (bits[i] == k)
                ans[i] = c[i];
    }
    for (i = 0; i < n; ++i)
        printf("%d\n", ans[i]);
    return 0;
}
