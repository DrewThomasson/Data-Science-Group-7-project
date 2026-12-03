# Group 7 slides: speaker notes
Exported from the group deck. Slide numbers follow the presentation order.

## 1. Debt collection complaints:student loans vs. credit cards

[Speaker: Drew] Introduce the group. We used the CFPB Consumer Complaint Database and compared two kinds of debt collection complaints: federal student loan debt and credit card debt. About 30 seconds.

## 2. What we set out to answer

[Speaker: Drew] Our main question comes from the project example: which issues come up most, and how do company responses differ? We split it into three. The third came from a surprise in the data. Why it matters, in our words: if you’re picking a lender or a card, this shows which companies people complain about and which ones don’t answer on time. For a company, it’s feedback, if they care to use it. One thing to set up now: a complaint database sounds like great data, but every complaint is the consumer’s own account, nobody checks it, and we never see how it actually ended. We come back to that at the end.

## 3. Dataset overview

[Speaker: Munim] Each row in both files is one complaint someone filed with the CFPB. We have 730 student loan complaints and almost 36,000 credit card complaints, so the credit card file is about 49 times bigger. (Optional joke: we were very happy to get the small one.) Because the sizes are so different, adding them together would mostly describe credit cards, so every comparison we show is a percentage within each debt type, with the count next to it.

## 4. What each complaint records

[Speaker: Munim] Both files have these 15 columns in the same order. Product is “Debt collection” in every row and Sub-product is just the file’s debt type, so neither tells us anything inside one file. Most complaints go to the company the same day they’re received (82% of student loan, 92% of credit card), but some wait months. Tags mark consumers who are servicemembers or older Americans; about 90% say “None.” Company public response is optional and mostly “None”: it’s a public statement, and a company can still answer the consumer privately. If asked: there are 25 sub-issues in the student file and 29 in the credit card file.

## 5. What a downloaded copy looked like in Excel

[Speaker: Zarek] This is one of our downloaded copies open in Excel. Every other row is empty. Sami saw the same thing in his student loan copy; other copies, including the ones in our GitHub repo, don’t have it, so it may come from how the file was downloaded or opened. The empty rows hold no complaint, so dropping them loses nothing. Second thing: look at the Tags column. It says “None” for most rows. When pandas loads the file, it reads the text “None” as a missing value, so a missing-value count says Tags is about 88% missing, when really it means “no tag.” That’s why we had to decide what a blank means before counting anything.

## 6. Cleaning choices that affect the results

[Speaker: Zarek] This follows Zarek’s cleaning notebook. We didn’t delete records just because they had a blank. Most companies don’t give a public response, so if we had counted “None” as missing and dropped those rows, we’d have lost almost the whole credit card file. Instead we labeled it “no public response.” The only rows we removed were the empty ones from the last slide, which held no complaints. Late means the Timely response column says No.

## 7. The most common answer in each column

[Speaker: Munim] For each column, this is the answer that shows up most, and what share of that file it is. Read across a row to compare the two debt types. Nearly everything matches: debt not owed, filed on the web, closed with an explanation, and “closed with explanation” is within 0.2 points. Identity theft and “debt is not yours” are close cousins: if someone stole your identity, the debt isn’t yours. The last row doesn’t match: about 1 in 4 student loan complaints wasn’t answered on time, against about 1 in 70 for credit cards. That’s where we’re going.

## 8. Share of complaints answered late

[Speaker: Drew] This is the last row of the table we just saw, pulled out. “Late” means the Timely response column says No. About 1 in 4 student loan complaints was answered late, against about 1 in 70 for credit cards. Same kind of complaints, very different response times. Our third question is what causes that, and we come back to it after the cleaning and the issues.

## 9. Share answered late, by issue

[Speaker: Sami] We took each issue and asked: of the complaints with this issue, what share weren’t answered on time? Left is student loans, right is credit cards. For example, of the student loan “debt not owed” complaints, 25% were late; for credit cards it’s 1.3%. Every student loan issue is between about 17% and 27%, and every credit card issue is between 1% and 2%. So the gap isn’t caused by what people complained about. The small student loan issues have very few complaints, like 3 of 11, so their order doesn’t mean much.

## 10. Location, channel and company size mean nothing

[Speaker: Sami] We checked three more ideas. Location: the ZIP code is the consumer’s, and the late complaints are spread across 130 ZIP codes in 37 states, with no regional pattern (a chi-square test gave p = 0.78). Channel: almost everything comes in through the web, so channel can’t explain it, and the web complaints alone show the same gap. Company size: companies with more complaints aren’t more likely to be late. For credit cards the correlation is −0.06, and for the 97 student loan companies it’s 0.06 (p = 0.53), both basically zero. The biggest student loan company, Nelnet, had 114 complaints and was never late; the second biggest, the generic Federal Student Aid label, was late on all 108. So size doesn’t predict it, but the label does. So the gap isn’t the issue, the delay, the location, the channel or the size. That leaves the company, which is the next slide.

## 11. Two company names explain most of the gap

[Speaker: Drew] This is the answer to our third question. Top bars: everything. Bottom bars: the same files without two company names. The student loan late rate drops from 23.4% to 3.2%, and credit cards barely move. The first name, “Servicer under contract with Federal Student Aid,” is a generic label, not a real company name, and every single one of its 108 complaints was late. MOHELA is a federal student loan servicer. Together they account for 153 of the 171 late student loan responses, 89%. We can see where the late responses are, but the data doesn’t tell us why they were late.

## 12. What this data can’t tell us

[Speaker: Munim] A complaint database sounds like great data, but a lot of what we’d want to know isn’t in it. Every complaint is the consumer’s own story, and nobody checks it. It only includes people who chose to complain, so it’s already biased toward bad experiences. We never see how a complaint actually ended: we see “closed with explanation,” but not the explanation. And our main finding sits under a label that doesn’t name a real company, so we can’t say who was late or why. If asked: the file has no company size, so complaint counts can’t rank companies.

## 13. “Debt not owed” leads both files

[Speaker: Sami] Each bar is the share of that file’s complaints with that issue: blue for student loans, teal for credit cards. Attempts to collect a debt the person says they don’t owe is the top issue in both, about 47%. One small difference: “took or threatened negative or legal action” is a bigger share for credit cards, 10.4% vs 7.8%. Inside “debt not owed,” the top sub-issue is identity theft for student loans and “debt is not yours” for credit cards, which are close: if someone stole your identity, the debt isn’t yours. These are what consumers reported; nobody verifies them.

## 14. The three credit bureaus are mostly “debt not owed”

[Speaker: Zarek] Credit card file only. Left chart: how many “debt not owed” complaints each company got. The debt buyers like Resurgent lead because they get the most complaints overall. Right chart: of each company’s own complaints, how many are “debt not owed,” for companies with at least 300 complaints. The three in teal are the US credit bureaus: they track your credit history and score, and lenders check them. Over 80% of their complaints are about a debt the person says isn’t theirs, likely because that debt shows up on their credit report. This doesn’t show the bureaus did anything wrong; the file has no company size to compare against.

## 15. Sources and our work

[Speaker: anyone] Open for questions. Good ones to expect: what the columns mean (slide 4), what a credit bureau is, and why the generic Federal Student Aid label might be late.
