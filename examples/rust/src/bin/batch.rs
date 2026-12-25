//! Compare independent grant checks on the same ordered input.
use fjell_core::Reader;
use fjell_lib::MemoryStore;
use fjell_types::{Error, Item, Key, Result, loads};
use serde_json::json;

type Query = (String, i64);

fn amount(
    store: &mut impl Reader,
    key: &Key,
) -> Result<Option<i64>> {
    let Some(row) = store.get(key)? else {
        return Ok(None);
    };
    let cents = row.data()["cents"]
        .as_i64()
        .ok_or(Error::Invalid("cents"))?;
    Ok(Some(cents))
}

// lesson: rs-batch
fn batch(
    grant: &str,
    queries: &[Query],
    mut read: impl FnMut(&Key) -> Result<Option<i64>>,
) -> Result<Vec<Option<i64>>> {
    let mut out = Vec::new();
    for (owner, n) in queries {
        if owner != grant {
            out.push(None);
            continue;
        }
        let key = Key::new("account", owner.as_str())?
            .child("entry", *n)?;
        out.push(read(&key)?);
    }
    Ok(out)
}
// end

fn requests(s: &str) -> Result<Vec<Query>> {
    let values: Vec<Query> = serde_json::from_str(s)
        .map_err(|_| Error::Invalid("queries"))?;
    if values.iter().any(|(a, n)| {
        a.is_empty() || !(0..=9_007_199_254_740_991).contains(n)
    }) {
        return Err(Error::Invalid("query"));
    }
    Ok(values)
}

fn main() -> Result<()> {
    let input = requests(include_str!(
        "../../../../fixtures/batch.json"
    ))?;
    let rows = loads(include_str!(
        "../../../../fixtures/entries.json"
    ))?;
    let mut store = MemoryStore::from_items(&rows)?;
    let owner = Key::new("account", "A")?;
    let first = owner.child("entry", 0)?;
    let absent = owner.child("entry", 1)?;
    // lesson: rs-spy
    let mut calls = Vec::new();
    let a = batch("A", &input, |key| {
        calls.push(key.clone());
        amount(&mut store, key)
    })?;
    assert_eq!(a, [Some(1250), None, None, Some(1250)]);
    assert_eq!(calls, [first.clone(), absent, first.clone()]);
    // end
    calls.clear();
    let b = batch("B", &input, |key| {
        calls.push(key.clone());
        amount(&mut store, key)
    })?;
    assert_eq!(b, [None, Some(900), None, None]);
    assert_eq!(
        calls,
        [Key::new("account", "B")?.child("entry", 0)?]
    );
    let mut copy = rows.clone();
    let target = copy
        .iter_mut()
        .find(|r| r.key() == &first)
        .ok_or(Error::Invalid("fixture"))?;
    let mut edited = target.data().clone();
    edited["cents"] = json!(0);
    *target = Item::new(edited)?;
    let mut changed = MemoryStore::from_items(&copy)?;
    let zero = batch("A", &input, |k| amount(&mut changed, k))?;
    assert_eq!(zero, [Some(0), None, None, Some(0)]);
    assert_eq!(amount(&mut store, &first)?, Some(1250));
    assert!(batch("A", &[], |_| unreachable!())?.is_empty());
    println!("{}", json!({"A":a,"B":b,"zero":zero}));
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn invalid_ids_and_failed_reads_are_errors() {
        for invalid in [
            "false",
            "null",
            "\"0\"",
            "-1",
            "0.25",
            "9007199254740992",
        ] {
            assert!(
                requests(&format!(r#"[["A",{invalid}]]"#))
                    .is_err()
            );
        }
        let result = batch("A", &[("A".into(), 0)], |_| {
            Err(Error::Invalid("read"))
        });
        assert!(matches!(result, Err(Error::Invalid("read"))));
    }
    #[test]
    fn denied_requests_do_not_reach_the_reader() -> Result<()> {
        assert_eq!(
            batch("A", &[("B".into(), 0)], |_| unreachable!())?,
            [None]
        );
        Ok(())
    }

    #[test]
    fn bounds_and_bad_amounts() -> Result<()> {
        assert!(
            requests(r#"[["A",0],["B",9007199254740991]]"#)
                .is_ok()
        );
        let rows = loads(include_str!(
            "../../../../fixtures/entries.json"
        ))?;
        let key =
            Key::new("account", "A")?.child("entry", 0)?;
        let mut memory = MemoryStore::from_items(&rows)?;
        let old = memory.get(&key)?.ok_or(Error::Conflict)?;
        let bad = old.with_field("cents", json!("0"))?;
        let mut edited = MemoryStore::from_items(&[bad])?;
        assert!(matches!(
            amount(&mut edited, &key),
            Err(Error::Invalid("cents"))
        ));
        Ok(())
    }

    #[test]
    fn stops_at_failure() -> Result<()> {
        // lesson: rs-short
        let inputs =
            requests(r#"[["A",0],["B",0],["A",1],["A",2]]"#)?;
        let mut calls = Vec::new();
        let result = batch("A", &inputs, |k| {
            calls.push(k.clone());
            if calls.len() == 2 {
                return Err(Error::Invalid("interrupted"));
            }
            Ok(Some(0))
        });
        // end
        let a = Key::new("account", "A")?;
        // lesson: rs-check
        assert!(matches!(
            result,
            Err(Error::Invalid("interrupted"))
        ));
        assert_eq!(
            calls,
            [a.child("entry", 0)?, a.child("entry", 1)?,]
        );
        // end
        Ok(())
    }
}
