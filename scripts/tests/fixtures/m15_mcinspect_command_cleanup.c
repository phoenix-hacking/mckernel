/* Nonshipped callback observer for the verbatim Rust mcinspect module.
 * Real /dev/null descriptors expose leaked or duplicate closes. The synthetic
 * callbacks establish no BFD, DWARF, device or native-runtime qualification. */
#include <errno.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

typedef void (*usage_fn)(char **);
typedef int (*symbols_fn)(char *);
typedef int (*open_fn)(const char *);
typedef int (*init_fn)(int, void **, void **);
typedef void (*globals_fn)(void *);
typedef int (*ps_fn)(void *);
typedef int (*vtop_fn)(void *, int, uintptr_t);
typedef int (*finish_fn)(void *, void **);
typedef int (*close_fn)(int);

extern int mcinspect_main_body_result(char **, int, char *, int, int, int,
                                    uintptr_t, usage_fn, symbols_fn, open_fn,
                                    init_fn, globals_fn, ps_fn, vtop_fn,
                                    finish_fn, close_fn);
/* The library configuration imports this original C ABI global. */
int mcfd = -1;

static int config[13], device_fd = -1, kernel_fd = -1;
static int device_closes, kernel_closes, callback_errors, dwarf_initialized;
static char events[512];
static int debugger;
static char image[] = "matching-kernel.img";

static void require(int condition, const char *message)
{
    if (!condition) {
        fprintf(stderr, "observer: %s\n", message);
        ++callback_errors;
    }
}

static void event(const char *name)
{
    if (events[0])
        strcat(events, ",");
    strcat(events, name);
}

static int is_open(int fd)
{
    return fd >= 0 && fcntl(fd, F_GETFD) >= 0;
}

static void active_debugger(void *dbg)
{
    require(dbg == &debugger && dwarf_initialized, "initialized debugger must be passed through");
    require(is_open(device_fd) && is_open(kernel_fd), "both descriptors must remain open during use");
    require(mcfd == device_fd, "kernel readers need the current device descriptor");
}

static void observed_usage(char **argv)
{
    event("usage");
    require(argv && !strcmp(argv[0], "mcinspect"), "usage argv");
}

static int observed_symbols(char *path)
{
    event("symbols");
    require(path == image, "symbol image identity");
    return config[4];
}

static int observed_open(const char *path)
{
    if (!strcmp(path, "/dev/mcos0")) {
        event("open-device");
        require(device_fd == -1, "device opened once");
        if (config[5] == 1)
            return -1;
        device_fd = open("/dev/null", O_RDONLY);
        require(device_fd >= 0, "observer device descriptor allocation");
        if (config[11])
            require(device_fd == 0, "descriptor zero must be exercised");
        return device_fd;
    }
    event("open-kernel");
    require(path == image, "DWARF image identity");
    require(is_open(device_fd) && mcfd == device_fd, "device owned before kernel open");
    require(kernel_fd == -1, "kernel opened once");
    if (config[5] == 2)
        return -1;
    kernel_fd = open("/dev/null", O_RDONLY);
    require(kernel_fd >= 0, "observer kernel descriptor allocation");
    return kernel_fd;
}

static int observed_init(int fd, void **dbg, void **error)
{
    event("dwarf-init");
    require(fd == kernel_fd && is_open(fd), "DWARF takes the open kernel descriptor");
    require(is_open(device_fd), "device still owned during DWARF init");
    *error = NULL;
    if (config[6])
        return config[6];
    dwarf_initialized = 1;
    *dbg = &debugger;
    return 0;
}

static void observed_globals(void *dbg)
{
    event("globals");
    active_debugger(dbg);
}

static int observed_ps(void *dbg)
{
    event("ps");
    active_debugger(dbg);
    return config[7];
}

static int observed_vtop(void *dbg, int pid, uintptr_t address)
{
    event("vtop");
    active_debugger(dbg);
    require(pid == 37 && address == 0x1234, "vtop request passed through");
    return config[8];
}

static int observed_finish(void *dbg, void **error)
{
    event("dwarf-finish");
    active_debugger(dbg);
    require(error && !*error, "DWARF error slot passed through");
    dwarf_initialized = 0;
    return config[9];
}

static int observed_close(int fd)
{
    int failure;
    if (fd == kernel_fd) {
        event("close-kernel");
        require(++kernel_closes == 1, "kernel closed once");
        failure = config[10] == 2;
    } else {
        event("close-device");
        require(fd == device_fd && ++device_closes == 1, "owned device closed once");
        failure = config[10] == 1;
    }
    require(!dwarf_initialized, "finish initialized DWARF before closing its descriptor");
    require(is_open(fd), "close only an owned open descriptor");
    require(close(fd) == 0, "actual observer descriptor close");
    /* Report a cleanup failure after releasing the real fixture resource, so
     * the test observes status propagation and never retries an ambiguous fd. */
    return failure ? -1 : 0;
}

int main(int argc, char **argv)
{
    if (argc != 14)
        return 2;
    for (int i = 0; i < 13; ++i)
        config[i] = atoi(argv[i + 1]);
    int saved_stdin = -1;
    if (config[11]) {
        saved_stdin = dup(STDIN_FILENO);
        if (saved_stdin < 0 || close(STDIN_FILENO))
            return 3;
    }
    char *tool_argv[] = {"mcinspect", NULL};
    int status = mcinspect_main_body_result(
        tool_argv, config[0], config[1] ? image : NULL, config[2], config[3],
        37, 0x1234, observed_usage, observed_symbols, observed_open, observed_init,
        observed_globals, observed_ps, observed_vtop, observed_finish,
        config[12] ? NULL : observed_close);
    int open_descriptors = is_open(device_fd) + is_open(kernel_fd);
    printf("{\"status\":%d,\"events\":\"%s\",\"open_descriptors\":%d,"
           "\"mcfd\":%d,\"callback_errors\":%d}\n",
           status, events, open_descriptors, mcfd, callback_errors);
    /* Clean up baseline failures after observing them; test runs own only these
     * descriptors, and do not infer cleanup from an empty process list. */
    if (is_open(device_fd))
        close(device_fd);
    if (is_open(kernel_fd))
        close(kernel_fd);
    if (saved_stdin >= 0) {
        if (dup2(saved_stdin, STDIN_FILENO) != STDIN_FILENO || close(saved_stdin))
            return 4;
    }
    return 0;
}
