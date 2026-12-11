# Assumptions

- For SF2001 and SF1007, the first delivery attempt plus three retries is the maximum: SF2001 has four logged failed attempts and has exhausted its retries, so escalate to support; SF1007 has three failed attempts, so retry tomorrow.
- For SF2001 and SF1007, CUSTOMER_UNREACHABLE and ADDRESS_ISSUE are retryable until that limit is reached.
- For SF1017, use the latest failed attempt to decide the current reason: its latest DAMAGED outcome goes to support despite its earlier REFUSED outcomes.
- For SF1005 and SF1010, REFUSED goes back to the seller.
- For SF1027 and SF2005, DAMAGED goes to support.
- For SF2006, the unrecognized LOST_IN_TRANSIT outcome goes to support.
- For SF2004, trim surrounding whitespace and ignore case so ` customer unreachable` is treated as CUSTOMER_UNREACHABLE.
- For SF1001, identical rows at the same timestamp are one attempt, not two.
- For SF2002, any DELIVERED record means the shipment is complete even though a later CUSTOMER_UNREACHABLE record exists; SF1022 is also complete because it has a DELIVERED record after its failed attempts.
- For SF1007 and SF1017, show the shipment under the hub from its latest attempt (BLR-WHFD), not every hub in its history.
- For SF2005, include the shipment under an `Unknown hub` filter option because its hub is blank.
