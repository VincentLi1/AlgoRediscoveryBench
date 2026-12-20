// Sort suffixes by doubling the prefix length, keeping the ranks for LCP queries.
#include <stdio.h>
#include <string.h>
const int N=500005;
char s[N];
int pos[N], temp[N], *ranks[21], bins[N];
int main() {
    if(scanf("%500000s",s)!=1) return 1;
    int n=strlen(s), i, level=0, width=1, classes=26;
    ranks[0]=new int[n];
    for(i=0;i<n;++i) {pos[i]=i; ranks[0][i]=s[i]-'a'+1;}
    while(width<n) {
        int *r=ranks[level];
        for(int pass=0;pass<2;++pass) {
            int shift=pass ? 0 : width;
            int *src=pass ? temp : pos, *dst=pass ? pos : temp;
            for(i=0;i<=classes;++i) bins[i]=0;
            for(i=0;i<n;++i) {
                int v=src[i]+shift;
                ++bins[v<n ? r[v] : 0];
            }
            for(i=1;i<=classes;++i) bins[i]+=bins[i-1];
            for(i=n-1;i>=0;--i) {
                int v=src[i]+shift;
                dst[--bins[v<n ? r[v] : 0]]=src[i];
            }
        }
        ++level; ranks[level]=new int[n];
        classes=1; ranks[level][pos[0]]=1;
        for(i=1;i<n;++i) {
            int a=pos[i-1], b=pos[i];
            if(r[a]!=r[b] || (a+width<n ? r[a+width] : 0)!=(b+width<n ? r[b+width] : 0))
                ++classes;
            ranks[level][b]=classes;
        }
        width*=2;
    }
    long long answer=(long long)n*(n+1)/2;
    for(i=1;i<n;++i) {
        int a=pos[i-1], b=pos[i];
        for(int k=level;k>=0;--k) {
            int len=1<<k;
            if(a+len<=n && b+len<=n && ranks[k][a]==ranks[k][b]) {
                answer-=len; a+=len; b+=len;
            }
        }
    }
    printf("%lld\n",answer);
    return 0;
}
