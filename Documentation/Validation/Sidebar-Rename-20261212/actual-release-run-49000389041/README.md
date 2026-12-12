# Exact release candidate Sidebar validation

Source: 6cb65d7d70bb8aeca235afa1932c117d862cbc3c, direct parent fae81f7f7a22e3ffdeb2509c756f5f39cb9fbb5f.
CI: 5a9d599edbacbfa8d7d5b7c050e45d9d035a8b3d; run 49000389041; job 150715462400.

The original five AppKit Sidebar rename cases passed once each: 5 PASS, 0 FAIL, 0 SKIP, 0 extra.
All 395 actual source inputs and the four original dependency pins remained unchanged.
The build's actual executable was reused for discovery and test-without-building.
The original independent closure records both GUI jobs absent, two empty process samples,
the local lock available, no cleanup signals and next allocation zero.

The original38 emitted evidence files and raw GitHub log are preserved without reformatting.
ACCEPTANCE.json is a separate reconciliation. This is scoped acceptance of the exact P2
release candidate, not whole-application, iOS, MiniApps or native59 acceptance.
The earlier accepted baseline comparison remains valid and was not rerun.
Final integration and release remain with PRO-02.
