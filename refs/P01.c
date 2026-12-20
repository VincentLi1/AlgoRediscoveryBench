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
char s[8000];
int z[8000];
main(){
    int i,n,l,r,k;
    n=num();
    for(i=0;i<n;i++)s[i]=num();
    put(n);
    l=r=0;
    for(i=1;i<n;i++){
        k=0;
        if(i<r){
            k=z[i-l];
            if(k>r-i)k=r-i;
        }
        while(i+k<n && s[k]==s[i+k])k++;
        if(i+k>r){l=i;r=i+k;}
        z[i]=k;
        put(k);
    }
}
