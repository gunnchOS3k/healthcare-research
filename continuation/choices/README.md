# Fictional choices lab
Private AI-assisted administrative simulations. [Design](design.md) fixes scripted inputs before execution. No legal, regulatory or patient determinations. Reproduce with Python 3.9+ from this folder using a fresh destination.

```sh
python3 -B run.py fresh
python3 -B -m unittest -v
diff -r results fresh
shasum -a 256 -c freeze.sha256
shasum -a 256 -c outputs.sha256
```

* [HP-02](HP-02/learn.md). [Issue register](results/HP-02-trace.csv) keeps screen, phrase, audience, attachment tags and gaps by fictional claim. Team indicates staff use. Count, accuracy, purpose and audience refer to supporting records. The checklist is invented. The FDA [intended-use explainer](https://www.fda.gov/medical-devices/classify-your-medical-device/how-determine-if-your-product-medical-device) motivates reviewing purposes and populations. Its [January 2026 general wellness guidance](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/general-wellness-policy-low-risk-devices) concerns low-risk products promoting healthy lifestyles. Checked 27 December 2026. Neither source evaluates these fictional phrases.
* [HP-03](HP-03/learn.md). Full denotes a filled slot and time denotes a time conflict. [Appeal audit](results/HP-03-trace.csv) records reason match and intersection of proposed channels with accessible channels for each hold or move. No model performance measured. B04 needs user testing and reviewer outcomes.
* [HP-05](HP-05/learn.md). Person letters are synthetic keys. Job timestamps are proposed minutes regardless of execution. [Propagation trace](results/HP-05-trace.csv) compares live and delayed choice triples. Send and use flags indicate simulated execution. E01 still needs copy tracking and evaluation by people using the prototype.
