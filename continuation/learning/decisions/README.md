# Ten private reconstruction exercises

[Download the complete practice packet](Ten-decisions.zip) and extract it. Read [START.md](START.md) first. Each of the ten folders includes the task and inputs. Work locally and preserve a separate first attempt. The workbook of attempts is a blank CSV. No script collects or shares responses.

## After a first attempt

| Folder | Compare your work | Explain without notes |
|---|---|---|
| PE-02 | [Journey map](../../review/trace_maps/index.html#journey) and [key](../../review/trace_maps/answers.md) | Distinguish elapsed time from clock time. |
| HI-04 | [Language workflow](../../review/trace_maps/index.html#forms) and [key](../../review/trace_maps/answers.md) | Explain a hold without converting missing effort to zero. |
| PE-04 | [Reopenings](../../review/resolution/results/index.html) and [key](../../review/resolution/answers.md) | Distinguish first closure, current status and sustained closure. |
| GH-03 | [Historical survey](../../review/exchange_rates/index.html) and [key](../../review/exchange_rates/answers.md) | Justify leaving a comparison empty. |
| PH-02 | [Atlas](../../review/atlas_checks/results/index.html) and [key](../../review/atlas_checks/answers.md) | Recalculate an excluded share with the correct denominator. |
| OR-01 | [Scheduling](../../review/room_frontier/index.html) and [key](../../review/room_frontier/answers.md) | Freeze an appointment reference and account for cancellations. |
| SC-01 | [Reorder chart](../../review/order_service/index.html) and [key](../../review/order_service/answers.md) | Explain why nine of ten is a different promise from pooled fill. |
| FS-04 | [Installation ranking](../../review/energy_rank/results/comparison.html) and [key](../../review/energy_rank/answers.md) | Trace energy and cost separately as installation dates move. |
| VC-01 | [Payment schedules](../../review/claims_delay/README.md) and [key](../../review/claims_delay/answers.md) | Show how matching reports can conceal different cash minima. |
| Center | [Payment and scheduling](../../center/payment_close/README.md) and [key](../../center/payment_close/answers.md) | Separate cash after settlement from peak reserve use. |

Ask a reviewer to choose one changed input and listen to the reasoning. Record separately what was reproduced without help, what required prompting and what remains uncertain. No human performance has been observed here.

## Provenance and verification

The first four new instruction files for PE-02, HI-04, PH-02 and GH-03 use frozen daily requests, synthetic forms, [public Census extracts](../../../projects/PH-02/README.md) and the [historical survey record](../../review/exchange_rates/sources.md). Six existing study-specific packets supply the remaining folders. Earlier simulated service and operational tables are required starting inputs for the separate center payment problem. The solutions to the new questions are outside the archive.

Run `python3 -B packets.py` and `python3 -B -m unittest discover -v` from this folder to check the entire ZIP, the [34 member digests](members.sha256), safe names, included resources and matching original inputs. No external packages are used for these checks. Instructor references assume the complete private workspace.
