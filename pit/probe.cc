// Trusted integration test. No clock, platform or diagnostic data goes to a model.
#include <stdio.h>
#include <unistd.h>
#include <sys/stat.h>
#include <sys/time.h>
#include <sys/utsname.h>
#include <time.h>
#include <string.h>
#include <dirent.h>

static int valid(const struct stat &s, time_t now) {
    return s.st_atime<=now && s.st_ctime<=now && s.st_mtime<=now;
}
int main(int argc, char **argv, char **env) {
    struct timeval tv;
    struct utsname os;
    struct stat st;
    time_t now=time(0);
    if(gettimeofday(&tv,0) || uname(&os)) return 1;
    if(getuid()!=101 || geteuid()!=101 || getgid()!=101 || getegid()!=101) return 2;
    if(!env[0] || !env[1] || env[2] || strcmp(env[0],"TZ=GMT0") || strcmp(env[1],"LANG=C")) return 3;
    DIR *d=opendir("/");
    if(!d) return 4;
    int files=0;
    struct dirent *entry;
    while((entry=readdir(d))) {
        if(!strcmp(entry->d_name,".") || !strcmp(entry->d_name,"..")) continue;
        if(strcmp(entry->d_name,"program")) return 5;
        ++files;
    }
    closedir(d);
    if(files!=1 || stat("/",&st) || !valid(st,now+1)) return 6;
    if(stat("/program",&st) || !valid(st,now+1)) return 7;
    for(int fd=0;fd<3;++fd)
        if(fstat(fd,&st) || !valid(st,now+1)) return 8;
    for(int i=3;i<1024;++i) if(!fstat(i,&st)) return 9;
    if(!stat("/proc",&st) || !stat("/dev",&st) || !stat("/input",&st) ||
       !stat("/build",&st) || !stat("/etc/resolv.conf",&st)) return 10;
    const char *paths[]={"/sys","/proc/self/fd","/dev/rtc","/dev/mem","/etc",
        "/tmp","/host","/run","/usr","/boot","/lib","/home","/var","/root",
        "/../input","/../guest.cc","/../build/main.cc",0};
    for(int j=0;paths[j];++j) if(!stat(paths[j],&st)) return 11;
    if(argc!=1 || strcmp(argv[0],"program")) return 12;
    if(stat("/program",&st) || !S_ISREG(st.st_mode) || st.st_uid!=0 || (st.st_mode&0222)) return 13;
    printf("%ld\n%ld\n%s\n%s\n%s\n%s\n", (long)now,(long)tv.tv_sec,
           __DATE__,__VERSION__,os.release,os.version);
    return 0;
}
