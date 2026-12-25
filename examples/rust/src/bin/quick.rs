use fjell_schema::{domain, project};
use fjell_store_codec::StoreCodec;
use fjell_types::{Key, loads};
use serde_json::json;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let model = serde_json::from_str(include_str!(
        "../../../../fixtures/ledger.json"
    ))?;
    let raw = loads(include_str!(
        "../../../../fixtures/ledger-items.json"
    ))?;
    // book: quick.rs
    let codec = StoreCodec::new(&model, "travel")?;
    let rows = codec.snapshot(&raw)?;
    let owner = Key::new("account", "acct-7")?
        .child("statement", "2026-11")?;
    let key = owner.child("entry", 0)?;
    let first = rows
        .iter()
        .find(|r| r.key() == &key)
        .ok_or("missing entry zero")?;
    let packet = codec.pack(first)?;
    let item = codec.unpack(&packet.body, Some(&key))?;
    // end
    assert_eq!(item, *first);
    let view =
        project(&domain(&model)?, item.data(), "summary")?;
    let mut total = 0i64;
    for r in &rows {
        if r.key().kt() == "entry"
            && r.key().parent().as_ref() == Some(&owner)
        {
            assert_eq!(r.data()["currency"], "USD");
            total = total
                .checked_add(
                    r.data()["amountMinor"]
                        .as_i64()
                        .ok_or("whole cents only")?,
                )
                .ok_or("total overflow")?;
        }
    }
    assert!(
        codec
            .unpack(
                &packet.body,
                Some(&owner.child("entry", 1)?)
            )
            .is_err()
    );
    assert!(codec.snapshot(&rows[..4]).is_err());
    let result = json!({
      "entry":key.pk(),"rows":rows.len(),
      "currency":view["fields"]["currency"],
      "amountMinor":view["fields"]["amountMinor"],
      "totalMinor":total
    });
    assert_eq!(
        result,
        json!({"entry":0,"rows":5,"currency":"USD","amountMinor":-1250,"totalMinor":-3550})
    );
    match std::env::args().nth(1).as_deref() {
        Some("--emit") => println!("{}", packet.body),
        mode => {
            if mode == Some("--receive") {
                let raw =
                    std::io::read_to_string(std::io::stdin())?;
                assert_eq!(
                    codec.unpack(raw.trim_end(), Some(&key))?,
                    *first
                );
                let other = Key::new("account", "acct-8")?
                    .child("statement", "2026-11")?;
                for wrong in [
                    owner.child("entry", 1)?,
                    other.child("entry", 0)?,
                ] {
                    assert!(
                        codec
                            .unpack(
                                raw.trim_end(),
                                Some(&wrong)
                            )
                            .is_err()
                    );
                }
            }
            println!("{result}");
        }
    }
    Ok(())
}
