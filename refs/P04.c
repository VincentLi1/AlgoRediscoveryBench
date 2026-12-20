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
int p[17600],d[1600];
main(){
    int n,q,i,j,k,t;
    n=num();q=num();
    for(i=1;i<n;i++){p[i]=num();d[i]=d[p[i]]+1;}
    for(k=n;k<11*n;k=k+n)
        for(i=0;i<n;i++)p[k+i]=p[k-n+p[k-n+i]];
    while(q--){
        i=num();j=num();
        if(d[i]<d[j]){t=i;i=j;j=t;}
        for(k=10*n;k>=0;k=k-n)
            if(d[p[k+i]]>=d[j])i=p[k+i];
        if(i!=j){
            for(k=10*n;k>=0;k=k-n)
                if(p[k+i]!=p[k+j]){i=p[k+i];j=p[k+j];}
            i=p[i];
        }
        put(i);
    }
}
