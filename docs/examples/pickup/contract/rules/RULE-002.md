---
id: "RULE-002"
title: "Stop buyer cancellation when packing starts"
type: "rule"
decision: "approved"
delivery: "implemented"
related: ["[[RULE-001]]", "[[Q-001]]"]
---

# Buyer cancellation

Decision: approved — the shop owner changed the cutoff to prevent wasted packing.
Delivery: implemented — see `pickup.py`. Run `test_pickup.py` for the current revision.

For store pickup, buyers may cancel only while the order is placed. Starting packing closes the window. This replaces [[RULE-001]]. Staff exceptions remain outside this decision. See [[Q-001]].

## Acceptance examples

- The buyer cancels a placed order. The shop accepts the request.
- Packing starts before the buyer requests cancellation. The shop declines, even if pickup is hours away.
- Ready, collected and cancelled orders cannot be cancelled by the buyer.
