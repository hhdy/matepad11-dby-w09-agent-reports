// UFS rebind preinit — freestanding (raw syscalls, no libc)
typedef unsigned long ulong;
typedef long long ll;

static long sc(long n, long a, long b, long c) {
    register long x8 asm("x8") = n;
    register long x0 asm("x0") = a;
    register long x1 asm("x1") = b;
    register long x2 asm("x2") = c;
    __asm__ volatile("svc 0" : "+r"(x0) : "r"(x8), "r"(x1), "r"(x2) : "memory", "cc");
    return x0;
}
static long slen(const char *s) { long n = 0; while (s[n]) n++; return n; }
static long wfile(const char *p, const char *s, long n) {
    long fd = sc(56, -100, (long)p, 0);
    if (fd < 0) return fd;
    sc(64, fd, (long)s, n);
    sc(57, fd, 0, 0);
    return 0;
}
static void kmsg(const char *s) {
    long fd = sc(56, -100, (long)"/dev/kmsg", 01 | 0100);
    if (fd >= 0) { sc(64, fd, (long)s, slen(s)); sc(57, fd, 0, 0); }
}
static void tty0(const char *s) {
    long fd = sc(56, -100, (long)"/dev/tty0", 01 | 02);   // O_WRONLY|O_APPEND? use WRONLY
    if (fd >= 0) { sc(64, fd, (long)s, slen(s)); sc(57, fd, 0, 0); }
    kmsg(s);
}
static void sleep1(void) { struct { long a, b; } t = { 1, 0 }; sc(101, (long)&t, 0, 0); }
static char unbind_arg[] = "1d84000.ufshc";

void __attribute__((noreturn)) _start(void) {
    sc(34, -100, (long)"/sys", 0755);         // mkdirat /sys
    sc(34, -100, (long)"/proc", 0755);        // mkdirat /proc
    sc(34, -100, (long)"/dev", 0755);         // mkdirat /dev
    sc(165, (long)"sysfs", (long)"/sys", 0);    // mount sysfs
    sc(165, (long)"proc", (long)"/proc", 0);    // mount proc
    sc(165, (long)"devtmpfs", (long)"/dev", 0); // mount devtmpfs

    // rebind: unbind -> sleep 1s -> bind
    wfile("/sys/bus/platform/drivers/ufshcd-qcom/unbind", unbind_arg, 13);
    sleep1();
    wfile("/sys/bus/platform/drivers/ufshcd-qcom/bind", unbind_arg, 13);

    // wait up to 5s
    for (int i = 0; i < 5; i++) sleep1();

    // check /dev/block/sda presence — report BOTH to tty0 (visible on screen) and kmsg
    long sda = sc(48, -100, (long)"/dev/block/sda", 0);   // faccessat F_OK
    // also check /sys/block/sda (sysfs registration) per AI1 checklist
    long sysblk = sc(48, -100, (long)"/sys/block/sda", 0);
    if (sda == 0 && sysblk == 0)
        tty0("RBOK: /dev/block/sda + /sys/block/sda PRESENT\n");
    else if (sda == 0)
        tty0("RBOK-PARTIAL: /dev/block/sda present, /sys/block/sda absent\n");
    else if (sysblk == 0)
        tty0("RBOK-PARTIAL: /sys/block/sda present, /dev/block/sda absent\n");
    else
        tty0("RBFAIL: sda ABSENT after rebind (both sys+dev)\n");

    // hand off to the real first-stage init
    tty0("RB: exec /init.real\n");
    sc(34, -100, (long)"/init.real", 0700);   // chmodat ensure exec bit
    char *argv[] = { "/init.real", 0 };
    char *envp[] = { "PATH=/init.real", 0 };
    sc(221, (long)"/init.real", (long)argv, (long)envp);  // execve

    // exec failed -> slow blink, no reboot loop
    for (;;) { struct { long a, b; } t = { 30, 0 }; sc(101, (long)&t, 0, 0); }
}
