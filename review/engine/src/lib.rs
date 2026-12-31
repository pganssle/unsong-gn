//! The lettering of a comic page, measured and drawn as letter_page.py does it.
//!
//! JavaScript calls the functions at the end of this file. Everything passes as JSON in the module's memory, so
//! there is no generated glue. Nothing here should ever panic, and a mistake in the input comes back as text.

mod cap_heights;
mod draw;
mod edit;
mod font;
mod item;
mod measure;
mod path;
mod scene;
mod schema;
mod shapes;
mod voice;
mod words;

use std::cell::RefCell;

use serde_json::Value;

#[derive(Default)]
pub struct Engine {
    fonts: font::Fonts,
    scenes: scene::Scenes,
}

/// What `call` can do. The numbers are also in review/app/js/engine.js.
pub const FONT_ROLES: u32 = 0;
pub const SCHEMA: u32 = 1;
pub const SCENE: u32 = 2;
pub const EVEN_BREAKS: u32 = 3;
pub const APPLY_CHANGES: u32 = 4;

const LONGEST_REQUEST: usize = 8 << 20;

impl Engine {
    pub fn set_font(&mut self, role: usize, data: Vec<u8>) -> Result<(), String> {
        self.fonts.set(role, data)?;
        self.scenes.clear();
        Ok(())
    }

    /// The answer is `{"ok": …}` or `{"error": "…"}`.
    pub fn call(&mut self, what: u32, request: &[u8]) -> String {
        match self.answer(what, request) {
            Ok(answer) => format!("{{\"ok\":{answer}}}"),
            Err(error) => {
                let mut out = String::from("{\"error\":");
                path::string(&mut out, &error);
                out.push('}');
                out
            }
        }
    }

    fn answer(&mut self, what: u32, request: &[u8]) -> Result<String, String> {
        if request.len() > LONGEST_REQUEST {
            return Err("The request is too long.".into());
        }
        let read = || serde_json::from_slice::<Value>(request).map_err(|error| format!("The request isn't valid JSON: {error}."));
        match what {
            FONT_ROLES => Ok(schema::font_roles()),
            SCHEMA => Ok(schema::schema()),
            SCENE => self.scenes.scene(&mut self.fonts, &read()?),
            EVEN_BREAKS => self.even_breaks(&read()?),
            APPLY_CHANGES => {
                let request = read()?;
                let text = request.get("text").and_then(Value::as_str).ok_or("There is no text to change.")?;
                let changes = request.get("changes").and_then(Value::as_array).ok_or("There is no list of changes.")?;
                let mut out = String::new();
                path::string(&mut out, &edit::apply_changes(text, changes)?);
                Ok(out)
            }
            _ => Err("The engine doesn't know this request.".into()),
        }
    }

    fn even_breaks(&mut self, request: &Value) -> Result<String, String> {
        let panels = request.get("script").and_then(Value::as_array).map(Vec::as_slice);
        let item = item::Item::read(request.get("item").unwrap_or(&Value::Null), panels);
        let count = request.get("lines").and_then(Value::as_u64).and_then(|n| usize::try_from(n).ok()).ok_or("\"lines\" must be a number of lines.")?;
        let breaks = measure::even_breaks(&mut self.fonts, &item, &item.loose_words(), count)?;
        let mut out = String::new();
        path::list(&mut out, &breaks, |out, n| out.push_str(&n.to_string()));
        Ok(out)
    }
}

#[derive(Default)]
struct State {
    engine: Engine,
    /// The last answer. It stays here until the next call, so that JavaScript can read it.
    answer: Vec<u8>,
}

thread_local! {
    static STATE: RefCell<State> = RefCell::default();
}

/// Room for `length` bytes of input. Pass it on to one of the functions below, which frees it.
#[unsafe(no_mangle)]
pub extern "C" fn engine_alloc(length: usize) -> *mut u8 {
    Box::into_raw(vec![0u8; length].into_boxed_slice()).cast()
}

/// Take back the memory from engine_alloc().
///
/// # Safety
/// `data` must come from `engine_alloc(length)` and not be used again.
unsafe fn take(data: *mut u8, length: usize) -> Vec<u8> {
    // SAFETY: the caller promises that this is the box that engine_alloc() gave away.
    unsafe { Box::from_raw(std::ptr::slice_from_raw_parts_mut(data, length)) }.into_vec()
}

/// Use a font for a role. Returns the start of the answer, which is `engine_length()` bytes long.
///
/// # Safety
/// `data` must come from `engine_alloc(length)` and not be used again.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn engine_set_font(role: u32, data: *mut u8, length: usize) -> *const u8 {
    // SAFETY: the same promise as this function's.
    let data = unsafe { take(data, length) };
    respond(|engine| match engine.set_font(role as usize, data) {
        Ok(()) => "{\"ok\":true}".into(),
        Err(error) => format!("{{\"error\":\"{error}\"}}"),
    })
}

/// Answer a request in JSON. Returns the start of the answer, which is `engine_length()` bytes long.
///
/// # Safety
/// `data` must come from `engine_alloc(length)` and not be used again.
#[unsafe(no_mangle)]
pub unsafe extern "C" fn engine_call(what: u32, data: *mut u8, length: usize) -> *const u8 {
    // SAFETY: the same promise as this function's.
    let data = unsafe { take(data, length) };
    respond(|engine| engine.call(what, &data))
}

#[unsafe(no_mangle)]
pub extern "C" fn engine_length() -> usize {
    STATE.with_borrow(|state| state.answer.len())
}

fn respond(answer: impl FnOnce(&mut Engine) -> String) -> *const u8 {
    STATE.with_borrow_mut(|state| {
        state.answer = answer(&mut state.engine).into_bytes();
        state.answer.as_ptr()
    })
}
