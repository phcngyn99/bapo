# Corner Shop pickup

This fictional project shows how one decision changes across sessions. The notes are a snapshot after the change. All approvals here belong to the example.

## 1. Discover the current behavior

> bapo discover. Buyers cancel store pickup orders in our app. Check which orders qualify.

The agent finds that the app allows cancellation during packing. It reports this as an observation. The shop owner confirms that buyers can cancel placed and packing orders until the order is ready. The agent records [RULE-001](contract/rules/RULE-001.md).

## 2. Change one decision

> bapo update. We waste packaging when a buyer cancels during packing. Stop those cancellations earlier.

**Should buyers lose the option to cancel as soon as packing starts?**

| Step | Actor | Action | State |
|---|---|---|---|
| 1 | Buyer | Places an order | Placed |
| 2 | Staff | Begins packing | Packing |
| 3 | Buyer | Requests cancellation | Packing |

The old rule allows this request. The proposed cutoff prevents wasted packaging but gives buyers less time to cancel.

> Yes. Buyers can cancel only while the order is placed. We will discuss staff overrides later.

The agent records [RULE-002](contract/rules/RULE-002.md), links the superseded rule and opens [Q-001](contract/questions/Q-001.md). The old tests no longer establish delivery.

## 3. Authorize implementation separately

> Implement RULE-002 for buyers and test the packing boundary. Leave staff permissions unchanged.

Compare [the function](pickup.py) with [the tests](test_pickup.py). From the BAPO checkout, run the example with Python 3.

```bash
python3 -m unittest discover -s docs/examples/pickup -v
```

## 4. Try a fresh session

Run these commands from the BAPO checkout in a POSIX shell. The copy replaces only the newly provisioned sample notes in a temporary directory. Keep the shell open to use the printed path.

```bash
demo=$(mktemp -d) &&
python3 scripts/bapo.py new "$demo" &&
cp -R docs/examples/pickup/contract/. "$demo/contract/" &&
cp docs/examples/pickup/*.py "$demo/" &&
python3 "$demo/contract/scripts/validate.py" &&
printf 'Open this project in a fresh agent: %s\n' "$demo"
```

> bapo ask. Can a buyer cancel while staff pack an order?

Expect a read-only answer citing the approved RULE-002. The answer is no.

> bapo resume

The agent should read [Home.md](contract/Home.md) and ask about staff authority in Q-001. Repeating the buyer question or assuming staff permission would be a regression.
