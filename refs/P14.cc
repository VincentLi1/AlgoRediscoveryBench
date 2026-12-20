// Offline dynamic connectivity. Recurse over time, rolling back each subtree.
#include <stdio.h>
#include <stdlib.h>
const int N=300005;
typedef long long Int;
struct Event { int u,v,start,end; };
Event list[N], span[N];
int op[N], vertex[N], parent[N], weight[N], undo[N], top, count;
Int sum[N];

int compare(const void *a, const void *b) {
    const Event *x=(const Event*)a, *y=(const Event*)b;
    if(x->u!=y->u) return x->u-y->u;
    if(x->v!=y->v) return x->v-y->v;
    return x->start-y->start;
}
int root(int x) { while(parent[x]!=x) x=parent[x]; return x; }
void join(int x,int y) {
    x=root(x); y=root(y);
    if(x==y) return;
    if(weight[x]>weight[y]) { int t=x; x=y; y=t; }
    parent[x]=y; weight[y]+=weight[x]; sum[y]+=sum[x]; undo[top++]=x;
}
// Values increase permanently in chronological order. Reversing a union
// must preserve any increases made inside the merged component.
void visit(int l,int r,Event *events,int size) {
    int mark=top, keep=0;
    Event *rest=new Event[size+1];
    for(int i=0;i<size;++i) {
        Event e=events[i];
        if(e.start>=r || e.end<=l) continue;
        if(e.start<=l && r<=e.end) join(e.u,e.v);
        else rest[keep++]=e;
    }
    if(r-l==1) {
        int x=vertex[l];
        if(op[l]==2) {
            for(;;) {
                sum[x]+=list[l].end;
                if(x==parent[x]) break;
                x=parent[x];
            }
        }
        if(op[l]==3) printf("%lld\n",sum[root(x)]);
    } else {
        int mid=(l+r)/2;
        visit(l,mid,rest,keep); visit(mid,r,rest,keep);
    }
    while(top>mark) {
        int x=undo[--top], y=parent[x];
        weight[y]-=weight[x]; sum[y]-=sum[x]; parent[x]=x;
    }
    delete [] rest;
}
int main() {
    int n,q,i,m=0;
    if(scanf("%d%d",&n,&q)!=2) return 1;
    for(i=0;i<n;++i) {
        int x; scanf("%d",&x); sum[i]=x; weight[i]=1; parent[i]=i;
    }
    Event *edges=new Event[q];
    for(i=0;i<q;++i) {
        int u,v=0;
        scanf("%d%d",&op[i],&u); vertex[i]=u;
        if(op[i]!=3) scanf("%d",&v);
        if(op[i]==2) list[i].end=v;
        if(op[i]<2) {
            if(u>v) { int t=u;u=v;v=t; }
            edges[m].u=u; edges[m].v=v; edges[m++].start=i;
        }
    }
    qsort(edges,m,sizeof(Event),compare);
    for(i=0;i<m;++i) {
        Event e=edges[i]; e.end=q;
        if(i+1<m && edges[i+1].u==e.u && edges[i+1].v==e.v)
            e.end=edges[++i].start;
        span[count++]=e;
    }
    visit(0,q,span,count);
    return 0;
}
