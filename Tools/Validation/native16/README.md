# Native staging and payload format: sixteen original NotebookKit cases

This isolated branch changes only CI infrastructure. Product and test source is exactly Notebook `731a1eea3def9d20bca9369ebf9dfaa7bcbd8036`. The manifest binds every one of the 424 files in NotebookKit and NotesSyncKit, their Git blobs, SHA-256 digests and modes, plus the exact sixteen XCTest names. The old accepted 7/11/31 cases are not selected again.

## Original route

The phase drivers are a narrow adaptation of the accepted close11 files at Notebook commit `8f0c0d20f4fe6becb3b280ae11073f31c3248a0c`, under `Documentation/Validation/MiniApp-Close-Transitions-20261210/raw/`:

| Original | SHA-256 |
| --- | --- |
| build_only.py | b46ed60f39084bc229aa39b34833134521ecd86667577006abb9a7b4cb641e9a |
| test_only.py | a145698c692eae68fdb7f71f4f03695a880ced78497860291d5d8871c6f018e0 |
| submit_gui_job.py | 14a1b02176d8cfeaab8f7cad00691ac52f6c89ff1a9c0334a29745b8780c95ca |

The original build900, discovery60 and native300 command limits remain. This isolated CI profile uses jobs1 instead of the shared-Mac route's jobs2; this limits SwiftPM concurrency and does not claim a smaller measured memory footprint. Build uses the immutable resolved package graph, `--disable-automatic-resolution` and `--skip-update`. There is no independent dependency upgrade or resolver invocation. The first build fetches the four pinned dependencies into fresh private paths.

The native phase requires its own successful build receipt, exact command and toolchain, build-log digest and every compiled test-executable digest. Discovery must produce exactly the sixteen manifest identities. The native log must show each once as passed, with no missing, failed, skipped, duplicate or unexpected case. The result records raw-log hashes and original source/dependency checks before and after.

## CI environment and custody

The only trigger is a push to this exact isolated branch on the public repository. It uses the standard `xcode-27` image, read-only checkout credentials that are not persisted, and the pinned official checkout commit. The original Xcode27.0/27A266a and Swift6.4 strings are checked in the actual GUI children.

The coordinator requires the exact preceding CI commit `ddc95e39c6326e1a25a09ae04cbd1aac47848cb6` as its parent and the unchanged product source `731a1eea3def9d20bca9369ebf9dfaa7bcbd8036` as its grandparent. Checkout retains that three-commit lineage. It records the real GitHub run, attempt, commit, hostname and UID. It creates a new source-keyed directory under RUNNER_TEMP exclusively for that run. These paths are not a shared Mac storage lease or cache. No installed compiler cache is treated as warm.

Each phase is submitted once to the actual current user's existing GUI namespace with a unique label. The child must independently observe Aqua and the matching manager/user UID. Absolute paths and a deliberate nonsecret toolchain environment are supplied; no fabricated GUI session or permission change is attempted.

Every separately created child process group has an append-only started/exited record. Cancellation and receipt-write failures run the original TERM10/KILL10 cleanup against that owned group. Submission is not completion: the coordinator joins the phase result and actual GUI terminal state, verifies private-group absence, and unloads only its unique label. A following Actions step independently observes the original coordinator and all recorded private groups absent twice, the owned local lock free, GUI labels absent and sources unchanged. It records native failure separately from resource return. The closer's own natural step termination completes its observation custody.

## Resource accounting

The first actual CI run, `48974255306` at `ddc95e39c6326e1a25a09ae04cbd1aac47848cb6`, refused before GUI submission, compilation or tests: its measured available queues contained 3,113,893,888 bytes against the inherited 4,294,967,296-byte RAM floor. Its independent physical closure passed. That refusal remains unchanged and is not a failed native test.

This successor uses the disclosed `isolated-github-vm-serial-2gib-work-512mib-reserve` policy only on the unique standard GitHub-hosted VM. It retains the **2 GiB work allowance**, uses **jobs1**, and adds **512 MiB** of reserve to the measured available queues: a total admission floor of **2,684,354,560 bytes**. The smaller additional reserve is an isolated-runner policy decision, not a cache correction, a measured compiler peak, an enforced RSS cap, or evidence that jobs1 reduces memory by a particular amount. Shared-Mac guards are unchanged. A fresh run must still meet this floor and normal pressure; it may honestly fail or exhaust its declared budget.

The availability formula remains printed `vm_stat` free + inactive + speculative pages. File-backed, purgeable and compressed contents are not added again. Each coordinator/GUI admission writes its full raw `vm_stat`, memory-pressure level, `hw.memsize`, swap usage, parsed counters and disk facts before asserting any limit. Each entered phase also records a return sample and requires normal pressure. These are boundary observations, not continuous RSS monitoring or measured process peaks. The original timeouts, signal handling and independent process/GUI closure still govern failure and cancellation.

Disk admission is unchanged: the cold build reserves the original 1.5 GiB build growth plus an explicit additional 1 GiB for fresh dependency mirrors/checkouts, 4 GiB OS disk margin and 0.5 GiB ordinary margin. The fresh-dependency allowance is a declared budget, not an observed peak or warm-cache claim. The native phase reserves its original 256 MiB only after authenticating this run's actual build.

The before/after owned allocation is recorded and checked. It is not called a measured transient peak. No shared Mac, signing material, product publishing, paid runner, cache service or artifact-storage action is used. The original logs and small JSON receipts are emitted into the existing Actions log for the root operator to retain.

This resource-profile successor is source only until the root operator reviews, pushes and watches one actual run. No compiler or native pass is claimed by these source changes.
