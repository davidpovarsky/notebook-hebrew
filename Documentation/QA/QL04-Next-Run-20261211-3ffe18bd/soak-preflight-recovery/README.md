# First real-app soak: preflight failure preserved and bridge corrected

Observer 01 did not launch Notebook or accrue app time. Its original preflight failed because the public CoreGraphics function was not exposed by the JavaScript for Automation bridge. This is distinct from an observed permission denial.

The authoritative Sentinel job `job_575a3a663243` failed with exit 1 after 0.57 seconds, from 2026-12-11T10:41:23.810545Z to 10:41:24.377374Z. The observer result records 0.318729708 seconds of controller work, no state or app identity, and no native acceptance.

| Evidence | SHA-256 |
| --- | --- |
| Original RESULT | `0f6efb396a5103ea728d245216976410025c0532f271e016fa422a48bce33147` |
| Independent physical closure | `f134304e250281905bc6845a1fc5cfb528c0630b445a033b3cf1f5385429dabd` |
| Root execution admission | `80b52f10731fb142ec7c61e7bd7c85acbac3cc62bdcc8788fcdd038c42c80381` |
| Original admitted plan | `e6245a4bf2419988b3279e63066c987b4ab17410f1875c5fa43b69175f280e31` |

The exact error was an undefined `$.CGPreflightScreenCaptureAccess` function in the same original osascript/Aqua context. The failure occurred before the resource snapshot, initial app launch, state journal or first workload action.

## Actual closure and preservation

Known controller 25811, wrapper 25810 and group 25810 were independently absent at 10:51:45.733687Z and 10:51:47.788748Z. The runtime lock was free; OWNERSHIP, STATE and commands files were absent. Transient synchronous child PIDs were not persisted by the original helper, and the closure explicitly does not invent a complete descendant census.

All 710 source inputs, all 134 app members, and both original and isolated 1,043-file inventories matched their exact hashes. The corresponding fixture inodes remained distinct. Notes configuration 2780ea03 was unchanged, effectively disabled, without source/destination or session-state directory. No fixture was copied again or reset.

The 1 GiB RSS / 128 MiB new-disk allocation was returned only after this external closure. Retained receipts remain charged. The subsequent resource observation was pressure 1, 26,025,959,424 free disk bytes and 59% of 16 GiB estimated available RAM; this was an observation, not a new admission.

## Narrow source correction

Native-quality commit `730f2a416a3187a73f19a9fc77501488190be53a` adds only a conditional public `ObjC.bindFunction("CGPreflightScreenCaptureAccess", ["bool", []])` inside the existing JXA call when the symbol is unexposed, plus the three dependent runner hash bindings. The existing requirement for both AX and screen permission to be true remains unchanged. No permission request, TCC change, alternate process identity, workload modification or timeout change was introduced.

Corrected runner SHA-256: `b04aa30d7b58f4431e79a641dee4f5e9b5b3bfb55edd6db71f4128486c69eda1`.
Protocol remains `c7325f78dc8cd7a3ba77e70e53997f4f9b0aef6735a2beb0f8e5826c127e3919`.

The corrected immutable source stage is preserved under `stage-730f2a41`. Operator plans change only the canonical owner and fresh evidence directory, consistently across all three phases; the existing isolated library is reused. Their campaign contract is `9436ab31fd9c3d3b2ca91578cc37883e5d305848128eb2bfce3df0f377de569e`. Original source stage and failed observer remain intact.

Observer 02 subsequently received its own fresh root grant. Its live progress and eventual result belong to the separate corrected evidence directory; this evidence commit grants no 2h, 8h or 24h acceptance and no credit for the failed attempt's elapsed time.
