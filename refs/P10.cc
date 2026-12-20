// One node for each new distinct palindrome. Nodes 0 and 1 are roots.
#include <stdio.h>
const int N=1000005;
char s[N];
int nextNode[N][26], suffix[N], length[N];
int extendable(int v, int i) {
    while(s[i-length[v]-1]!=s[i]) v=suffix[v];
    return v;
}
int main() {
    if(scanf("%1000000s",s+1)!=1) return 1;
    int last=1, total=1;
    length[0]=-1;
    for(int i=1;s[i];++i) {
        int c=s[i]-'a', v=extendable(last,i);
        if(!nextNode[v][c]) {
            nextNode[v][c]=++total;
            length[total]=length[v]+2;
            suffix[total]=length[total]==1 ? 1 : nextNode[extendable(suffix[v],i)][c];
        }
        last=nextNode[v][c];
        printf("%d\n",total-1);
    }
    return 0;
}
