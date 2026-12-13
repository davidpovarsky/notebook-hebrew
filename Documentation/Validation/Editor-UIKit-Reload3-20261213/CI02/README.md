# CI02: retained build qualified, native acceptance interrupted

Run 49122707726 used source e19 and CI controls ac4dbcf6. It passed exact
retained-build admission, resolve and all six original signatures/resources.
No compilation was invoked. The previous CI01 binary archive remains in GCP.

The added coordinator polled launchctl while the original simulator booted.
Its eight-second metadata timeout initiated premature cleanup. The original
bootstatus succeeded and Xcode entered test-without-building; its raw log has
no test-case starts or passes. The closer interrupted the original test after
159.348 seconds, before the unchanged 360-second timeout. The original child
was reaped with -15 and its process group closed. No xcresult qualification is
available, so this run supplies no native acceptance or failing test case.

Both GUI labels were removed. The final closer then repeated SDK metadata
admission and timed out before final process absence, simulator shutdown and
input postflight. PHYSICAL-CLOSURE remains CLOSURE_NOT_PROVEN. The provider
job subsequently completed failure; this does not relabel the native closure.

All 73 indexed files and the complete provider log are retained byte-for-byte.
The 1,100,147-byte artifact was verified against the provider digest and
preserved in GCP before expiry. Raw logs keep their original whitespace.
The proposed observer repair is separate and has no native acceptance here.
