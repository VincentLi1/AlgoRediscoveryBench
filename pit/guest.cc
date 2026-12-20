// Compile this supervisor inside the guest, before compiling the submitted file.
#include <unistd.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <sys/time.h>
#include <fcntl.h>
#include <grp.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static void require(int ok) {
    if (!ok) _exit(111);
}
static int waited(int pid) {
    int status;
    return pid > 0 && waitpid(pid,&status,0)==pid &&
        WIFEXITED(status) && WEXITSTATUS(status)==0;
}
static void drop(int id) {
    require(setgroups(0,0)==0 && setgid(id)==0 && setuid(id)==0);
    require(getuid()==id && geteuid()==id && getgid()==id && getegid()==id);
}
static void stream(int fd, const char *name, int flags) {
    int f=open(name,flags,0600);
    require(f>=0 && dup2(f,fd)==fd);
    if (f!=fd) close(f);
}
int main() {
    time_t now=time(0);
    struct tm *date=gmtime(&now);
    require(date && date->tm_year+1900==YEAR && date->tm_mon==11 && date->tm_mday==30);
    require(chown("/build",100,100)==0 && chmod("/build",0700)==0);
    require(chmod("/build/main.cc",0444)==0 && chmod("/tmp",01777)==0);
    for(int fd=3;fd<1024;++fd) close(fd);
    char *env[]={(char*)"PATH=/usr/bin:/bin",(char*)"TZ=GMT0",(char*)"LANG=C",0};
    int pid=fork();
    if(!pid) {
        stream(0,"/dev/null",O_RDONLY);
        stream(1,"/dev/null",O_WRONLY);
        stream(2,"/dev/null",O_WRONLY);
        drop(100);
        require(chdir("/build")==0);
        execle("/usr/bin/g++","g++","-O2","-static","main.cc","-o","program",(char*)0,env);
        _exit(112);
    }
    require(waited(pid));
    struct stat st;
    require(lstat("/build/program",&st)==0 && S_ISREG(st.st_mode) && st.st_nlink==1);
    require(rename("/build/program","/jail/program")==0);
    require(chown("/jail/program",0,0)==0 && chmod("/jail/program",0555)==0);
    pid=fork();
    if(!pid) {
        stream(0,"/input",O_RDONLY);
        stream(1,"/output",O_WRONLY|O_CREAT|O_EXCL);
        stream(2,"/dev/null",O_WRONLY);
        require(chroot("/jail")==0 && chdir("/")==0);
        drop(101);
        char *minimal[]={(char*)"TZ=GMT0",(char*)"LANG=C",0};
        execle("/program","program",(char*)0,minimal);
        _exit(113);
    }
    require(waited(pid));
    require(stat("/output",&st)==0 && st.st_size>=0 && st.st_size<=16000000);
    int f=open("/output",O_RDONLY);
    require(f>=0);
    printf("ARB_BYTES_%ld\n",(long)st.st_size);
    fflush(stdout);
    char buf[4096];
    int n;
    while((n=read(f,buf,sizeof(buf)))>0)
        require(fwrite(buf,1,n,stdout)==(size_t)n);
    require(n==0);
    fflush(stdout);
    return 0;
}
