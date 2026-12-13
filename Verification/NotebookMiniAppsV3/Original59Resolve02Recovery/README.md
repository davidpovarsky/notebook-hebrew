# Original Native59 APP20 resolution and separate physical qualification

The original strict resolver completed on Mac2 at 2026-12-13 16:43:27 UTC: exit 0, 160.55 seconds. All 20 actual checkout revisions and clean statuses matched the unchanged APP20 lock. The controller completed with RESOLVED at 16:43:44; no build or native test ran.

The original physical adapter failed while requiring a legacy job-key lock that the installed mac-storage helper never creates. Its receipt f1ee537f and original 16:46:46 deadline remain unchanged. That original whole attempt is not represented as a successfully closed attempt.

A separate, explicit 80-second physical qualification ran at 16:53:33–36 using source385bab87. It verifies the installed helper612cb6, the real workspace and package locks, all original recorded children, the already-resolved graph, and unchanged source. It records originalWholeSatisfied=false and original nextPhaseEligible=false, while permitting only a separately admitted new build after successful current qualification.

The independently completed outer receipt eedb3c58 at16:55:23 checks all63 recorded PID/group identities twice and normal locks. The original resolver allocation and the small new verifier allocation have both returned to zero. A new build still requires fresh resources, the same complete original source/pins, and its own original limits.

Archive504cf91e contains308 original files. MANIFEST.json and GCP-READBACK.json independently verify every byte and mode. The earlier pre-resolve metadata failure is preserved separately in Original59Resolve01Failure. There is no Native59 or mounted14 PASS in these receipts.
