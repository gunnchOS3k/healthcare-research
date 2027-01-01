# DH-02 | When should a low bid lose?
1. **Explore.** Select 90 days, five years and maintenance 1x. Vary only price weight. Then reduce allowed age.
2. **Explain.** Bid B completes 18 of 20 scripted tasks, earning 90 ease points. Over two years its cost is 10000 + 13000/1.05 + 16000/1.05². The final payment includes exit.
3. **Reproduce.** From transfers run `python3 -B run.py bid-copy`. Filter bid-copy/bid-audit.csv by the first setting and compare each exclusion with evidence.csv.
4. **Guided rebuild.** Put each control in a column. Require a promise, verified unique evidence and age within limit. Calculate annual cash flows separately. Discount each year, then convert total cost to points. Multiply by price weight as a fraction and add the complementary ease share. Keep rejected bids visible for audit and remove them from ranking. If the cost differs, check whether maintenance alone received the multiplier.
5. **Alone.** Use only the independent kit. Reconstruct one short and one long term first. Expand to all 60 combinations before checking.
6. **Extend.** Replace the fixed normalization cost with a justified alternative and see whether the weight threshold changes.
7. **Defend.** Give the committee a shortlist and a reason to defer. Describe how to evaluate accessibility independently of scripted successes.

Check yourself. Which control excludes C? What happens at 30 days? Who wins at 50% and 75% price weight in the first five-year comparison?
