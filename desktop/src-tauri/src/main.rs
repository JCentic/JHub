// The desktop window over the running JHub server.
// The release build opens without a console window behind it.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

fn main() {
    tauri::Builder::default()
        .run(tauri::generate_context!())
        .expect("JCentic Hub could not start");
}
