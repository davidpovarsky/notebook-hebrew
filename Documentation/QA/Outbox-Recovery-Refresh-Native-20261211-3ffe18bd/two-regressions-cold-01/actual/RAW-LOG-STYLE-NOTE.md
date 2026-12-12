# Raw compiler log preservation

The original native.log contains11 compiler-rendered blank source lines with trailing spaces and ANSI escapes. These bytes are retained unchanged at SHA2566fb81d9564313fa4d1d256ecb918731c6a98df68635dfa581b4e2b5070a2d5e0. The initial all-file diff whitespace check reported those lines; it did not find a product, test or receipt defect. The final whitespace check covers the other staged files and excludes only this exact raw log. No global Git configuration or log bytes were changed.
