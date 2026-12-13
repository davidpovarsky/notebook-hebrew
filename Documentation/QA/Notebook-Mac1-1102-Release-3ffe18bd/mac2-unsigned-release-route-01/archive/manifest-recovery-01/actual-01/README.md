# Exact control-manifest restoration

One original upload and one separately timed copy invocation completed. The original 235,475-byte manifest was uploaded with overwrite disabled; the worker used only the returned path and exact raw receipt. It exclusively created the missing `inputs/SOURCE-57f8ff69.json` with SHA-256 `731751dd3fadbc3e4ab129f932c213dec6fbd05f59b82f084b03385614361007`. New metadata was explicitly 0644/501:20/nlink1; no claim is made about recovering the previous inode or metadata.

The result is `EXACT_CONTROL_MANIFEST_RESTORED`, with one control-manifest write and zero product-source writes. Existing source-root identity, Git controls and previous failure were preserved; the uploaded file was unchanged. No 710-file product scan, build or Archive operation was run. The original Archive source guard is still required on any separately authorized future attempt.

The independent receipt records two complete empty seven-PID/seven-group observations, all four locks free and the managed lease absent. The direct aggregate is FULL, with its own two complete empty child-group observations and natural observer exit0. The provider succeeded0 within the single120-second deadline. Upload, new target and control receipts share the unchanged16MiB ceiling. Retained files are not reported as freed.

Original raw bytes and complete logs are preserved. The direct dispatched source and command are exact held provider-input bytes; the worker source was separately read from its persisted file. The aggregate raw file is decoded losslessly from the natural provider terminal and linked to its persisted receipt. This record grants no retry or Archive successor.
