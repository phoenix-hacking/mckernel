// HOST-only functional fixture. The substituted items are verbatim production
// string functions; libc supplies real FILE/getline allocation and ownership.
#![allow(dead_code)]
use core::ffi::{c_int, c_void};
use std::ffi::CStr;

unsafe extern "C" {
    fn tmpfile() -> *mut c_void;
    fn fwrite(ptr: *const u8, size: usize, count: usize, fp: *mut c_void) -> usize;
    fn rewind(fp: *mut c_void);
    fn fgetc(fp: *mut c_void) -> c_int;
    fn getline(line: *mut *mut u8, capacity: *mut usize, fp: *mut c_void) -> isize;
    fn fclose(fp: *mut c_void) -> c_int;
    fn free(ptr: *mut u8);
}

@ACTUAL_ITEMS@

#[test]
fn real_getline_preserves_eof_interpreter_and_parameter_bytes() {
    let cases: &[(&[u8], &[u8])] = &[
        (b"#!/bin/sh", b"/bin/sh"),
        (b"#!/bin/sh\n", b"/bin/sh"),
        (b"#!/bin/sh\t ", b"/bin/sh"),
        (b"#!/bin/sh -e", b"/bin/sh -e"),
        (b"#!/bin/sh -e\n", b"/bin/sh -e"),
        (b"#!  /bin/sh\t \n", b"/bin/sh"),
        (b"#!\n", b""),
    ];
    for &(script, expected) in cases {
        unsafe {
            let fp = tmpfile();
            assert!(!fp.is_null());
            assert_eq!(fwrite(script.as_ptr(), 1, script.len(), fp), script.len());
            rewind(fp);
            // load_elf_desc has consumed these two bytes before getline.
            assert_eq!(fgetc(fp), b'#' as c_int);
            assert_eq!(fgetc(fp), b'!' as c_int);
            let mut base = core::ptr::null_mut();
            let mut capacity = 0;
            assert_eq!(getline(&mut base, &mut capacity, fp), (script.len() - 2) as isize);
            assert_eq!(fclose(fp), 0);
            let trimmed = shebang_trim_to_base(base);
            assert_eq!(trimmed, base, "getline allocation base must remain the owner");
            assert_eq!(CStr::from_ptr(trimmed.cast()).to_bytes(), expected, "script: {:?}", script);
            free(base);
        }
    }
}

#[test]
fn empty_string_trim_does_not_remove_a_byte() {
    let mut empty = [0u8];
    let base = empty.as_mut_ptr();
    assert_eq!(unsafe { trim_shebang_line(base) }, base);
    assert_eq!(empty, [0]);
}
