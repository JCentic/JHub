//! The icon by the clock. While the window is closed, JCentic Hub waits here.

use tauri::menu::{Menu, MenuItem, PredefinedMenuItem};
use tauri::tray::{MouseButton, MouseButtonState, TrayIconBuilder, TrayIconEvent};
use tauri::AppHandle;

const OPEN: &str = "open";
const QUIT: &str = "quit";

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
fn show(app: &AppHandle) {
    if let Err(error) = crate::fly::open(app) {
        eprintln!("JCentic Hub could not be opened: {error}");
    }
}
