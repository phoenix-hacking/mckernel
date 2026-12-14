"""Exercise the production shebang trim on benign, locally owned script data.

The C check compiles the fallback load_elf_desc body and reads actual executable
temporary files. The Rust check compiles the verbatim production trim functions
and uses real libc getline/FILE allocation. Neither check runs a script, executor,
device operation, container, or native guest. This is bounded functional evidence,
not complete M15-F02 or deployed ABI/provider acceptance.
"""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
CASES = (
    (b"#!/bin/sh", "/bin/sh"),
    (b"#!/bin/sh\n", "/bin/sh"),
    (b"#!/bin/sh\t ", "/bin/sh"),
    (b"#!/bin/sh -e", "/bin/sh -e"),
    (b"#!/bin/sh -e\n", "/bin/sh -e"),
    (b"#!\n", ""),
)


def item(source, signature):
    start = source.index(signature)
    opening = source.index("{", start)
    depth, end = 1, opening + 1
    while depth:
        depth += (source[end] == "{") - (source[end] == "}")
        end += 1
    return source[start:end]


C_PREFIX = r'''
#define _GNU_SOURCE
#include <assert.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>
#define __dprintf(...) ((void)0)
#define MCEXEC_UP_OPEN_EXEC 0
struct program_load_desc { int num_sections; };
static int fd = -1;
static char *exec_path;
/* A shebang returns before every one of these operations. */
static int ioctl(int f, unsigned long request, ...) {
    (void)f; (void)request; abort();
}
static struct program_load_desc *load_elf(FILE *fp, char **interp) {
    (void)fp; (void)interp; abort();
}
static struct program_load_desc *load_interp(struct program_load_desc *desc, FILE *fp) {
    (void)desc; (void)fp; abort();
}
static char *search_file(char *path, int mode) {
    (void)path; (void)mode; abort();
}
'''

C_MAIN = r'''
int main(int argc, char **argv) {
    assert(argc == 3);
    struct program_load_desc sentinel;
    struct program_load_desc *desc = &sentinel;
    char *shebang = NULL;
    int ret = load_elf_desc(argv[1], &desc, &shebang);
    assert(ret == 0 && desc == &sentinel && shebang != NULL);
    if (strcmp(shebang, argv[2]) != 0) {
        fprintf(stderr, "interpreter <%s>, expected <%s>\n", shebang, argv[2]);
        free(shebang);
        return 1;
    }
    free(shebang);
    return 0;
}
'''


class CShebangEofTests(unittest.TestCase):
    def test_fallback_reads_complete_interpreter_from_real_file(self):
        cc = shutil.which(os.environ.get("CC") or "gcc")
        if not cc:
            self.skipTest("GCC unavailable")
        source = (ROOT / "executer/user/mcexec.c").read_text()
        body = item(source, "int load_elf_desc(char *filename, struct program_load_desc **desc_p,\n\t\tchar **shebang_p)\n{")
        with tempfile.TemporaryDirectory(prefix="m15-f02-shebang-c-") as temporary:
            directory = Path(temporary)
            fixture, binary = directory / "fixture.c", directory / "fixture"
            fixture.write_text(C_PREFIX + body + C_MAIN)
            result = subprocess.run([cc, "-std=gnu11", "-O1", "-Wall", "-Wextra", "-Werror",
                                     str(fixture), "-o", str(binary)], capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            for index, (content, expected) in enumerate(CASES):
                with self.subTest(content=content):
                    script = directory / f"owned-script-{index}"
                    script.write_bytes(content)
                    script.chmod(0o700)
                    result = subprocess.run([str(binary), str(script), expected], capture_output=True, text=True, timeout=5)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class RustShebangEofTests(unittest.TestCase):
    def test_real_getline_bytes_and_owned_base(self):
        rustc = shutil.which(os.environ.get("RUSTC") or "rustc")
        if not rustc:
            self.skipTest("Rust compiler unavailable; bind RUSTC to run the production Rust check")
        source = (ROOT / "executer/user/rust/mcexec_helpers.rs").read_text()
        actual = "\n\n".join(item(source, signature) for signature in (
            "unsafe fn cstr_len(", "unsafe fn trim_shebang_line(", "unsafe fn shebang_trim_to_base("))
        template = (Path(__file__).parent / "fixtures/m15_f02_shebang_eof.rs").read_text()
        self.assertEqual(template.count("\n@ACTUAL_ITEMS@\n"), 1)
        with tempfile.TemporaryDirectory(prefix="m15-f02-shebang-rust-") as temporary:
            directory = Path(temporary)
            fixture, binary = directory / "fixture.rs", directory / "fixture"
            fixture.write_text(template.replace("\n@ACTUAL_ITEMS@\n", "\n" + actual + "\n"))
            result = subprocess.run([rustc, "--edition=2021", "--test", "-C", "opt-level=1",
                                     str(fixture), "-o", str(binary)], capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            result = subprocess.run([str(binary), "--test-threads=1"], capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("2 passed; 0 failed", result.stdout)


if __name__ == "__main__":
    unittest.main()
