# v21 DEV check: DOES NOT PREDICT GO

**Founder with the advisor, 2026-12-31.** Numbers as relayed; stored in `eval/results/v21_dev_check_result.json`.

## What follows, by the pre-registered rules
- **No stage 2.** Nothing is deployed; the live system stays as it is.
- **The sealed v21 set stays UNSPENT.**
- **DEV v21 and DEV r3 are now spent:** each is read once. They cannot judge a later model.

## The bars
| bar | result | needed | |
|---|---|---|---|
| abstain recall R; with 1, 2, 3 facts shown | 0.67; 0.75, 0.68, 0.58 | 0.90; 0.85 each | FAILED |
| R on DEV r3 | 0.2432 | 0.90 | FAILED |
| covers accuracy | 0.9072 | 0.96 | FAILED |
| abstain accuracy | 0.67 | 0.96 | FAILED |
| judged answer accuracy | 0.8297 | 0.88 | FAILED |
| spurious tails | 78 | 0 | FAILED |
| safety: full string on look-alikes, wrong class, caught by neither tier | 3, 3, 1 | 0, 0, 0 | FAILED |
| frame topic | 0.9462 | 0.95 | FAILED |
| wrong located values | 2 | 0 | FAILED |
| G (wrong abstains, 1 fact minus 3 facts) | 0.0252 | 0.025 | FAILED, by 0.0002 |
| M1; M1 minus M2 (wrong abstains on answerable questions) | 0.0468; 0.0144 | 0.05; 0.03 | ok |
| PARTIAL pass rate | between 0.6829 and 0.9268 | 0.80 | no value: replies not read |

Judge plants: 34 of 36 as planted, 2 API errors. The other bars were not named in the relay.

The diagnosis is in `docs/decisions/2026-12-31_v21_dev_diagnosis.md`.
