# Small decision experiments
Define a function register(add) in your module (only stdlib Python 3.9+, no circular dependencies, avoid mutation). It calls add once per project. Example

    def register(add):
        add("HS-02", {"evening_visits":[100,0,160], "displaced_day_pct":[20,0,60]},
            "Incremental USD|Visits to cover cost|Open (1=yes)",
            lambda n,p: (n*(50-.4*p)-4200, math.ceil(4200/(50-.4*p)), int(n*(50-.4*p)>4200)),
            (0,100,0),
            "Each visit contributes $50. Subtract $40 times the fraction displaced, then deduct $4,200 monthly. Round required visits up. Open only for a surplus.",
            "At 20% diversion a visit adds 50 − 8 = $42. One hundred exactly covers $4,200.",
            "Keep daytime slots until evening demand clears break-even. Audit diversion by comparing de-duplicated monthly bookings. Ask who cannot attend at night.")

Exactly eight positional arguments. Parameters define cartesian experiment with first value of each list default. Two to four control axes per ID, each with 2–4 unique values (finite numbers or short, plain strings, no pipe symbols). Pass the values positionally, return a tuple of 2–5 finite numeric outputs, pipe-delimited labels with units; first is primary metric, varies across scenarios. Use numeric flags for failure if needed. Supply independently calculated default tuple (no calls to model), concrete formula or rule with ALL raw assumptions and tie rule to solve from inputs alone (no answer), step-by-step arithmetic check for the default, and situated executive interpretation, challenge or limitation. Can use helper functions to represent richer logic. Use meaningful nonclinical comparisons and real world caveats. Include one stress test or failure among settings. Run via python3 -B continuation/model_check.py flow (or digital or equity) once available. Save design note before first execution with rationale for axes, measurement limits and ID coverage to models/<modulename>-design.md. Do not touch other files or commit. Send report.
