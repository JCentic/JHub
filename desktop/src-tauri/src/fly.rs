//! The window turns into water and flows into the pill when minimized, and back
//! again when the pill is clicked.
//!
//! Windows draws its own minimize animation and has no way to replace it, so the
//! click on the minimize button is caught before Windows acts on it. The window
//! is then hidden here instead of being minimized, and `water.html`, on a
//! see-through layer over the screen, draws the water.
//!
//! The page reports each step back: `water_start` when it has drawn its first
//! frame, `water_land` when the water has arrived, and `water_done` at the end.

use std::ffi::c_void;
use std::sync::{Mutex, MutexGuard, OnceLock, PoisonError};
use std::thread;
use std::time::Duration;

use tauri::ipc::Response;
use tauri::{AppHandle, Manager, Monitor, PhysicalPosition, PhysicalSize};

use crate::picture::{self, Hwnd};

/// A flight that has not finished by now is finished without the water, so the
/// window can never be lost.
const TOO_LONG: Duration = Duration::from_secs(4);
/// Windows 11 rounds the corners of a window that is not maximized.
const CORNER: u32 = 8;

#[derive(Clone, Copy, PartialEq)]
enum Way {
    Up,
    Down,
}

/// Where the window was, in the units the page draws in.
#[derive(Clone, Copy)]
struct Journey {
    x: f64,
    y: f64,
    width: f64,
    height: f64,
    screen_width: f64,
    screen_height: f64,
    radius: u32,
    picture_width: i32,
    picture_height: i32,
}

struct State {
    /// Tells one flight from the next.
    number: u64,
    /// Set while a flight is running, so a second click does nothing.
    flying: Option<Way>,
    /// Held only until the page has fetched it.
    picture: Option<Vec<u8>>,
    /// Set while the window is up in the pill as water.
    home: Option<Journey>,
}

static APP: OnceLock<AppHandle> = OnceLock::new();
static STATE: Mutex<State> = Mutex::new(State {
    number: 0,
    flying: None,
    picture: None,
    home: None,
});

// The few Windows functions needed. Tauri has no minimize event to listen for.
type SubclassProc = unsafe extern "system" fn(Hwnd, u32, usize, isize, usize, usize) -> isize;

#[link(name = "user32")]
extern "system" {
    fn IsZoomed(hwnd: Hwnd) -> i32;
    fn SystemParametersInfoW(action: u32, param: u32, out: *mut c_void, update: u32) -> i32;
}

#[link(name = "comctl32")]
extern "system" {
    fn SetWindowSubclass(hwnd: Hwnd, proc: SubclassProc, id: usize, data: usize) -> i32;
    fn DefSubclassProc(hwnd: Hwnd, message: u32, wparam: usize, lparam: isize) -> isize;
}

const WM_SYSCOMMAND: u32 = 0x0112;
const SC_MINIMIZE: usize = 0xF020;
const SPI_GETCLIENTAREAANIMATION: u32 = 0x1042;

/// Catches the minimize button. Call once, from the thread that owns the window.
pub fn watch_minimize(app: &AppHandle) -> tauri::Result<()> {
    let _ = APP.set(app.clone());
    if let Some(main) = app.get_webview_window(crate::MAIN) {
        let hwnd = main.hwnd()?.0 as Hwnd;
        unsafe { SetWindowSubclass(hwnd, on_message, 1, 0) };
    }
    Ok(())
}

unsafe extern "system" fn on_message(
    hwnd: Hwnd,
    message: u32,
    wparam: usize,
    lparam: isize,
    _id: usize,
    _data: usize,
) -> isize {
    // The lowest four bits are used by Windows itself.
    if message == WM_SYSCOMMAND && wparam & 0xFFF0 == SC_MINIMIZE {
        minimize(hwnd);
        return 0;
    }
    DefSubclassProc(hwnd, message, wparam, lparam)
}

fn state() -> MutexGuard<'static, State> {
    STATE.lock().unwrap_or_else(PoisonError::into_inner)
}

/// Starts the flight up off the window's own thread, which must stay free to
/// draw while its picture is taken.
fn minimize(hwnd: Hwnd) {
    let Some(app) = APP.get() else { return };
    let number = {
        let mut state = state();
        if state.flying.is_some() {
            return;
        }
        state.number += 1;
        state.flying = Some(Way::Up);
        state.home = None;
        state.number
    };
    thread::spawn(move || {
        let started = fly_up(app, hwnd, number).unwrap_or_else(|error| {
            eprintln!("The water could not be shown: {error}");
            false
        });
        if !started {
            end(app, number);
        }
    });
}

/// Returns false when there is to be no water, so the window is simply put away.
fn fly_up(app: &AppHandle, hwnd: Hwnd, number: u64) -> tauri::Result<bool> {
    if !animations_on() {
        return Ok(false);
    }
    let Some(screen) = app.primary_monitor()? else {
        return Ok(false);
    };
    let Some((seen, taken)) = picture::take(hwnd) else {
        return Ok(false);
    };

    // The pill is on the main screen, so water only flows from there.
    let left = seen.left - screen.position().x;
    let top = seen.top - screen.position().y;
    let middle = (left + seen.width() / 2, top + seen.height() / 2);
    let size = screen.size();
    if middle.0 < 0
        || middle.1 < 0
        || middle.0 >= size.width as i32
        || middle.1 >= size.height as i32
    {
        return Ok(false);
    }

    let scale = screen.scale_factor();
    let units = |value: i32| f64::from(value) / scale;
    let journey = Journey {
        x: units(left),
        y: units(top),
        width: units(seen.width()),
        height: units(seen.height()),
        screen_width: units(size.width as i32),
        screen_height: units(size.height as i32),
        radius: if unsafe { IsZoomed(hwnd) } != 0 {
            0
        } else {
            CORNER
        },
        picture_width: taken.width,
        picture_height: taken.height,
    };
    {
        let mut state = state();
        state.picture = Some(taken.pixels);
        state.home = Some(journey);
    }
    play(app, &screen, journey, Way::Up, number)?;
    Ok(true)
}

/// Brings the window back after the pill is clicked.
pub fn open(app: &AppHandle) -> tauri::Result<()> {
    let flight = {
        let mut state = state();
        if state.flying.is_some() {
            return Ok(());
        }
        state.home.filter(|_| animations_on()).map(|journey| {
            state.number += 1;
            state.flying = Some(Way::Down);
            (state.number, journey)
        })
    };
    if let Some((number, journey)) = flight {
        match app.primary_monitor()? {
            Some(screen) => {
                if let Err(error) = play(app, &screen, journey, Way::Down, number) {
                    eprintln!("The water could not be shown: {error}");
                    end(app, number);
                }
            }
            None => end(app, number),
        }
        return Ok(());
    }

    // There is no water to pour back: it was minimized another way, or
    // animations are off.
    let Some(main) = app.get_webview_window(crate::MAIN) else {
        return Ok(());
    };
    main.unminimize()?;
    main.show()?;
    main.set_focus()?;
    crate::hide_pill(app)
}

/// Called when the window is minimized another way, so no water comes back.
pub fn forget() {
    let mut state = state();
    if state.flying.is_none() {
        state.home = None;
    }
}

/// Lays the see-through layer over the main screen and tells its page to start.
fn play(
    app: &AppHandle,
    screen: &Monitor,
    journey: Journey,
    way: Way,
    number: u64,
) -> tauri::Result<()> {
    let Some(water) = app.get_webview_window(crate::WATER) else {
        end(app, number);
        return Ok(());
    };
    let origin = screen.position();
    let size = screen.size();
    water.set_position(PhysicalPosition::new(origin.x, origin.y))?;
    water.set_size(PhysicalSize::new(size.width, size.height))?;
    // Clicks go straight through it to whatever is underneath.
    water.set_ignore_cursor_events(true)?;
    water.show()?;

    let way = match way {
        Way::Up => "up",
        Way::Down => "down",
    };
    water.eval(format!(
        "fly({{way:'{way}',x:{},y:{},width:{},height:{},screenWidth:{},screenHeight:{},\
         radius:{},pictureWidth:{},pictureHeight:{}}})",
        journey.x,
        journey.y,
        journey.width,
        journey.height,
        journey.screen_width,
        journey.screen_height,
        journey.radius,
        journey.picture_width,
        journey.picture_height,
    ))?;

    let app = app.clone();
    thread::spawn(move || {
        thread::sleep(TOO_LONG);
        end(&app, number);
    });
    Ok(())
}

/// Puts everything where the flight should leave it. Does nothing for a flight
/// that has already ended.
fn end(app: &AppHandle, number: u64) {
    let way = {
        let mut state = state();
        if state.number != number {
            return;
        }
        let Some(way) = state.flying.take() else {
            return;
        };
        state.picture = None;
        if way == Way::Down {
            state.home = None;
        }
        way
    };
    if let Err(error) = settle(app, way) {
        eprintln!("The window could not be put in place: {error}");
    }
}

fn settle(app: &AppHandle, way: Way) -> tauri::Result<()> {
    if let Some(main) = app.get_webview_window(crate::MAIN) {
        match way {
            Way::Up => {
                main.hide()?;
                crate::show_pill(app)?;
            }
            Way::Down => {
                main.show()?;
                main.set_focus()?;
                crate::hide_pill(app)?;
            }
        }
    }
    match app.get_webview_window(crate::WATER) {
        Some(water) => water.hide(),
        None => Ok(()),
    }
}

/// The page fetches the picture once, and it is dropped here as it is sent.
#[tauri::command]
pub fn water_picture() -> Response {
    Response::new(state().picture.take().unwrap_or_default())
}

/// The water is drawn over what it replaces, which can now be hidden.
#[tauri::command]
pub fn water_start(app: AppHandle) -> tauri::Result<()> {
    let way = state().flying;
    match way {
        Some(Way::Up) => match app.get_webview_window(crate::MAIN) {
            Some(main) => main.hide(),
            None => Ok(()),
        },
        Some(Way::Down) => crate::hide_pill(&app),
        None => Ok(()),
    }
}

/// The water has arrived, so the real thing is shown underneath it.
#[tauri::command]
pub fn water_land(app: AppHandle) -> tauri::Result<()> {
    let way = state().flying;
    match way {
        Some(Way::Up) => crate::show_pill(&app),
        Some(Way::Down) => match app.get_webview_window(crate::MAIN) {
            Some(main) => {
                main.show()?;
                main.set_focus()
            }
            None => Ok(()),
        },
        None => Ok(()),
    }
}

#[tauri::command]
pub fn water_done(app: AppHandle) {
    let number = state().number;
    end(&app, number);
}

/// False when "Animation effects" is turned off in Windows.
pub fn animations_on() -> bool {
    let mut on: i32 = 1;
    unsafe {
        SystemParametersInfoW(
            SPI_GETCLIENTAREAANIMATION,
            0,
            (&mut on as *mut i32).cast(),
            0,
        )
    };
    on != 0
}
