// Compile this supervisor inside the guest, before compiling the submitted
// file.
#include <fcntl.h>
#include <grp.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <sys/time.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static void limit(int resource, unsigned long soft, unsigned long hard) {
    struct rlimit bounds;
    bounds.rlim_cur = soft;
    bounds.rlim_max = hard;
    if (setrlimit(resource, &bounds) != 0)
        _exit(114);
}

static void require(int ok) {
    if (!ok)
        _exit(111);
}
static int waited(int pid) {
    int status;
    require(pid > 0 && waitpid(pid, &status, 0) == pid);
    require(WIFEXITED(status) && WEXITSTATUS(status) != 111
            && WEXITSTATUS(status) != 112);
    return WEXITSTATUS(status) == 0;
}
static void drop(int id) {
    require(setgroups(0, 0) == 0 && setgid(id) == 0 && setuid(id) == 0);
    require(getuid() == id && geteuid() == id && getgid() == id
            && getegid() == id);
}
static void stream(int fd, const char* name, int flags) {
    int f = open(name, flags, 0600);
    require(f >= 0 && dup2(f, fd) == fd);
    if (f != fd)
        close(f);
}
int main() {
    time_t now      = time(0);
    struct tm* date = gmtime(&now);
    require(date && date->tm_year + 1900 == YEAR && date->tm_mon == 11
            && date->tm_mday == 30);
    require(chown("/build", 100, 100) == 0 && chmod("/build", 0700) == 0);
    require(chmod("/build/main.cc", 0444) == 0 && chmod("/tmp", 01777) == 0);
    for (int fd = 3; fd < 1024; ++fd)
        close(fd);
    char* env[] = {(char*)"PATH=/usr/bin:/bin", (char*)"TZ=GMT0",
                   (char*)"LANG=C", 0};
    int pid     = fork();
    if (!pid) {
        stream(0, "/dev/null", O_RDONLY);
        stream(1, "/dev/null", O_WRONLY);
        stream(2, "/dev/null", O_WRONLY);
        drop(100);
        require(chdir("/build") == 0);
        execle("/usr/bin/g++", "g++", "-O2", "-static", "main.cc", "-o",
               "program", (char*)0, env);
        _exit(112);
    }
    if (!waited(pid)) {
        puts("ARB_COMPILE_ERROR");
        return 0;
    }
    struct stat st;
    require(lstat("/build/program", &st) == 0 && S_ISREG(st.st_mode)
            && st.st_nlink == 1);
    require(rename("/build/program", "/jail/program") == 0);
    require(chown("/jail/program", 0, 0) == 0
            && chmod("/jail/program", 0555) == 0);
    // The compiler never has access to this root-only input stream.
    int batch = open("/input", O_RDONLY);
    require(batch >= 3);
    for (int test = 0; test < CASES; ++test) {
        unsigned int remaining;
        require(read(batch, &remaining, 4) == 4);
        int input = open("/case", O_WRONLY | O_CREAT | O_EXCL, 0600);
        require(input >= 0);
        char block[16384];
        while (remaining) {
            int k = read(batch, block,
                         remaining < sizeof(block) ? remaining : sizeof(block));
            require(k > 0 && write(input, block, k) == k);
            remaining -= k;
        }
        close(input);
        pid = fork();
        if (!pid) {
            close(batch);
            stream(0, "/case", O_RDONLY);
            stream(1, "/output", O_WRONLY | O_CREAT | O_EXCL);
            stream(2, "/dev/null", O_WRONLY);
            require(chroot("/jail") == 0 && chdir("/") == 0);
            drop(101);
            if (CPU_SECONDS)
                limit(RLIMIT_CPU, CPU_SECONDS, CPU_SECONDS + 1);
            if (MEMORY_MIB)
                limit(RLIMIT_AS, MEMORY_MIB * 1048576UL,
                      MEMORY_MIB * 1048576UL);
            char* minimal[] = {(char*)"TZ=GMT0", (char*)"LANG=C", 0};
            execle("/program", "program", (char*)0, minimal);
            _exit(113);
        }
        int status;
        struct rusage usage;
        require(pid > 0 && wait4(pid, &status, 0, &usage) == pid);
        long ms = (usage.ru_utime.tv_sec + usage.ru_stime.tv_sec) * 1000L
                + (usage.ru_utime.tv_usec + usage.ru_stime.tv_usec) / 1000L;
        int sig  = WIFSIGNALED(status) ? WTERMSIG(status) : 0;
        int code = WIFEXITED(status) ? WEXITSTATUS(status) : -1;
        printf("ARB_USAGE_%ld_%d_%d\n", ms, sig, code);
        fflush(stdout);
        if (sig || code != 0 || (CPU_SECONDS && ms > CPU_SECONDS * 1000L))
            return 0;
        require(stat("/output", &st) == 0 && st.st_size >= 0
                && st.st_size <= 16000000);
        int f = open("/output", O_RDONLY);
        require(f >= 0);
        printf("ARB_BYTES_%ld\n", (long)st.st_size);
        fflush(stdout);
        char buf[4096];
        int n;
        while ((n = read(f, buf, sizeof(buf))) > 0)
            require(fwrite(buf, 1, n, stdout) == (size_t)n);
        require(n == 0);
        close(f);
        require(unlink("/case") == 0 && unlink("/output") == 0);
        fflush(stdout);
    }
    return 0;
}
