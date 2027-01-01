# Worked checks and defense prompts

Review after a separate attempt. The branches are deterministic examples, with no program or service determination.

## GH-04

1. Two 50 km returns are four legs and 200 km. A shifted trip can now fall outside the original weekly grouping.
2. NSW includes exactly 100 km and a repeat-trip pathway. WA’s general one-way condition excludes equality. Dates, service identity and measurement origins matter. The exercise excludes route exceptions and limited assistance for specified WA categories.
3. There are 24 historical rows. At zero offset v2 and v4 both yield NSW 1 and WA 0. At −1 km v2 totals 196 km. At +1 km v4 is 101 one way and both screens flag.
4. The first window contains days 0 through 6, inclusive. On day 6 the matched sum is 200 km. Moving the last trip to day 7 or changing its service on day 6 leaves 100 km. Both remove the NSW flag while WA stays 0.
5. Four single journeys × three town offsets plus four repeated journeys × three last days × two service patterns × three offsets gives 84 scenarios. Use the largest valid group, avoiding double counting when windows overlap.
6. For v2 on days 0 and 6 the Monday reset loses the flag. Pooling separate services on those days adds a flag. For v4 the WA flag rises from 0 to 1 when town distance rises from 100 to 101. In v7, days 1 and 7 are six days apart and can combine, yielding only 160 km. All three returns together total 240 km outside the window.
7. A date shift changes which journeys count. Residence, approved service, nearest destination, category and route exceptions still require evidence. Both programs are in Australia.

## HP-01

1. r2 has a treatment review only among the two primary fields. r3 has a service review only. A 1 cannot establish what the reviewer decided.
2. The US excerpt addresses treatment authorization. The UK excerpt addresses the boundary between administrative and promotional content. The fictional office assumes the channel review is unaffected by a copy change. A changed disclosure could challenge that assumption.
3. Across 24 control rows the primary-only test misses r4 in the US context and r3 and r4 in the UK context. r3 lacks a channel check. r4 lacks promotion review.
4. After replacing the offer on r6, ID matching reports zero gaps. Version matching requires a new primary and a new promotion record, giving two. Reset also discards channel and gives three.
5. There are 36 settings and 576 questions. In US replacement email, ID shows 4 missing checks. The stale primary on r4, stale promotion on r5 and both on r6 hide 4 more. Version shows 8. Reset adds 3 unneeded channel reviews for 11. Only r6 is falsely complete by ID.
6. With unchanged text and SMS there are five stale channel records. The US ID rule obscures all gaps on r1, r2 and r6. The UK rule does so only on r1 and r6. Adding a new offer to date-only rows under email hides two primary gaps by ID, but absent promotion reviews keep those rows open.
7. An example review question is whether a paid partner’s text changes who can see message contents. A specialist needs the exact wording, channel, actors, data flow, purpose, local requirements, permissions and preferences. No flag answers these on its own.

## HP-04

1. The six volumes add to 500. Month four has zero visits. At 20% unpaid, paid counts are 64, 96, 80, 0, 56 and 104.
2. A surplus in one settlement cannot offset another settlement’s shortfall when carryforward is excluded. A positive residual with zero paid visits cannot be recovered at any finite fee.
3. At $45 and 20% unpaid, cost is $14,400 + $6,000 = $20,400. Paid revenue is $18,000. Immediate receipt ends at −$2,400 with a minimum of −$3,120. Delaying one month leaves $4,680 pending and −$7,080 at month six. After settlement both end at −$2,400.
4. The first quarter needs $10,800 / 240 = $45. The second needs $9,600 / 160 = $60. Pooling gives $20,400 / 400 = $51. Under independent months the $2,400 cost of month four has no paid encounters.
5. Across 108 settings there are 324 settlements. At $45 with no support the six monthly balances are −$480, +$480, $0, −$2,400, −$720 and +$720. Deficits sum to $3,600, net is −$2,400. Minimum monthly support is $2,400, $800 or $400 for one-, three- or six-month windows. Compute the largest positive period deficit divided by its length, rounded up to cents.
6. At $59.99 in the second quarter, 160 paid visits raise $9,598.40, leaving $1.60. At 150% volume and 20% unpaid, $45 yields $3,600 six-month net with no support, yet month four still lacks $2,400. At 100% unpaid with $2,400 monthly support, month four needs zero but five active months remain impossible.
7. Pooled funding and support for availability change where fixed cost falls. No payer, organization, service adoption or actual cost history was observed. Timing and the ability to transfer surplus require separate evaluation.
