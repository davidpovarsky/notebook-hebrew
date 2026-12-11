# QA version diagnostic: first admission refused

The reviewed copied-app helper c9750284e02d7e44fbc39a95d5f644e8e785c56f1ce01e927a97447c3240cf55 was not executed. Sentinel job job_35a4149b02a4 failed its outer fresh admission at 2026-12-10 19:19:04 UTC in 0.13 seconds, before creating the output directory, copying an app, sourcing the signing environment, unlocking the keychain or starting codesign.

Observed free disk was 11,528,740,864 bytes, memory-free percentage 36% on 16 GiB and pressure level 2. The unchanged outer required-memory value was 7,272,923,136 bytes; it was not met. This is a resource refusal, not a codesign, AppIntents or product failure. No QA version02 app was produced and no native action ran.

An independent 19:31:49 UTC read confirmed qa-team-signature-02 absent and both the original app and signed01 present. The unused 192 MiB NEW/.25 GiB forecast was explicitly released in msg-f87e8a94eb3c4242892564768a5dbe03. Existing Notes/Shortcuts authoring ownership is unchanged.

Any later attempt needs its own current phase accounting and receipt. This failed attempt and its original requirements remain unchanged; no AppIntent correctness or production release credit is awarded.
