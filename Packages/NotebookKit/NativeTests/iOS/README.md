# Original UIKit reload retirement acceptance

Status: SOURCE ONLY — four materially new cases NOT_RUN.

This isolated successor uses exact product2a3ad789e022124a1b7ff75d588f42dbda95638d and the original accepted UIKit3 host/fixture49242d1e686dcbbac8c66f11ff94db9f5a34ece6. The app, PBX project, shared scheme, four pins and all five accepted method bodies are unchanged. Historical UIKit2/3 source instructions, receipts and actual acceptance remain separate. No new application host, store or runtime is introduced.

The new cases mount the original NotebookEditorView and NotebookEditorEmbeddedContentHost in one real foreground UIKit window. A supplied UIView lifetime probe records actual make/dismantle calls. Explicit activation uses the original native button accessibilityActivate action through the public UIKit element tree; refused/missing/ambiguous action is a test failure, with no direct-callback fallback. Apple documents this public activation method at https://developer.apple.com/documentation/objectivec/nsobject-swift.class/accessibilityactivate().

The three content cases cover supported same-ID reload, public same-byte controller.load without an edited event, and a synchronous activation callback that reloads before mounting. The fourth covers the materially changed UIKit native keepingPlace path when the final original load delegate reenters. It must not apply the superseded scroll mapping. The original in-memory storage fixture rejects every write.

Only the four selectors in INPUTS.json are planned. Existing UIKit2 and rich-export3 are not rerun or recounted. Native compile and execution remain required. This does not accept external owner/session/ACL/receipt/drain, shared writes, a MiniApps runtime, physical iPad, background operation or a full combined product.
