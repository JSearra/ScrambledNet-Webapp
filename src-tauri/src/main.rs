// Scrambled Net for Windows: a window that shows the game's web build (../dist),
// which is embedded in the executable, so the game works offline from the first start.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

fn main() {
    tauri::Builder::default()
        .run(tauri::generate_context!())
        .expect("error while running Scrambled Net");
}
