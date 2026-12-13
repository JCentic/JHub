// The desktop window over the running JHub server, the pill that takes its place
// while it is minimized, and the tray icon it waits behind while closed.
// The release build opens without a console window behind it.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod fly;
mod picture;
mod tray;

use tauri::webview::PageLoadEvent;
use tauri::{AppHandle, Manager, PhysicalPosition, Window, WindowEvent};

const MAIN: &str = "main";
const PILL: &str = "pill";
const WATER: &str = "water";
/// Given at sign-in, to start in the tray with no window.
const HIDDEN: &str = "--hidden";

/// Puts the pill at the top center of the main screen and shows it.
fn show_pill(app: &AppHandle) -> tauri::Result<()> {
    let Some(pill) = app.get_webview_window(PILL) else {
        return Ok(());
    };
    if let Some(screen) = pill.primary_monitor()? {
        let free = screen.size().width as i32 - pill.outer_size()?.width as i32;
        let left = screen.position().x + free / 2;
        pill.set_position(PhysicalPosition::new(left, screen.position().y))?;
    }
    pill.show()
}

fn hide_pill(app: &AppHandle) -> tauri::Result<()> {
    match app.get_webview_window(PILL) {
        Some(pill) => pill.hide(),
        None => Ok(()),
    }
}

/// Called by the pill when it is clicked.
#[tauri::command]
fn open_main(app: AppHandle) -> tauri::Result<()> {
    fly::open(&app)
}

/// For the ways of minimizing that skip the button, such as Windows+D. A
/// minimized window also leaves the taskbar, so only the pill is left.
fn swap_with_pill(window: &Window) -> tauri::Result<()> {
    // Already put away: nothing changes until the pill is clicked.
    if !window.is_visible()? {
        return Ok(());
    }
    if window.is_minimized()? {
        fly::forget();
        show_pill(window.app_handle())?;
        window.hide()
    } else {
        hide_pill(window.app_handle())
    }
}

/// Closing only puts the window away. The program ends with Quit in the tray.
fn close_to_tray(window: &Window) -> tauri::Result<()> {
    fly::forget();
    hide_pill(window.app_handle())?;
    tray::close(window.app_handle())
}

fn on_window_event(window: &Window, event: &WindowEvent) {
    if window.label() != MAIN {
        return;
    }
    match event {
        // Windows reports minimizing and restoring as a change of size.
        WindowEvent::Resized(_) => {
            if let Err(error) = swap_with_pill(window) {
                eprintln!("The pill could not be updated: {error}");
            }
        }
        WindowEvent::CloseRequested { api, .. } => {
            api.prevent_close();
            if let Err(error) = close_to_tray(window) {
                eprintln!("The window could not be closed: {error}");
            }
        }
        _ => {}
    }
}

fn main() {
    let builder = tauri::Builder::default();
    // One copy at a time, so there is only one icon by the clock. It goes first,
    // so a second copy ends before making anything. Not while developing, or
    // `npm run dev` would hand over to the everyday copy and end.
    #[cfg(not(debug_assertions))]
    let builder = builder.plugin(tauri_plugin_single_instance::init(|app, args, _| {
        if !args.iter().any(|arg| arg == HIDDEN) {
            tray::show(app);
        }
    }));

    builder
        .invoke_handler(tauri::generate_handler![
            open_main,
            fly::water_picture,
            fly::water_start,
            fly::water_land,
            fly::water_done
        ])
        .on_window_event(on_window_event)
        .on_page_load(|webview, payload| {
            if webview.label() == MAIN && payload.event() == PageLoadEvent::Finished {
                if let Err(error) = tray::page_loaded(webview.app_handle()) {
                    eprintln!("The screens could not be covered: {error}");
                }
            }
        })
        .setup(|app| {
            fly::watch_minimize(app.handle())?;
            tray::add(app.handle())?;
            if std::env::args().any(|arg| arg == HIDDEN) {
                tray::start_hidden();
            } else if let Some(main) = app.get_webview_window(MAIN) {
                main.show()?;
                main.set_focus()?;
            }
            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("JCentic Hub could not start");
}
