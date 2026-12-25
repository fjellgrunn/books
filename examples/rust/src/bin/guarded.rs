use fjell_core::{Collection, Reader, Store};
use fjell_lib::MemoryStore;
use fjell_lib_sql::SqliteStore;
use fjell_store_codec::StoreCodec;
use fjell_types::{Error, Item, Key, Result, loads};
use rusqlite::Connection;
use serde_json::json;

fn season(team: &str) -> Result<Key> {
    // book: season
    Key::new("team", team)?.child("season", "2026")
    // end
}

fn corrected(before: &Item, shirt: i64) -> Result<Item> {
    // book: corrected
    let mut next = before.data().clone();
    next["shirt"] = json!(shirt);
    next["events"]["updated"]["at"] =
        json!("2026-06-20T10:00:00.000Z");
    Item::new(next)
    // end
}

// book: generic
fn exercise<S: Collection>(
    store: &mut S,
    codec: &StoreCodec,
) -> Result<()> {
    let home = season("harbor")?;
    let away = season("summit")?;
    let a = home.child("registration", 0)?;
    let b = away.child("registration", 0)?;
    assert_ne!(a, b);
    // end
    let rows =
        store.children("registration", Some(&home), 4, 0)?;
    assert_eq!(rows.len(), 4);
    assert!(
        rows.iter()
            .all(|r| r.key().parent().as_ref() == Some(&home))
    );
    // book: observe
    let before = store.get(&a)?.ok_or(Error::Conflict)?;
    let other = store.get(&b)?.ok_or(Error::Conflict)?;
    assert_eq!(before.data()["shirt"], 7);
    assert_eq!(other.data()["shirt"], 7);
    assert_ne!(
        before.reference("player")?,
        other.reference("player")?
    );
    // end
    // book: duplicate
    assert!(matches!(
        store.create(&corrected(&before, 99)?),
        Err(Error::Duplicate)
    ));
    assert_eq!(store.get(&a)?.as_ref(), Some(&before));
    // end
    // book: compete
    let first = corrected(&before, 17)?;
    let late = corrected(&before, 19)?;
    codec.pack(&first)?;
    codec.pack(&late)?;
    store.replace(&before, &first)?;
    assert!(matches!(
        store.replace(&before, &late),
        Err(Error::Conflict)
    ));
    // end
    // book: unchanged
    assert_eq!(store.get(&a)?, Some(first));
    assert_eq!(store.get(&b)?, Some(other));
    let game = Key::new("match", "m42")?;
    let worn = game.child("appearance", 0)?;
    let row = store.get(&worn)?.ok_or(Error::Conflict)?;
    assert_eq!(row.data()["shirt"], 7);
    assert_eq!(row.reference("registration")?, Some(a));
    // end
    Ok(())
}

fn practice_rows() -> std::result::Result<
    (StoreCodec, Vec<Item>),
    Box<dyn std::error::Error>,
> {
    let model = serde_json::from_str(include_str!(
        "../../../../fixtures/cup.json"
    ))?;
    let codec = StoreCodec::new(&model, "practice")?;
    let raw = loads(include_str!(
        "../../../../fixtures/cup-items.json"
    ))?;
    let rows = codec.snapshot(&raw)?;
    Ok((codec, rows))
}

fn main() -> std::result::Result<(), Box<dyn std::error::Error>>
{
    let (codec, rows) = practice_rows()?;
    // book: memory
    let mut practice = MemoryStore::from_items(&rows)?;
    exercise(&mut practice, &codec)?;
    // end
    // book: sqlite
    let mut db = Connection::open_in_memory()?;
    SqliteStore(&db).initialize()?;
    let seed = db.transaction()?;
    for row in &rows {
        SqliteStore(&seed).create(row)?;
    }
    seed.commit()?;
    // end
    // book: rollback
    let trial = db.transaction()?;
    exercise(&mut SqliteStore(&trial), &codec)?;
    trial.rollback()?;
    let key = season("harbor")?.child("registration", 0)?;
    let original = SqliteStore(&db).get(&key)?;
    assert_eq!(original.ok_or("missing")?.data()["shirt"], 7);
    // end
    // book: commit
    let actual = db.transaction()?;
    exercise(&mut SqliteStore(&actual), &codec)?;
    actual.commit()?;
    let saved = SqliteStore(&db).get(&key)?.ok_or("missing")?;
    assert_eq!(saved.data()["shirt"], 17);
    // end
    assert!(codec.pack(&corrected(&saved, 100)?).is_err());
    println!(
        "Harbor 17 | Summit 7 | match 7 | stale edit refused"
    );
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::{Arc, Barrier};
    use std::thread;
    use std::time::Duration;

    #[test]
    fn two_connections_one_winner() {
        let dir = tempfile::tempdir().unwrap();
        let file = dir.path().join("practice.sqlite");
        let (codec, rows) = practice_rows().unwrap();
        let key = season("harbor")
            .unwrap()
            .child("registration", 0)
            .unwrap();
        {
            let db = Connection::open(&file).unwrap();
            let mut store = SqliteStore(&db);
            store.initialize().unwrap();
            for item in &rows {
                store.create(item).unwrap();
            }
        }
        // Read both forms before releasing either writer.
        let prepare = |number| {
            let db = Connection::open(&file).unwrap();
            db.busy_timeout(Duration::from_secs(10)).unwrap();
            let old =
                SqliteStore(&db).get(&key).unwrap().unwrap();
            let next = corrected(&old, number).unwrap();
            codec.pack(&next).unwrap();
            (db, old, next)
        };
        let forms = [prepare(17), prepare(19)];
        let gate = Arc::new(Barrier::new(2));
        let workers = forms.map(|(db, old, next)| {
            let gate = gate.clone();
            thread::spawn(move || {
                // book: racing
                gate.wait();
                match SqliteStore(&db).replace(&old, &next) {
                    Ok(()) => Some(next),
                    Err(Error::Conflict) => None,
                    Err(e) => panic!("{e}"),
                }
                // end
            })
        });
        let mut winners = workers
            .into_iter()
            .filter_map(|w| w.join().unwrap());
        let winner = winners.next().expect("both writes lost");
        assert!(winners.next().is_none());
        // Reopen the file after both threads and clients exit.
        let db = Connection::open(&file).unwrap();
        let mut store = SqliteStore(&db);
        for old in &rows {
            let want =
                if old.key() == &key { &winner } else { old };
            assert_eq!(
                store.get(old.key()).unwrap().as_ref(),
                Some(want)
            );
        }
    }
}
