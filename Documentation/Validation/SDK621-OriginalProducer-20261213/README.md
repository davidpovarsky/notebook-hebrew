# Original SDK621 producer

The Notebook full20 consumer had four native source-input mismatches against the published SDK catalog. Four later published catalogs were compared and do not match all16 inputs at the original locked SDK621 source.

The unchanged original producer workflow was dispatched once against621ab8ce82f122063c0c879219cfa1b1d93fd229, using its sdk_native_locked_inputs selection and original dispatch guard. All25 inputs are explicit. TestFlight, runtime release publication and unrelated full validation are disabled. The actual run is49130204942; this receipt records its start and does not claim completion.

Preparation, original native export and RuntimeCore gates subsequently passed; full workflow completion, original publication/readback, catalog integration and the full20 consumer check are still required. Prepared artifacts alone do not authorize publication.

The publisher will remain the original workflow_call at the exact same source commit, with its successful-run, source-input, full-catalog and immutable-download verification intact. A dedicated caller is being prepared separately because the reusable publisher is not registered for dispatch on the default branch. No shared Mac allocation or Hanlin product source modification was made.
