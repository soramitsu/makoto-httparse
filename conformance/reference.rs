//! Parse a response or a bare chunk size with the Iroha lockfile's Rust httparse version.
use std::io::{self, Read};

use httparse::Status;

fn response(input: &[u8]) -> Option<String> {
    let mut headers = [httparse::EMPTY_HEADER; 128];
    let mut response = httparse::Response::new(&mut headers);
    let Status::Complete(used) = response.parse(input).ok()? else {
        return None;
    };
    let mut content_length = 0;
    let mut chunked = false;
    let mut media = 0..0;
    for header in response.headers.iter() {
        if header.name.eq_ignore_ascii_case("Content-Length") {
            content_length = std::str::from_utf8(header.value)
                .ok()?
                .parse::<u64>()
                .ok()?;
        } else if header.name.eq_ignore_ascii_case("Transfer-Encoding") {
            chunked = header.value.eq_ignore_ascii_case(b"chunked");
        } else if header.name.eq_ignore_ascii_case("Content-Type") {
            let offset = header.value.as_ptr() as usize - input.as_ptr() as usize;
            media = offset..offset + header.value.len();
        }
    }
    Some(format!(
        "{} {used} {chunked} {content_length} {} {}",
        response.code?, media.start, media.end
    ))
}

fn main() {
    let mut input = Vec::new();
    io::stdin().read_to_end(&mut input).unwrap();
    let (mode, bytes) = input.split_first().unwrap();
    let result = if *mode == b'C' {
        match httparse::parse_chunk_size(&[bytes, b"\r\n"].concat()) {
            Ok(Status::Complete((_, size))) => Some(size.to_string()),
            _ => None,
        }
    } else {
        response(bytes)
    };
    println!("{}", result.as_deref().unwrap_or("none"));
}
