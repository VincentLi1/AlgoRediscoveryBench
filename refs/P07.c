char buf[512];
int at,sz;
get(){
    if(at>=sz){
        sz=read(0,buf,512);
        at=0;
        if(sz<=0)return(0);
    }
    return(buf[at++]);
}
num(){
    int x,c,m;
    x=0;
    m=1;
    c=get();
    while(c>0 && c<=32)c=get();
    if(c=='-'){m= -1;c=get();}
    while(c>='0' && c<='9'){
        x=x*10+c-'0';
        c=get();
    }
    return(m*x);
}
put(x) int x; {
    char b[8];
    int i;
    i=7;
    b[i]='\n';
    do {
        b[--i]=x%10+'0';
        x=x/10;
    } while(x);
    write(1,b+i,8-i);
}
int h[1001],r[1001],a[1001],b[1001],u[1001],v[1001];
int g[1001],s[1001],o[1001],n,e;
add(x,y) int x,y; {
    if(x<0)x= -x;else x=x+n;
    if(y<0)y=n-y;
    e++;
    u[e]=x;v[e]=y;
    a[e]=h[x];h[x]=e;
    b[e]=r[y];r[y]=e;
}
main(){
    int i,j,k,m,t,l,c;
    n=num();m=num();
    while(m--){i=num();j=num();add(i,j);add(j,i);}
    t=l=c=0;
    for(i=1;i<=2*n;i++)if(!g[i]){
        s[++l]=i;
        while(l){
            j=s[l];g[j]=1;
            k=h[j];
            if(k){
                h[j]=a[k];
                if(!g[v[k]])s[++l]=v[k];
            }else{o[++t]=j;l--;}
        }
    }
    while(t){
        i=o[t--];
        if(g[i]!=1)continue;
        c++;g[i]=c+1;s[++l]=i;
        while(l){
            j=s[l--];
            for(k=r[j];k;k=b[k])if(g[u[k]]==1){
                g[u[k]]=c+1;s[++l]=u[k];
            }
        }
    }
    for(i=1;i<=n;i++)if(g[i]==g[i+n])return(0);
    for(i=1;i<=n;i++)put(g[i]>g[i+n]);
}
