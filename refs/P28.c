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
int tree[15000],x[5],sum[5];
combine(a,b,m) int *a,*b,m; {
    int k,c,t;
    c=0;
    for(k=4;k>=0;k--){
        t=a[k]+m*b[k]+c;
        c=0;
        if(t<0){c= -1;t=t+1000;}
        if(t>=1000){c=1;t=t-1000;}
        a[k]=t;
    }
}
part(i,m) int i,m; {
    while(i){
        combine(sum,tree+5*(i-1),m);
        i=i&(i-1);
    }
}
main(){
    int n,q,j,i,k,op;
    n=num();q=num();
    for(j=0;j<n+q;j++){
        if(j<n){op=0;i=j;}
        else{op=num();i=num();}
        for(k=1;k<5;k++)x[k]=num();
        if(op){
            for(k=0;k<5;k++)sum[k]=0;
            part(x[3]*1000+x[4],1);
            part(i,-1);
            for(k=0;k<5;k++)put(sum[k]);
        }else{
            i++;
            while(i<=n){
                combine(tree+5*(i-1),x,1);
                i=i+(i&(-i));
            }
        }
    }
}
