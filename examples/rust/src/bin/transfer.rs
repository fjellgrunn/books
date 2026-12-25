//! Verify one transfer into SQLite, including a writer changing the source.
use fjell_core::{Reader, Store, copy_verified};
use fjell_lib::MemoryStore;
use fjell_lib_sql::SqliteStore;
use fjell_types::{Error, Item, Key, Result, loads};
use rusqlite::Connection;
use serde_json::json;

// lesson: rs-drift
struct Changing {
    first: Item,
    later: Item,
    reads: usize,
}
impl Reader for Changing {
    fn get(&mut self, key: &Key) -> Result<Option<Item>> {
        assert_eq!(self.first.key(), key);
        self.reads += 1;
        let row = match self.reads {
            1 => &self.first,
            _ => &self.later,
        };
        Ok(Some(row.clone()))
    }
}
// end

fn main() -> std::result::Result<(), Box<dyn std::error::Error>>
{
    let rows = loads(include_str!(
        "../../../../fixtures/entries.json"
    ))?;
    let mut source = MemoryStore::from_items(&rows)?;
    let owner = Key::new("account", "A")?;
    let key = owner.child("entry", 0)?;
    let other = Key::new("account", "B")?.child("entry", 0)?;
    let before = source.get(&key)?.ok_or("entry missing")?;
    let changed = before.with_field("cents", json!(1300))?;
    let mut unstable = Changing {
        first: before.clone(),
        later: changed.clone(),
        reads: 0,
    };
    let mut db = Connection::open_in_memory()?;
    SqliteStore(&db).initialize()?;

    // lesson: rs-unwind
    let trial = db.transaction()?;
    let mut staged = SqliteStore(&trial);
    let result =
        copy_verified(&mut unstable, &mut staged, &key);
    assert!(matches!(result, Err(Error::Conflict)));
    assert_eq!(staged.get(&key)?.as_ref(), Some(&before));
    trial.rollback()?;
    assert_eq!(SqliteStore(&db).get(&key)?, None);
    // end
    assert_eq!(unstable.reads, 2);
    assert_eq!(SqliteStore(&db).get(&owner)?, None);

    let tx = db.transaction()?;
    let mut target = SqliteStore(&tx);
    // lesson: rs-transfer
    for id in [&owner, &key] {
        assert!(copy_verified(&mut source, &mut target, id)?);
        assert!(!copy_verified(&mut source, &mut target, id)?);
    }
    tx.commit()?;
    let mut saved = SqliteStore(&db);
    assert_eq!(saved.get(&key)?, source.get(&key)?);
    assert_eq!(saved.get(&other)?, None);
    // end

    source.replace(&before, &changed)?;
    assert!(matches!(
        copy_verified(&mut source, &mut saved, &key),
        Err(Error::Conflict)
    ));
    assert_eq!(saved.get(&key)?, Some(before));
    assert_eq!(source.get(&key)?, Some(changed));
    println!(
        "Drift rolled back, retry matched, divergence refused"
    );
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn divergent_values_survive() {
        main().expect("transfer checks failed");
    }

    #[test]
    fn missing_source_is_a_conflict() -> Result<()> {
        let mut source = MemoryStore::from_items(&[])?;
        let mut target = MemoryStore::from_items(&[])?;
        let key = Key::new("account", "X")?;
        assert!(matches!(
            copy_verified(&mut source, &mut target, &key),
            Err(Error::Conflict)
        ));
        assert_eq!(target.get(&key)?, None);
        Ok(())
    }
}
