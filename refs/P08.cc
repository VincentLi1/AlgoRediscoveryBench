#include <math.h>
#include <stdio.h>
typedef long long LL;
const int N = 16000001;
signed char mu[N];
char composite[N];
int prefix[N], large[4100];
int root(LL n) {
    int x = (int)sqrt((double)n);
    while ((LL)x * x > n)
        --x;
    while ((LL)(x + 1) * (x + 1) <= n)
        ++x;
    return x;
}
int main() {
    LL n;
    scanf("%lld", &n);
    int k = 1;
    while (k < 4096 && (LL)k * k * k * k < n / k)
        k *= 2;
    if (k > n)
        k = (int)n;
    int d = root(n / k), i, j;
    for (i = 1; i <= d; i++)
        mu[i] = 1;
    for (i = 2; i <= d; i++)
        if (!composite[i]) {
            for (j = i; j <= d; j += i) {
                mu[j]        = -mu[j];
                composite[j] = 1;
            }
            if (i <= d / i)
                for (j = i * i; j <= d; j += i * i)
                    mu[j] = 0;
        }
    LL sum = 0;
    for (i = 1; i <= d; i++) {
        prefix[i] = prefix[i - 1] + mu[i];
        if (mu[i])
            sum += mu[i] * (n / ((LL)i * i));
    }
    // Group large divisors by the quotient. M(x)=1-sum M(floor(x/j)).
    for (i = k - 1; i >= 1; i--) {
        int x = root(n / i);
        LL s  = 1;
        for (j = 2; j <= x;) {
            int v = x / j, end = x / v;
            s -= (LL)(end - j + 1) * (v <= d ? prefix[v] : large[i * j * j]);
            j  = end + 1;
        }
        large[i]  = (int)s;
        sum      += s - prefix[d];
    }
    printf("%lld\n", sum);
    return 0;
}
