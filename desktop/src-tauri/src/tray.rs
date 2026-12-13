//! The icon by the clock. While the window is closed, JCentic Hub waits here.

use std::sync::atomic::{AtomicBool, AtomicU64, Ordering};
use std::thread;
use std::time::Duration;

use tauri::menu::{Menu, MenuItem, PredefinedMenuItem};
use tauri::tray::{MouseButton, MouseButtonState, TrayIconBuilder, TrayIconEvent};
use tauri::{AppHandle, Manager};

const OPEN: &str = "open";
const QUIT: &str = "quit";

/// Set while put away, so that opening JCentic Hub starts with the loading screen.
static CLOSED: AtomicBool = AtomicBool::new(false);
/// Tells one closing from the next, so an earlier one cannot hide the window.
static CLOSINGS: AtomicU64 = AtomicU64::new(0);

/// The time the screens take to play the opening backwards.
const CLOSING: Duration = Duration::from_millis(1500);

/// Puts the window away in the tray, after the opening has played backwards.
pub fn close(app: &AppHandle) -> tauri::Result<()> {
    // A second press of X while it is closing changes nothing.
    if CLOSED.swap(true, Ordering::SeqCst) {
        return Ok(());
    }
    let number = CLOSINGS.fetch_add(1, Ordering::SeqCst) + 1;
    tell_screens(app, "jhub-close")?;
    let wait = if crate::fly::animations_on() {
        CLOSING
    } else {
        Duration::ZERO
    };

    let app = app.clone();
    thread::spawn(move || {
        thread::sleep(wait);
        // Not if it was opened again in the meantime.
        if !CLOSED.load(Ordering::SeqCst) || CLOSINGS.load(Ordering::SeqCst) != number {
            return;
        }
        if let Some(main) = app.get_webview_window(crate::MAIN) {
            if let Err(error) = main.hide() {
                eprintln!("The window could not be closed: {error}");
            }
        }
    });
    Ok(())
}

/// Starts as if already closed, so the first opening has the loading screen.
pub fn start_hidden() {
    CLOSED.store(true, Ordering::SeqCst);
}

/// Screens that load while put away wait at the loading screen, so they are not
/// seen for a moment when the window first appears.
pub fn page_loaded(app: &AppHandle) -> tauri::Result<()> {
    if CLOSED.load(Ordering::SeqCst) {
        tell_screens(app, "jhub-close")?;
    }
    Ok(())
}

/// Adds the icon. A left click opens the app, and a right click shows the menu.
pub fn add(app: &AppHandle) -> tauri::Result<()> {
    let open = MenuItem::with_id(app, OPEN, "Open JCentic Hub", true, None::<&str>)?;
    let line = PredefinedMenuItem::separator(app)?;
    let quit = MenuItem::with_id(app, QUIT, "Quit", true, None::<&str>)?;
    let menu = Menu::with_items(app, &[&open, &line, &quit])?;

    let mut tray = TrayIconBuilder::new()
        .tooltip("JCentic Hub")
        .menu(&menu)
        .show_menu_on_left_click(false)
        .on_menu_event(|app, event| match event.id.as_ref() {
            OPEN => show(app),
            QUIT => app.exit(0),
            _ => {}
        })
        .on_tray_icon_event(|tray, event| {
            if let TrayIconEvent::Click {
                button: MouseButton::Left,
                button_state: MouseButtonState::Up,
                ..
            } = event
            {
                show(tray.app_handle());
            }
        });
    if let Some(icon) = app.default_window_icon() {
        tray = tray.icon(icon.clone());
    }
    tray.build(app)?;
    Ok(())
}

/// The same as clicking the pill, so water that flew up pours back down.
pub fn show(app: &AppHandle) {
    if CLOSED.swap(false, Ordering::SeqCst) {
        if let Err(error) = tell_screens(app, "jhub-reopen") {
            eprintln!("The loading screen could not be started: {error}");
        }
    }
    if let Err(error) = crate::fly::open(app) {
        eprintln!("JCentic Hub could not be opened: {error}");
    }
}

/// The screens listen for these to hold and to play their opening.
fn tell_screens(app: &AppHandle, event: &str) -> tauri::Result<()> {
    match app.get_webview_window(crate::MAIN) {
        Some(main) => main.eval(format!("window.dispatchEvent(new Event('{event}'))")),
        None => Ok(()),
    }
}
