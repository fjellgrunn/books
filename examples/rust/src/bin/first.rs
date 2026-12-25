use fjell_core::Reader;
use fjell_lib::MemoryStore;
use fjell_types::{Key, Result, loads};

// lesson: rs-key
fn entry(account: &str, number: i64) -> Result<Key> {
    Key::new("account", account)?.child("entry", number)
}
// end

// lesson: rs-find
fn show(store: &mut impl Reader, key: &Key) -> Result<()> {
    match store.get(key)? {
        Some(row) => println!("{}", row.data()["cents"]),
        None => println!("missing"),
    }
    Ok(())
}
// end

fn main() -> Result<()> {
    // lesson: rs-load
    let rows = loads(include_str!(
        "../../../../fixtures/entries.json"
    ))?;
    let mut store = MemoryStore::from_items(&rows)?;
    // end

    // lesson: rs-read
    show(&mut store, &entry("A", 0)?)?;
    show(&mut store, &entry("B", 0)?)?;
    show(&mut store, &entry("A", 1)?)?;
    // end
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn a_and_b_have_different_keys() -> Result<()> {
        let a = entry("A", 0)?;
        let b = entry("B", 0)?;
        assert_ne!(a, b);
        assert_ne!(
            a,
            Key::new("account", "A")?.child("entry", "0")?
        );
        assert_eq!(a.parent(), Some(Key::new("account", "A")?));
        Ok(())
    }
}
