# Eleven evidence comparisons for the decision exercises

Internal audit, 1 January 2027 UTC. These are AI-assisted reading notes. No human sign-off. Each entry identifies the part actually inspected and a test that would help distinguish the local question. A shared topic does not prove novelty or generalizability. The [reading index](register.csv) preserves indexed years, identifiers, leads and exclusions. Resolve differences between issue dates and online publication using [the date log](../dates.md) before citation.

## D01 · Households and individuals

**Article sections reviewed.** Okoye and colleagues linked older adults in a national survey to area measures. Their weighted analyses distinguished internet use from telehealth engagement among users. Table 2 gives an association with neighborhood broadband, conditional on the population studied. [Methods, Table 2 and Discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC8240798/).

The [Indiana comparison](../access/robust/README.md) uses households of all ages. It asks which areas to examine under a limit on the number of tracts. A behavioral coefficient cannot convert a household count into visits. Check whether a fixed service capacity changes the list, then require a separate, approved measure of invitation, access and uptake before making behavioral claims. Keep distinct budgets for contacting areas and serving households.

## A05 · Valuing time

**Article sections reviewed.** Modi and colleagues model hospital financial performance using longitudinal observations, EHR adoption and clinical measures. Operating and total margins are hospital ratios. Their limitations discuss the fit between administrative sources and intended outcomes. [Dependent Variables, Analysis and Limitations](https://medinform.jmir.org/2024/1/e52524).

A hospital margin is insufficient to price an hour released by a contract. Hold total released time fixed and change which roles can cancel paid work, as in [the shift comparison](../finance/realization/README.md). A defensible next test would reconcile cancellation, timekeeping and payroll at the same accounting cutoff, excluding time moved to other tasks. Vendor prices and spending authority still require independent confirmation.

## B02 · Reuse and source fidelity

**Article sections reviewed.** Kohler and colleagues report a governed repository and reusable mapping architecture across five studies at Charité. The design includes standard-independent requirements and a deployed system with downstream FHIR and OMOP representations. [Sections 2.1, 3 and 4](https://www.frontiersin.org/journals/digital-health/articles/10.3389/fdgth.2026.1943167/full).

The [receiver exercise](../source_match/README.md) operates on local synthetic projections. It asks whether values survived a transformation when a message remains acceptable to the receiver. A reusable transformation may preserve structure while carrying a wrong source value. Require independently built adjudication cases with paired harmless encodings and meaning-changing replacements. Report abstentions independently. Never equate local agreement with deployment.

## A02 · Forecast validation and capacity decisions

**Indexed abstract.** Hoot and colleagues separate model fit and validation over time and measure how well a discrete-event forecast describes future crowding. Performance differs across outcomes and horizon. [Methods and Results, PMID 18387699](https://pubmed.ncbi.nlm.nih.gov/18387699/).

The [opening test](../flow/validation/README.md) compares alternatives on paired simulated days. Its new draws cannot substitute for a later observation period at an independent site. Prespecify an opening census source, calibration dates and a holdout with no retuning. Check forecast calibration before measuring the consequence of selecting the wrong equally funded option.

## A01 · Integrated operations

**Indexed abstract.** Tan and colleagues already combine ambulance arrivals and walk-ins with constrained treatment spaces and investigate recovery within a day. [Abstract, PMID 42460593](https://pubmed.ncbi.nlm.nih.gov/42460593/).

Do not claim novelty for connecting queues. Audit the additional effect of sharing a coordinator and equipment after physical turnover. Keep the same requests, labor budget and simulated calendar. Report unfinished work and cash constraints alongside waiting. The [relief comparison](../../center/capacity/README.md) varies staffing time. A01 needs an integration comparison beyond the A02 staffing contrast and G02 release mechanism.

## G02 · Physical availability and posting

**Publisher abstract excerpt.** Cudney and colleagues already use a hospital simulation of admissions, transfers, stays, waiting and queues. [Design and methodology](https://www.emerald.com/ijhcqa/article-abstract/32/2/499/132888/A-decision-support-simulation-model-for-bed).

Use the [release experiment](../../center/feedback/README.md) to hold physical cleanliness constant and distinguish permission to reuse a room. Trace which request is delayed by a pending post. In future comparisons, measure elapsed time between cleaning, posting and occupancy from approved observations. Establish whether posting is actually a gate at the intended site.

## G13 · Research staffing

**Indexed abstract.** Siglinsky and colleagues refine an oncology research workload model to include screening burden beyond visit patterns and procedures. [Methods and Results, PMID 40959662](https://pubmed.ncbi.nlm.nih.gov/40959662/).

A fixed block of [desk work](../../center/capacity/design.md) is a hypothetical constraint. It does not estimate study complexity. Split screening, filing and deadline-sensitive work. Compare a fixed block with the same minutes triggered by arrivals, keeping unpaid backlog visible. For the linked RA-02 case, separately verify calendar and grant restrictions in an authorized native spreadsheet installation.

## B05 · Accuracy and distribution of shortages

**Indexed abstract.** Hutfluss and colleagues translate month-ahead estimates of differing patient care needs into nurse staffing requirements. Their benchmark uses hospital data from Germany. [Data and methods and Results, PMID 42987178](https://pubmed.ncbi.nlm.nih.gov/42987178/).

The local AI-01 decision concerns synthetic service-area counts and limited daily capacity. Counts cannot establish nursing acuity. Require the same daily capacity under every forecast, include a static benchmark and check low-volume services separately. Test report delays with the information available at assignment time. Lower overall error can coexist with worse service in one group.

## A04 · Exit and intention

**Indexed abstract.** Çağa and colleagues report a correlational survey of nurses in Türkiye using instruments for leadership, satisfaction, burnout and intention to remain. [Methods, PMID 43192180](https://pubmed.ncbi.nlm.nih.gov/43192180/).

Intention and a recorded exit are different endpoints. [The aggregate exercise](../workforce/README.md) lacks the joint observations needed even to establish the direction of a contrast. A study of actual exits would require valid measures, enrollment and follow-up dates, and an approved linkage plan. Preserve unidentified directions and consider differential survey response.

## G14 · Attributed turnover costs

**Indexed abstract.** Muir and colleagues model hospital turnover costs under a status quo and a burnout-reduction scenario with a Markov model. [Methods and Results, PMID 35617593](https://pubmed.ncbi.nlm.nih.gov/35617593/).

[The vacancy exercise](../workforce/README.md) assumes specified openings are avoided and measures the change in spending when relief is shared. It estimates neither the chance of prevention nor a causal pathway from burnout. Compare per-opening calculations with the joint calendar at year-end and final hire. Reconcile recruiting, relief and replacement costs separately before extrapolation. Keep this question distinct from A04.

## G05 · Operating-room boundaries

**Article sections reviewed after the XML request failed.** Wang and colleagues place cleaning and recovery inside room duration, exclude emergency scheduling and model the profit implications of overflow. Its appeal changes with the cost attached to overflow. [Deterministic scheduling model, assumptions 1 and 2, and concluding remarks](https://pmc.ncbi.nlm.nih.gov/articles/PMC8939402/).

Before comparing the OR-01 pilot, redraw the room and bed clocks with a common definition of a completed case. Charge cleaning only once. Reuse the same cases with and without a downstream overflow option, report all deferrals and show how an emergency reservation changes the usable block. A profit objective cannot by itself resolve a placement policy.
