# The Ledger That Vanished: CTF Writeup

| Platform | Category | Difficulty | Points |
|---|---|---|---|
| CyberHx | OSINT | Easy | 100 |

## The challenge

A fictional ledger clerk, "R.K.", leaves clues about the real 1992 Indian securities scam. Five public facts give five lowercase tokens, which form the flag:

```
CyberHx{T1_T2_T3_T4_T5}
```

Background: Harshad Mehta was the stockbroker at the centre of the scam.

![Background on Harshad Mehta](images/00-background.jpeg)

## T1: The Whistle

**Goal:** surname of the journalist who broke the story in April 1992.

**Search query:**
```
"Harshad Mehta scam" "April 1992" journalist
```

The results name Sucheta Dalal, who wrote about Mehta's dealings in The Times of India.

![Search result naming Sucheta Dalal](images/01-t1-journalist.jpeg)

**Token:** `dalal`

## T2: The Paper

**Goal:** two-letter abbreviation of the slip used in "ready forward" deals.

**Search queries:**
```
"ready forward deals" "receipt" harshad mehta
securities scam inter bank receipt abbreviation 1992
```

The first search points to fake bank receipts. The second gives the abbreviation, BR.

![Fake bank receipts in ready forward deals](images/02-t2-ready-forward.jpeg)
![Bank receipts abbreviated as BR](images/03-t2-abbreviation.jpeg)

**Token:** `br`

## T3: The Record

**Goal:** surname of the chairman of the Joint Parliamentary Committee, confirmed from its 1993 report.

**Query tried:**
```
site:eparlib.sansad.in "Banking Transactions" "Joint Committee" 1993
```

The exact-phrase query returned no results, and I could not open the report PDF. I took this answer from an AI assistant, which said the committee was chaired by Shri Ram Niwas Mirdha.

![AI answer for T3 (not a primary source)](images/04-t3-ai-answer.jpeg)

> **Limitation:** the screenshot above is AI output, not the report. The challenge asks for the title page of the genuine PDF, and I have not obtained it.

A [Lok Sabha debate record](https://eparlib.sansad.in/bitstream/123456789/823971/1/10_VIII_29-12-1993_p324_p416_PII.pdf) from 29 December 1993 also refers to Mirdha in connection with chairing the committee. It supports the answer but is not the report itself.

**Token:** `mirdha`

## T4: The Chair

**Goal:** surname of the Reserve Bank of India Governor from 1990 to 1992.

**Search query:**
```
Who sat in the Reserve Bank of India Governor's chair on Mint Road while the bull ran (1990–1992)?
```

The result shows S. Venkitaramanan, the 18th Governor.

![RBI Governor search result](images/05-t4-governor.jpeg)

**Token:** `venkitaramanan`

## T5: The Verdict

**Goal:** surname of the dissenting judge in the Supreme Court ruling of 14 January 2003.

**Search query:**
```
Harshad Mehta case 2003 dissenting judgment judge acquitted
```

Rediff reports a 2:1 ruling: Justice M. B. Shah would have acquitted the accused, while Justices B. N. Agrawal and Arijit Pasayat upheld the convictions.

![Rediff report on the verdict](images/06-t5-verdict.jpeg)

Further reading: [judgment text, Ram Narain Popli v. CBI](https://www.caseon.in/uploads/cases/pdf/ram-narain-popli-vs-central-bureau-of-investigation.pdf)

**Token:** `shah`

## Flag

```
CyberHx{dalal_br_mirdha_venkitaramanan_shah}
```

## Lessons learned

- Exact-phrase searches can be too narrow; try removing quotes or changing the wording.
- An AI answer is a lead, not proof. Confirm it against the primary document.
- AI assistants were used for guidance while solving this challenge.
