# Fictional access and evidence inventories
Private AI-assisted exercises with [fixed input decisions](design.md). No permissions changed. No real controls or personal data examined. Python 3.9+ standard library, fresh export directory.

```sh
python3 -B run.py fresh
python3 -B -m unittest -v
diff -r results fresh
shasum -a 256 -c freeze.sha256 -c outputs.sha256
```

* [HG-01](HG-01/learn.md). Slot, type, token, language and reason are field names only. A token is a fictional contact-routing field. [Matrix](results/HG-01-trace.csv) lists task-level omissions and excess visibility. Counts describe field exposure opportunities.
* [HG-02](HG-02/learn.md). Logger is a synthetic ID. Tick runs zero to three within each minute. Gyro is absolute angular speed in degrees per second. [Fidelity audit](results/HG-02-trace.csv) distinguishes required absent columns from fields carrying explicit nulls. Bytes are serialized payload only. [Risk register](HG-02/memo.md) identifies why E01 still needs retained-copy accounting, preference changes and independent evaluation.
* [HG-04](HG-04/learn.md). Each fictional vendor has three binary commitments and up to one file per topic. Age is days since that evidence. [Exceptions](results/HG-04-trace.csv) list documented gaps regardless of nominal review. No technical effectiveness or legal determination. E05 and G12 still need actual comparators and separately authorized review.
