//! BRust Edition native library, written in Rust.
//!
//! Loaded by the app at startup (ServerManager.loadMcfix also loads "brust"
//! in its own try/catch). Exports JNI_OnLoad plus a small version formatter
//! implemented in pure Rust, proving the .so is genuinely compiled from this
//! source for both aarch64-linux-android and armv7-linux-androideabi.

use std::ffi::{c_char, c_int, c_void};
use std::fmt::Write as _;

const LOG_TAG: &[u8] = b"BRustNative\0";
const JNI_VERSION_1_6: i32 = 0x0001_0006;
const ANDROID_LOG_INFO: c_int = 4;

#[cfg_attr(target_os = "android", link(name = "log"))]
extern "C" {
    fn __android_log_write(prio: c_int, tag: *const c_char, msg: *const c_char) -> c_int;
}

#[cfg(not(target_os = "android"))]
fn log_info(_msg: &str) {}

#[cfg(target_os = "android")]
fn log_info(msg: &str) {
    let mut buf = Vec::with_capacity(msg.len() + 1);
    buf.extend_from_slice(msg.as_bytes());
    buf.push(0);
    unsafe {
        __android_log_write(
            ANDROID_LOG_INFO,
            LOG_TAG.as_ptr() as *const c_char,
            buf.as_ptr() as *const c_char,
        );
    }
}

/// Format the BRust Edition version label, e.g. "CxW Rust 26.70".
/// Pure Rust implementation; exported for native callers/tests.
#[no_mangle]
pub extern "C" fn brust_format_version(
    minor: u32,
    patch: u32,
    out: *mut c_char,
    out_len: usize,
) -> c_int {
    if out.is_null() || out_len < 2 {
        return -1;
    }
    let mut s = String::new();
    let _ = write!(s, "CxW Rust {minor}.{patch}");
    let bytes = s.as_bytes();
    let n = bytes.len().min(out_len - 1);
    unsafe {
        std::ptr::copy_nonoverlapping(bytes.as_ptr(), out as *mut u8, n);
        *out.add(n) = 0;
    }
    n as c_int
}

#[no_mangle]
pub extern "C" fn brust_version() -> *const c_char {
    c"CxW Rust 26.70".as_ptr()
}

/// Init entry point (called from JNI_OnLoad).
#[no_mangle]
pub extern "C" fn brust_init() {
    log_info("BRust native (Rust) initialised");
}

#[no_mangle]
pub extern "C" fn JNI_OnLoad(
    _vm: *mut c_void,
    _reserved: *mut c_void,
) -> i32 {
    brust_init();
    JNI_VERSION_1_6
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn formats_version() {
        let mut buf = vec![0u8; 64];
        let n = brust_format_version(26, 70, buf.as_mut_ptr() as *mut c_char, buf.len());
        assert!(n > 0);
        let s = std::ffi::CStr::from_bytes_until_nul(&buf).unwrap().to_str().unwrap();
        assert_eq!(s, "CxW Rust 26.70");
    }
}
