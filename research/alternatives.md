# Alternatives and gaps (for the pitch)

"UNCONFIRMED" = not supported by a credible source I could read. Gaps below are partly inference from how these tools are described; none is a measured failure rate of the named product.

## Comparable tools

| Tool | What it does | Source |
|---|---|---|
| Robin Hood Army (India) | Volunteer teams collect surplus restaurant/wedding food, redistribute within about 3 hours; zero-funds, no money accepted; WhatsApp-style local teams (coordination channel UNCONFIRMED) | [Wikipedia](https://en.wikipedia.org/wiki/Robin_Hood_Army), [Outlook](https://www.outlookindia.com/national/meet-the-robin-hood-army-leading-a-zero-fund-fight-against-hunger-news-193943) |
| Feeding India (Hunger Heroes) | Helpline and app; caterer calls ahead with approximate quantity; nearest volunteer assigned the pickup; same-night delivery to shelters where possible | [The Better India](https://www.thebetterindia.com/32903/feeding-india-leftover-food-distribution/), [HT, 2016](https://www.pressreader.com/india/hindustan-times-lucknow/20160710/281500750582058) |
| Goonj, Odha Do Zindagi | Annual winter drive: dropping centres, donor-run collection camps, partner groups for last-mile | [Goonj report](https://goonj.org/wp-content/uploads/2025/12/Dignity-Diary-Ground-Report-76.pdf) |
| Food Rescue US / Food Rescue Hero | Volunteer app matching rescues; dispatchers route each rescue; volunteers can "adopt" recurring pickups | [Yale SOM](https://insights.som.yale.edu/insights/how-better-mobile-crowdsourcing-can-help-combat-food-waste-and-feed-the-hungry), [UCLA Anderson](https://anderson-review.ucla.edu/how-nonprofits-can-better-engage-volunteers), [FRH](https://foodrescuehero.org/our-product/) |
| Rain Basera (DUSIB) | Citizen reporting of homeless people, complaint tracking; live vacancy not documented | [The Logical Indian](https://thelogicalindian.com/news/call-8826400500-download-app-and-post-photos-if-someone-needs-night-shelter/) |
| Crowdfunded "donate a blanket" pages (Give.do, GlobalGiving) | Money in, NGO buys and distributes; donor sees a campaign total, not shelter-level need | [Give.do](https://give.do/fundraisers/donate-a-blanket-and-save-a-life-this-winter), [GlobalGiving](https://www.globalgiving.org/microprojects/this-winter-donate-a-blanket-to-a-needy-person-1/) |

## What they handle poorly (documented vs inferred)

1. **Concurrent claims / dead tasks.** Documented for Food Rescue US: volunteers who "adopt" tasks lock them up and stop looking at new ones ([UCLA Anderson](https://anderson-review.ucla.edu/how-nonprofits-can-better-engage-volunteers)); 22% of tasks remain unclaimed on the last day claims are allowed (same source); manual, "somewhat random" notification by site directors ([Yale SOM](https://insights.som.yale.edu/insights/how-better-mobile-crowdsourcing-can-help-combat-food-waste-and-feed-the-hungry)). Indian counterparts: pickup is assigned to the nearest volunteer (Feeding India); atomic claim/lease semantics are UNCONFIRMED for any of them. **Pitch angle:** one claim per pickup, enforced in the database, with expiry if the volunteer goes silent.
2. **Changing needs.** Food tools handle perishable, same-day demand. Blanket need shifts with the cold-wave forecast, arrivals and occupancy, yet shelter data in India is stale and contested (see domain.md; DUSIB 7,092 vs officials 18,000). Whether any of these tools lets a shelter update its need live: UNCONFIRMED. **Pitch angle:** shelter-owned need counts with timestamps and "last confirmed" age.
3. **Stock accuracy.** Posted counts differ from counted counts (Akshardham shelter: board about 100, staff 60; [Hans India](https://www.thehansindia.com/news/national/delhi-shelter-homes-suffer-beds-paucity-severe-cold-593619)). Food-donation designs in the literature stop at matching donor to NGO and lack verification or tracking ([survey of student/conference papers, weak evidence](https://arxiv.org/pdf/2102.04929)). **Pitch angle:** track stock per collection point and shelter as a ledger (in, out, claimed), not a free-text count.
4. **Coordination by chat and calls.** Delays in confirming donations and scheduling are reported in the same low-quality literature; treat as supporting colour only. Goonj and RHA run on large volunteer/partner networks; whether duplicate drops across groups occur is UNCONFIRMED.
5. **Crowdfunding pages** hide shelter-level targeting entirely (inference from page structure, not a source claim).
6. **Government app** reports people, not supplies (inference from its documented features).

## Suggested pitch line (verify before use)

"Food apps solve a same-day perishable problem. Blankets are durable, needs change by the night, and the numbers shelters post are often wrong. Blanket Run makes every pickup claimable once, every need dated, and every count auditable."

## Caveats

- No source found on real incidence of duplicate pickups or oversupply for blankets in India; do not state it as fact.
- Scale figures for RHA and Feeding India vary widely by year and source; avoid quoting a single number.
- Sources behind paywalls or news aggregators were summarised by a fetch tool; spot-check key quotes before putting them on a slide.
