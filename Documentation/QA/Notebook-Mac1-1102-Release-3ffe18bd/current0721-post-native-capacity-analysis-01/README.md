# Current0721 future capacity and original Mac1 signing floor

This is a GCP-only source analysis. It changes no protection, admission, resource margin or native state, and establishes no deletion eligibility or reclaimed space. Native2 PASS/FULL remains a prerequisite for any later current0721 qualification. No Mac command or test was run.

## Original signing floor

The current PLAN.mac1-sign-export.prepared.json2bda52a5 and original source-binding planb0f2048c contain the same resource fields:

| Field | Bytes | GiB |
| --- | ---: | ---: |
| newDiskForecastBytes | 2,147,483,648 | 2 |
| operatingDiskMarginBytes | 4,294,967,296 | 4 |
| ownRAMForecastBytes | 805,306,368 | 0.75 |
| operatingRAMMarginBytes | 2,147,483,648 | 2 |

Original post_archive_execution.py1571e65b computes:

```python
required_disk = plan["newDiskForecastBytes"] + plan["operatingDiskMarginBytes"] + admission["peerAdditionalBudgetBytes"]
required_ram = plan["ownRAMForecastBytes"] + plan["operatingRAMMarginBytes"] + admission["peerAdditionalRAMBytes"]
assert free > required_disk and available_ram >= required_ram
```

The ordinary0.5GiB disk allowance gives a6,979,321,856B threshold; additional actual peers must be joined explicitly. The prepared admission3dc06ac3 has null peer fields and no actual signing admission exists. The assigned8,791,261,184B planning figure is not a fixed OS/own requirement in these sources: it would require2,348,810,240B total peers,1,811,939,328B beyond ordinary, with no authenticated current breakdown supplied here. No genuine margin has been reduced. Mac2 PACK's separate6GiB OS margin does not change Mac1 signing's4GiB margin.

The initial6,866,153,472B sample was113,168,384B below the ordinary-only threshold. During this analysis Storage reported corrected472 retirement RESULT3639156b / timelyFULL68971de0 at06:27:32 UTC with7,146,147,840B free. That attributed observation was166,825,984B above the original ordinary-only threshold, before later native output, transfer or peer use. Those472 objects are not counted again. This analysis did not reopen the physical receipt or make a Mac read.

Remaining demand stays separate: the unsigned Archive's5GiB NEW scope is on Mac2; the receiving phase has an unchanged128MiB NEW cap on Mac1, but actual packet/expanded size is still null. If that entire cap were newly consumed, the retained sample would have only32,608,256B arithmetic headroom before other use. Native2 retained outputs and actual peers can change it. After transfer, the preserved received archive is already reflected in fresh free space; signing's2GiB covers its new canonical/signed/export/unpacked/validation/stage footprint. No fresh fit or runtime authority is inferred.

## Exact retained current0721 non-object rows

| Retained set | Files | Allocated bytes, not reclaim |
| --- | ---: | ---: |
| Candidate04 non-.o rows | 2,405 | 113,008,640 |
| Candidate14 SDKExplicitPrecompiledModules | 267 | 211,652,608 |
| Combined raw non-object ceiling | 2,672 | 324,661,248 |
| Mandatory retained LinkFileLists within Candidate04 | 2 | 90,112 |
| Ceiling after only those two exclusions | 2,670 | 324,571,136 |

These sums use complete manifests6b341aed andea0a5bbf. Recorded files all had nlink1 with no duplicate device/inode pair across the two lists. This does not prove current identity, absence of holders or exclusive APFS extents. The original inventory was physically reconciled late(fbf97), not qualified for retirement. Other14 manifests have only summary/hash references in this analysis; no per-leaf sums or selection are invented for them.

The narrow future source-review candidates are944 compiler.d/.swiftdeps/.priors rows(91,807,744B), plus267 exact SDKExplicit cache rows(211,652,608B), totaling303,460,352B before eligibility or real-free measurement. Every non-object is still protected by the current472 scope. No directory-wide deletion or remover is proposed. The corrected signing-floor derivation means the prior apparent1.9GB fixed gap is not an established cleanup requirement.

## Consumer boundaries and preserved evidence

The original9952 native branch checks complete Products/xctestrun/source/pins and invokes the original test-without-building command, without re-entering descriptor qualification, copy or BFT. Preserve all Products, fat Products/NotebookKit.o, both static-proof LinkFileLists, the full descriptor, Build/ProfileData, Logs, raw xcresult, diagnostics, receipts, source and pins. Managed612cb performs post-command maintenance; this direct-input read does not disprove all incidental cache access. Native/maintenance actual FULL and any later fresh qualification remain mandatory.

Original1571 sign/export and frozen5aaf signer consume the complete shipping.xcarchive, source and signing validation at the canonical release root. Original7ec publication consumes IPA/hash and actual native PASS/FULL plus audit/merge evidence. These direct paths do not make current0721 compiler intermediates shipping-signing inputs. This finding does not authorize deleting proof or Products.

ANALYSIS.json binds exact source/manifests, suffix totals, command and all arithmetic. Original failed ef97 evidence, frozen57 source, live Notes data, current472 protection and all native/release bounds remain unchanged.
