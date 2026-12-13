//! A picture of the window, for the water to start from. It is held in memory
//! only and is never written to disk, because it can show task text.

use std::ffi::c_void;
use std::ptr;

pub type Hwnd = isize;

#[repr(C)]
#[derive(Clone, Copy, Default)]
pub struct Rect {
    pub left: i32,
    pub top: i32,
    pub right: i32,
    pub bottom: i32,
}

impl Rect {
    pub fn width(&self) -> i32 {
        self.right - self.left
    }

    pub fn height(&self) -> i32 {
        self.bottom - self.top
    }
}

/// The pixels, row by row from the top, four bytes each: red, green, blue, solid.
pub struct Picture {
    pub width: i32,
    pub height: i32,
    pub pixels: Vec<u8>,
}

#[repr(C)]
struct BitmapInfo {
    size: u32,
    width: i32,
    height: i32,
    planes: u16,
    bit_count: u16,
    compression: u32,
    size_image: u32,
    x_per_meter: i32,
    y_per_meter: i32,
    colors_used: u32,
    colors_important: u32,
    colors: [u32; 1],
}

#[link(name = "user32")]
extern "system" {
    fn GetWindowRect(hwnd: Hwnd, rect: *mut Rect) -> i32;
    fn GetDC(hwnd: Hwnd) -> isize;
    fn ReleaseDC(hwnd: Hwnd, dc: isize) -> i32;
    fn PrintWindow(hwnd: Hwnd, dc: isize, flags: u32) -> i32;
}

#[link(name = "gdi32")]
extern "system" {
    fn CreateCompatibleDC(dc: isize) -> isize;
    fn CreateDIBSection(
        dc: isize,
        info: *const BitmapInfo,
        usage: u32,
        bits: *mut *mut c_void,
        section: isize,
        offset: u32,
    ) -> isize;
    fn SelectObject(dc: isize, object: isize) -> isize;
    fn DeleteObject(object: isize) -> i32;
    fn DeleteDC(dc: isize) -> i32;
    fn GdiFlush() -> i32;
}

#[link(name = "dwmapi")]
extern "system" {
    fn DwmGetWindowAttribute(hwnd: Hwnd, attribute: u32, out: *mut c_void, size: u32) -> i32;
}

/// The bounds that are seen, without the invisible resize border around them.
const DWMWA_EXTENDED_FRAME_BOUNDS: u32 = 9;
/// Also draws what the web view draws.
const PW_RENDERFULLCONTENT: u32 = 2;

/// Takes a picture of the window and says where on the screen it is. Do not call
/// it from the window's own thread, which has to be free to draw.
pub fn take(hwnd: Hwnd) -> Option<(Rect, Picture)> {
    let mut whole = Rect::default();
    if unsafe { GetWindowRect(hwnd, &mut whole) } == 0 {
        return None;
    }
    let seen = visible_bounds(hwnd).unwrap_or(whole);
    let left = (seen.left - whole.left).clamp(0, whole.width());
    let top = (seen.top - whole.top).clamp(0, whole.height());
    let width = seen.width().min(whole.width() - left);
    let height = seen.height().min(whole.height() - top);
    if width <= 0 || height <= 0 {
        return None;
    }

    let info = BitmapInfo {
        // The size of the header, which is everything before the colors.
        size: 40,
        width: whole.width(),
        // Negative: the first row is the top one.
        height: -whole.height(),
        planes: 1,
        bit_count: 32,
        compression: 0,
        size_image: 0,
        x_per_meter: 0,
        y_per_meter: 0,
        colors_used: 0,
        colors_important: 0,
        colors: [0],
    };

    let mut pixels = None;
    unsafe {
        let screen = GetDC(0);
        let memory = CreateCompatibleDC(screen);
        let mut bits: *mut c_void = ptr::null_mut();
        let bitmap = CreateDIBSection(memory, &info, 0, &mut bits, 0, 0);
        if bitmap != 0 && !bits.is_null() {
            let before = SelectObject(memory, bitmap);
            if PrintWindow(hwnd, memory, PW_RENDERFULLCONTENT) != 0 {
                GdiFlush();
                let row_length = whole.width() as usize * 4;
                let all = std::slice::from_raw_parts(
                    bits.cast::<u8>(),
                    row_length * whole.height() as usize,
                );
                pixels = Some(crop(
                    all,
                    row_length,
                    left as usize,
                    top as usize,
                    width as usize,
                    height as usize,
                ));
            }
            SelectObject(memory, before);
        }
        if bitmap != 0 {
            DeleteObject(bitmap);
        }
        DeleteDC(memory);
        ReleaseDC(0, screen);
    }

    pixels.map(|pixels| {
        (
            seen,
            Picture {
                width,
                height,
                pixels,
            },
        )
    })
}

fn visible_bounds(hwnd: Hwnd) -> Option<Rect> {
    let mut rect = Rect::default();
    let result = unsafe {
        DwmGetWindowAttribute(
            hwnd,
            DWMWA_EXTENDED_FRAME_BOUNDS,
            (&mut rect as *mut Rect).cast(),
            std::mem::size_of::<Rect>() as u32,
        )
    };
    (result == 0).then_some(rect)
}

/// Cuts out the visible part and turns Windows' blue, green, red order around.
fn crop(
    all: &[u8],
    row_length: usize,
    left: usize,
    top: usize,
    width: usize,
    height: usize,
) -> Vec<u8> {
    let mut pixels = Vec::with_capacity(width * height * 4);
    for row in top..top + height {
        let start = row * row_length + left * 4;
        for pixel in all[start..start + width * 4].chunks_exact(4) {
            pixels.extend_from_slice(&[pixel[2], pixel[1], pixel[0], 255]);
        }
    }
    pixels
}
