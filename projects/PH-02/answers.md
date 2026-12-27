# PH-02 · Worked checks and interpretation

Use these checks after saving your [independent attempt](challenge.md). Compare full tract IDs before checking names. Both Lake and LaPorte have a tract labeled 426.02.

## Coverage and denominators

All 206 tract records carry matching household totals and margins. Five have zero estimated households. Exclude one in Lake, three in Porter and one in LaPorte from rates. This leaves 201 populated tracts. Every remaining tract has a usable internal point and both household measures.

| Geography | Households | Without broadband | Without device | Above both |
| --- | --- | --- | --- | --- |
| Lake | 195,130 | 20,174 | 11,534 | 54 |
| Porter | 68,639 | 4,836 | 2,513 | 3 |
| LaPorte | 43,633 | 4,294 | 2,391 | 8 |
| Region | 307,402 | 29,304 | 16,438 | 65 |

The regional broadband gap equals 307,402 − 278,098 = 29,304. The same number results from adding 365 dial-up-only households, 6,248 with access without a subscription and 22,691 with no internet access. Divide 29,304 by 307,402 and multiply by 100 to get 9.532794%. Repeating with 16,438 gives 5.347395%. Unweighted tract means are 11.358219% and 6.475005%. They answer a question about the average tract.

## Lake County tract 101 by hand

The 1,813-household denominator has a margin of 236. The subscriber count is 1,554 with margin 234. The no-device count is 95 with margin 76.

1. Broadband gap = 1,813 − 1,554 = 259. Its rate is 14.285714%. The device gap rate is 100 × 95 / 1,813 = 5.239934%.
2. Broadband margin = 100 × √(234² − (1,554 / 1,813 × 236)²) / 1,813 = 6.488065 percentage points. Device margin = 100 × √(76² − (95 / 1,813 × 236)²) / 1,813 = 4.136082 points.
3. Broadband's relative gap is 14.285714 / 9.532794 = 1.498586. The device ratio is 5.239934 / 5.347395 = 0.979904. The joint score is 0.979904. This tract misses the strict above-both screen despite an elevated broadband gap.
4. Lower endpoints are 7.797650% and 1.103852%, yielding a joint score near 0.206428. Upper endpoints are 20.773779% and 9.376016%, yielding 1.753380.
5. The same-household count could range from max(0, 259 + 95 − 1,813) = 0 to min(259, 95) = 95 using only these marginal counts.

## Margin and overlap checks

For Lake 102.07, the subscriber count is 1,058 of 1,259. The subscriber margin is 152 and the total margin is 201. The product 1,058 / 1,259 × 201 exceeds 152. Adding the squared terms in this case gives a broadband margin of 18.048661 points. The lower endpoint clips to zero. There are 34 broadband fallback rows and no device fallback rows.

Summing tract overlap limits gives zero to 16,071 across the region. A calculation using regional totals alone permits up to 16,438. The tract-specific calculation is tighter because some tracts have fewer households without broadband than households without devices. These are arithmetic possibilities conditional on the supplied estimates. They are neither measured household overlap nor survey confidence limits.

## Geography and list sensitivity

At point estimates, 65 tracts exceed both references, 23 exceed broadband alone, 23 exceed device alone and 90 exceed neither. The 65 flagged tracts contain 76,686 households in total. Moving to lower endpoints gives nine flagged tracts containing 8,091 households. Moving to upper endpoints gives 130 containing 174,639 households.

| Joint point rank | County and tract | Broadband rank | Device rank | Lower joint rank |
| --- | --- | --- | --- | --- |
| 1 | Lake 119 | 1 | 3 | 1 |
| 2 | Lake 117 | 2 | 1 | 3 |
| 3 | Lake 113 | 3 | 5 | 2 |
| 4 | LaPorte 426.02 | 4 | 2 | 177 |
| 5 | Lake 301 | 5 | 4 | 24 |
| 6 | Lake 106 | 6 | 7 | 115 |
| 7 | Lake 118 | 8 | 9 | 29 |
| 8 | Lake 304 | 11 | 12 | 7 |
| 9 | Lake 206 | 12 | 6 | 4 |
| 10 | Lake 123 | 13 | 14 | 5 |

Lake 304 and 123 appear outside both single-indicator top tens. LaPorte 426.02 reports 17 households in each gap out of just 40. Its lower joint score is zero, tied with 90 other tracts. The displayed rank of 177 reflects the ID tie-break and carries no substantive distinction within that group.

The point-estimate joint top ten represents 6,513 households. Seven tracts also appear on the broadband list and eight on the device list. The lower joint list retains six, so four members change. The upper list retains eight. Lake 113, 117, 119 and 304 appear on all three joint top tens. A reasonable memo starts fact-finding there while inviting input from small-denominator areas and communities with single-measure gaps. Interviewing only residents already using an online portal would miss a key group.

## Transfer exercise

The alternate device measure adds 34,079 smartphone-only households to 16,438, giving 50,517 of 307,402 or 16.433530%. The alternate subscription measure adds 33,534 cellular-only households to 29,304, giving 62,838 or 20.441637%. Lake 101 changes to 460 for the subscription measure and 249 for devices. With the two new references its joint score is about 0.835739.

The new screen flags 84 tracts, 64 in Lake, eight in Porter and 12 in LaPorte. Fifty-two also exceeded both original references. The alternate top ten in order is Lake 106, Lake 117, Lake 119, Lake 113, Lake 118, Lake 301, Lake 412, LaPorte 426.02, Lake 121 and Lake 304. These contain 5,798 households in all. Eight tract IDs persist from the original top ten. Lake 412 and 121 enter, while Lake 206 and 123 leave.

The new screen includes people who may use their phones successfully. A more precise description is potential reliance on phone-only equipment or cellular-only subscription arrangements. This scenario changes both local numerators and regional references. It cannot establish inadequate service for any household.

## Troubleshooting

- A first-tract rate of 85.71% is the subscribing population. Subtract it from 100 to describe the gap.
- A square-root error means the ratio fallback may be missing. A margin over 100% of the estimate can occur. Keep the margin and constrain only the endpoints.
- A region-wide household count close to 76,686 in the overlap calculation means you summed residents' household denominators in flagged areas. Return to the two gap counts for the arithmetic limits.
- Ranking the average or sum of the two ratios allows one large gap to hide a small second gap. Use the minimum for the specified screen.
- If duplicate tract names disappear, check for joins by display name. Use all 20 characters of GEO_ID.
- When a top-ten set differs, first check whether percentages were rounded or the sorted sheet lost the GEO_ID tie order.

Compare the [program](run.py), [tests](test_atlas.py) and [decision memo](memo.md) after completing your own work.
