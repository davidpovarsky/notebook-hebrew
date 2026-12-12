# Notebook Torah preparation configuration

This source leaf connects Notebook's existing Torah contribution to the original Hanlin preparation phase. Previously, Notebook supplied the source-scoped contributor after the original native catalog already contained the legacy read and search aliases. The contributor correctly refused those collisions. The new configuration selects the original contribution before Hanlin freezes that catalog.

## Source change

The leaf is based on Notebook `3cf412b029096683e97e4bf7f0fb6e935770941d`.

`NotebookHanlinApplicationPolicy.configuration(hostServices:)` now constructs the original `HanlinApplicationToolPreparation` and passes it to the original `HanlinApplicationConfiguration`. Construction is throwing, and the existing Application startup catch already handles a failure. The actual supplied host-services factory, local app/account/workspace policy, original store/runtime selection and credentials remain unchanged.

One static method in `NotebookHanlinTorahContribution` obtains the original `HanlinTorahToolSchema.declaration(for:)` values for read, search and cite. It supplies these exact two replacement identities:

| Original logical identity | Authenticated origin |
| --- | --- |
| `native.system / torah_get_section` | Original `TorahGetSectionTool`, registered without a source app |
| `native.system / torah_search_text` | Original `TorahSearchTextTool`, registered without a source app |

The original `NativeToolCatalogEntry` defaults `sourceAppID` to nil. Ordinary `register(_:sourceApp:)` retains that value when no app is supplied, and `NativeToolCanonicalShadowAdapter` maps the entry to `native.system`. These identities come from the original producer code, not a namespace guessed from the Notebook source.

The existing runtime contribution is byte-identical after removing the new static method. Its catalog still performs original duplicate checks. Actual registry/provider availability, network policy, source validation, capability restrictions, consent and invocation validation continue to govern execution. No quote declaration or writer is supplied, and no shared-write or issuer authority is created.

## Required producer composition

The required original API is published at Hanlin `6c22428d78e5df7a0c16c4755d5e75a8a014eba7`, tree `31d236e27acf080b41004d8ef3f33945310694a7`, whose parent is `53b1c4d4f8ef155fa7553cf06a0471e94ba2e0aa`:

- `HanlinApplicationConfiguration.toolPreparation`
- `HanlinApplicationToolPreparation.init(declarations:replacingNativeToolIDs:)`
- `HanlinTorahToolSchema.declaration(for:)`
- The original configured catalog, request, child-scope, refresh and host-contribution composition accompanying that API.

This candidate is not equivalent to the current SDK6f1/206d vector. Main/Core must supply the coherent producer composition before product adoption and actual Application compilation. This leaf does not change an SDK pin, package manifest, generated project, lock, Application implementation, service scope or retirement behavior.

The existing Core handoff `msg-6347b3477b35465e8f43a8d464dabdd0` requests that coherent composition. The authenticated producer inputs and exact Git/SHA-256 identities are recorded in `PRODUCER-INPUTS.json`.

## One focused regression

`NotebookHanlinIntegrationTests.NotebookHanlinToolPreparationTests/testProductionPolicySelectsOriginalTorahContributorBeforeCatalogFreeze` uses the actual Notebook policy, original schema declarations, original `TorahGetSectionTool`, `TorahSearchTextTool`, `TorahGetLinksTool`, and original `HanlinCanonicalToolAuthority`.

It verifies the exact original read/search identities are replaced, all three configured routes use the original contribution backend and original schema bytes, the unrelated links route is unchanged, and no quote route appears. Omitting the replacement metadata still produces the original alias collision. Configuration must not invoke its host-services callback.

The test creates no Application context, model container, Session, registry, provider or grant. It performs no provider call. It requires the original testable full `AI_Hanlin` target on iOS; a reduced SDK or the macOS native15 package route cannot qualify it. Existing Integration test sources are unchanged.

## Verification status

Source comparison and staged whitespace checks completed. Removing the exact static-method insertion reproduces the original contribution bytes, and all 18 other existing Integration package inputs are unchanged.

Compilation, execution and the new one-case acceptance are **NOT_RUN**. Source review does not establish the full Application preparation/refresh or runtime permission gate. Historical Session15, Workspace11/14, the separate declaration2 acceptance and native15 remain distinct scopes.
