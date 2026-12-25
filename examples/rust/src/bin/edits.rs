use fjell_core::{Reader, Store};
use fjell_lib::MemoryStore;
use fjell_lib_sql::SqliteStore;
use fjell_types::{Error, Item, Key, Result, loads};
use rusqlite::Connection;
use serde_json::json;

fn exercise(store: &mut impl Store) -> Result<()> {
    let a = Key::new("account", "A")?.child("entry", 0)?;
    let b = Key::new("account", "B")?.child("entry", 0)?;
    let old = store.get(&a)?.ok_or(Error::Invalid("absent"))?;
    let sibling = store.get(&b)?;
    assert_eq!(old.data()["cents"], 1250);

    // lesson: rs-candidate
    let mut data = old.data().clone();
    data["cents"] = json!(1300);
    data["events"]["updated"]["at"] =
        json!("2026-01-02T00:00:00.000Z");
    let new = Item::new(data)?;
    assert_eq!(old.key(), new.key());
    // end

    // lesson: rs-duplicate
    assert!(matches!(
        store.create(&new),
        Err(Error::Duplicate)
    ));
    assert_eq!(store.get(&a)?.as_ref(), Some(&old));
    // end

    // lesson: rs-stale
    store.replace(&old, &new)?;
    assert!(matches!(
        store.replace(&old, &old),
        Err(Error::Conflict)
    ));
    assert_eq!(store.get(&a)?.as_ref(), Some(&new));
    // end

    // lesson: rs-remove
    assert!(matches!(store.remove(&old), Err(Error::Conflict)));
    store.remove(&new)?;
    assert!(store.get(&a)?.is_none());
    assert_eq!(store.get(&b)?, sibling);
    // end
    Ok(())
}

fn main() -> std::result::Result<(), Box<dyn std::error::Error>>
{
    let rows = loads(include_str!(
        "../../../../fixtures/entries.json"
    ))?;
    // lesson: rs-memory
    let mut memory = MemoryStore::from_items(&rows)?;
    exercise(&mut memory)?;
    println!("memory ok");
    // end

    // lesson: rs-sql
    let mut db = Connection::open_in_memory()?;
    let mut store = SqliteStore(&db);
    store.initialize()?;
    for row in &rows {
        store.create(row)?;
    }
    // end

    // lesson: rs-rollback
    let trial = db.transaction()?;
    exercise(&mut SqliteStore(&trial))?;
    trial.rollback()?;
    for row in &rows {
        let saved = SqliteStore(&db).get(row.key())?;
        assert_eq!(saved.as_ref(), Some(row));
    }
    println!("rollback restored all four records");
    // end

    // lesson: rs-commit
    let change = db.transaction()?;
    exercise(&mut SqliteStore(&change))?;
    change.commit()?;
    let key = Key::new("account", "A")?.child("entry", 0)?;
    assert!(SqliteStore(&db).get(&key)?.is_none());
    // end

    for row in rows.iter().filter(|r| r.key() != &key) {
        assert_eq!(
            SqliteStore(&db).get(row.key())?.as_ref(),
            Some(row)
        );
    }
    println!("commit removed only A/0");
    Ok(())
}
