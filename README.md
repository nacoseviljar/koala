# A Journey Of A Payment
In the business world, people usually skip the comparisons and just flex their own strengths.

Koala Remit is different. They dropped a straight-up comparison table right in the app:

|          | Koala Remit     | Bank     |
|----------|---------|----------|
| Rate     | 4.2788  | 4.5913   |
| Fee      | 5.99 AUD| 25.00 AUD|
| Received | 8557.60 CNY | 9182.60 CNY |

They won. Winning so much people are begging them to stop. Absolute stomp.

Below the chart it shows:

> Koala Remit estimates you’ll save **0.00 CNY**

The real number is **-625 CNY**.  
They just ran it through `max(0, x)` so the negative got clamped to zero.

---

## Another spot: "Arrivees in as little as one hour."

That's like me saying "Earthing can solve a 3×3 Rubik's Cube in 3 seconds" — does that mean some random guy one the street can do it too?

In reality, a 200 UAD transfer from userID=215361, created at 4:16 PM on Dec 7, still shows status "Disbursing" as of today.

Money flies out like lighning, crawls back in like a snail.

On June 30, 2026, an email arrived with the subject:

**"Remittance Order Confirmation — Additional Proof of Funds Required"**

The body asked:

> "Due to compliance requirements, we need to understand the reason for your recent frequent remittances back to China."

Meanwhile Koala Remit’s ad copy is:  
**"Global Chinese choose Koala Remit to send money home."**

Asking users why they’re sending money home is like a restaurant asking customers:  
"Why do you keep coming here to eat?"

This is money-laundering risk control with the same precision as those hidden camera detectors in hotel rooms.

Koala Remit claims to be "the choice of tens of millions of Chinese worldwide."  
Yet user IDs start from **161436** — that’s an internal test account whose showName is "TEST" / Ceisi Ci, sonSubjectId=3, account age 1858 days.  
New users still haven’t broken 300k.

Reminds me of that old story where Party membership cards started numbering from 501 just to make people think "there are so many of us."

---

## One week’s actual numbers

```
Total Account: 863
Total orders processed: 2,890
Actual total expenditure (AUD): 53,953,181.34
Total principal remitted: 53,855,053.75 AUD
Total amount received by payees: 38,765,133.46 CNY
```

### Top 10 Highest Amounts

| Rank | Amount (AUD)   | Order No.                | Account |
|------|----------------|--------------------------|---------|
| 1    | 1,000,800.00   | O1547246687569973248     | 227719  |
| 2    | 1,000,800.00   | O1580926770071343104     | 235596  |
| 3    | 1,000,000.00   | O1545035030445821952     | 227719  |
| 4    | 1,000,000.00   | O1580888012005445632     | 235596  |
| 5    | 600,000.00     | O1578335979457089536     | 221654  |
| 6    | 550,000.00     | O1455118150721998848     | 197726  |
| 7    | 500,800.00     | O1465322821021470720     | 180433  |
| 8    | 500,800.00     | O1400476578948976640     | 180433  |
| 9    | 500,800.00     | O1398252372903464960     | 180433  |
| 10   | 500,800.00     | O1395741542366449664     | 180433  |

### Top 10 Lowest Amounts

| Rank | Amount (AUD) | Order No.                | Account |
|------|--------------|--------------------------|---------|
| 1    | 100.00       | O1527406756832088064     | 225806  |
| 2    | 100.00       | O1583289583515340800     | 236779  |
| 3    | 100.00       | O1193128385275105280     | 172640  |
| 4    | 100.00       | O1418292984209870848     | 201238  |
| 5    | 100.00       | O1428765579166224384     | 201238  |
| 6    | 100.00       | O1428746370776436736     | 201238  |
| 7    | 100.00       | O1398341479579127808     | 186364  |
| 8    | 100.00       | O1437214531674836992     | 203812  |
| 9    | 100.00       | O1407090125254561792     | 203812  |
| 10   | 100.00       | O1395516068960800768     | 175162  |

38.77 million / 53.85 million = exchange rate of **0.72**.

From this it’s clear:  

> the three words **"Disbursing"** are this company’s most profitable product.

---

As for what those two scripts actually do:

They let you switch accounts on the Android Koala Remit App **without manual logging in**.

Flow:
1. Grab the token from args or a file  
2. Check if it’s still alive  
3. Launch the App  
4. Inject JS via Frida  
5. Cold restart the App
