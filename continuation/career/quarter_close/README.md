# Quarter close · Private research office rehearsal

[Open the offline rehearsal](index.html) in a browser with JavaScript enabled. The single HTML file contains the four fictional reports. No server, sign-in or workbook is needed.

1. Check the period end and the day records arrived. Read the project balances and new records. On a narrow screen expand **Keep account figures beside the form**.
2. Enter the four totals in whole dollars. Calculate headroom yourself or copy the subtotal from your entries. Choose how to handle the $2,500 request and check your recommendation.
3. Review the feedback, retry and test another request amount. Compare the exact headroom with one dollar above it. A project discrepancy can prevent referral at every price.
4. Advance through four reports and defend your first decisions. Tab moves between controls. Use arrow keys for the recommendation, Space to select and Enter to activate buttons. Restart asks before clearing the session. Reloading or leaving also clears it.

The page keeps answers in memory only. Enter fictional dollar amounts. There are no uploads or network requests. The progressive reveal is a practice aid. For a first attempt without embedded answers, use the [original learner packet](../research_office/results/Practice.zip). Nothing here authorizes spending, assigns a role or records a real meeting.

## Evidence and checks

[Source accounts](../research_office/results/accounts.csv) · [Decision records](../research_office/results/decisions.csv) · [Transmission log](../research_office/results/feed.csv) · [Worked key](../research_office/key.md)

The [builder](build.py) checks the source digests, controller statements, effective and received days, repeated records and unresolved estimates. It recalculates the account totals before creating the page. The browser checks the arithmetic again. The [independent tests](test_rehearsal.py) reconstruct the reports from the archived raw exercise and verify failure cases, offline safeguards and byte reproduction.

Run from this folder with Python 3.10 or newer and an unused output name.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B build.py fresh.html
cmp index.html fresh.html
shasum -a 256 -c proof.sha256
```

[Recorded checks](checks.txt) cover desktop and emulated phone widths in Chrome. The optional [browser test](browser.cjs) runs with Node, Playwright and an installed Chrome binary. Run `node browser.cjs` with Chrome in the default macOS location or set CHROME_PATH. The test uses a temporary browser profile and offline pages. Checks do not certify screen reader behavior, every browser or physical device accessibility. Human review remains open.
