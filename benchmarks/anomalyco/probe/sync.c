// Diagnostic for the single-threaded study process. Keep syscall results and
// errno intact. Only observe drains. Never emulate or suppress one.
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/param.h>
#include <time.h>
#include <unistd.h>

static int trace(int fd, const char *op, uint64_t start, int result) {
    const int saved = errno;
    const uint64_t elapsed = clock_gettime_nsec_np(CLOCK_UPTIME_RAW) - start;
    char path[MAXPATHLEN];
    if (fcntl(fd, F_GETPATH, path) == 0) {
        const char *base = strrchr(path, '/');
        if (base && strncmp(base + 1, "mail-", 5) == 0) {
            fprintf(stderr, "sync,%s,%s,%llu,%d\n", base + 1, op, elapsed, result);
        }
    }
    errno = saved;
    return result;
}

static int traced_fsync(int fd) {
    const uint64_t start = clock_gettime_nsec_np(CLOCK_UPTIME_RAW);
    return trace(fd, "fsync", start, fsync(fd));
}

// Both sync commands take no third argument. dyld resolves calls made from
// this library to the original functions, including F_GETPATH above.
__attribute__((used)) static int traced_drain(int fd, int cmd) {
    const uint64_t start = clock_gettime_nsec_np(CLOCK_UPTIME_RAW);
    const char *op = cmd == F_FULLFSYNC ? "F_FULLFSYNC" : "F_BARRIERFSYNC";
    return trace(fd, op, start, fcntl(fd, cmd));
}

// fcntl is variadic. Tail-branch on arm64 so unrelated commands retain their
// original arguments, including commands without any optional argument.
#define STR_INNER(x) #x
#define STR(x) STR_INNER(x)
__attribute__((naked)) static int traced_fcntl(int fd, int cmd, ...) {
    __asm__("cmp w1, #" STR(F_BARRIERFSYNC) "\n"
            "b.eq 1f\n"
            "cmp w1, #" STR(F_FULLFSYNC) "\n"
            "b.eq 1f\n"
            "b _fcntl\n1: b _traced_drain\n");
}

__attribute__((used, section("__DATA,__interpose")))
static const struct { const void *replacement, *original; } hooks[] = {
    {traced_fsync, fsync},
    {traced_fcntl, fcntl},
};
