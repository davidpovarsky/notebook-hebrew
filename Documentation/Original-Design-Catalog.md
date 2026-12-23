# Original Design Catalogue

<div dir="rtl">

**תקציר.** המסמך מתאר את העיצוב של Notebook המקורי כפי שהוא כתוב בקוד, בגרסה הנעוצה למטה. הוא נועד לכך שכל שינוי ממשק בפורק העברי יישאר נאמן למקור.

- **הכלל:** משתמשים ברכיב המקורי. רכיב מתוצרת עצמית מותר רק כשאין רכיב מקורי מתאים, ואז מסמנים אותו ומנמקים.
- **לפני שינוי:** מאתרים את הרכיב בטבלה (פרק 7), את המידות והצבעים (פרקים 2 עד 5) ואת המסך (פרק 8).
- **אחרי שינוי:** עוברים על רשימת הבדיקה (פרק 11). שם גם כתוב אילו התאמות RTL מותרות.
- **RTL במקור חלקי:** רק תוכן העניינים ותאי הטבלה קובעים כיוון לפי הטקסט. סימון רשימות, ציטוטים, כותרות וכרטיסים מצויר במקור מצד שמאל.
- **המסמך אינו מתאר את הפורק.** הבדלים קיימים בפורק לא נבדקו כאן.

</div>

## 1. How to use this

**Pinned source:** `lukaskaibel/notebook` at `705a1d3e8ebe10676b71d6c1a0a3528ed53cfa81`, version 1.4.0 (`Config/Shared.xcconfig:4`), deployment targets iOS 27.0 and macOS 27.0 (`Notebook.xcodeproj/project.pbxproj:663`, `:664`), iPhone and iPad (`:747`).

**Citations.** All paths are relative to the root of the *upstream* repository at that commit; line numbers in the fork differ. `NK/` stands for `Packages/NotebookKit/Sources/NotebookKit/`. A bare `:<line>` refers to the last file named before it in the same paragraph, bullet or table row.

**Values.** Sizes are points. Colours are sRGB hex, light / dark. "System" means the code asks for a system style and the exact value is Apple's, not the app's. "Computed" means worked out here from a formula in the code.

**Rules**

1. Reuse the original component, with its own parameters. Do not rebuild one that looks similar.
2. Build your own UI only where the original has none. Compose it from original tokens (`Theme`, `HomeStyle`, `MenuMetrics`), label it in code as fork-only, and state in the comment which original components were considered and why none fits.
3. Never hard-code a colour, radius or font that has a token here.
4. Platform differences are deliberate: do not carry Mac metrics to iOS or the reverse.
5. If this document and the pinned source disagree, the source wins; fix this document.

**Refresh on an upstream sync**

1. `git diff --stat <old SHA> <new SHA> -- Packages/NotebookKit/Sources/NotebookKit Notebook NotebookWidgets NotebookShare NotebookQuickLook NotebookThumbnail README.md`
2. Read the diffs of the files cited here, starting with `Theme`, `EditorStyle`, `HomeSections`, `MenuEntry`, `MarkdownStyler`, `NotebookLayoutManager`, `WritingBar` and `NotebookSettings`.
3. Re-check every citation in the changed files: line numbers move even when values do not.
4. Search for new `struct …: View`, `UIView`, `NSView` types and add them to section 7.
5. Update the SHA and version above in the same commit.

## 2. Typography

### 2.1 Editor text

| Item | Value | Source |
|---|---|---|
| Typefaces offered | San Francisco (default), New York, Rounded, Monospaced; system designs, no bundled font | `NK/UI/NotebookSettings.swift:17`, `:18`, `:19`, `:20`, `:72` |
| Body size | 15 Mac, 17 iOS; adjustable 12 to 24 | `NK/UI/NotebookSettings.swift:74`, `:77`, `:82` |
| Dynamic Type | iOS multiplies the chosen size by a text scale; Mac scale is 1 | `NK/Editor/EditorStyle.swift:42`, `:44`, `:89` |
| Line spacing | Compact 1.42, Normal 1.6 (default), Relaxed 1.85, times the font size, rounded | `NK/UI/NotebookSettings.swift:52`, `:53`, `:54`, `:79`; `NK/Editor/EditorStyle.swift:45` |
| Line width | Narrow 580, Medium 700 (default), Wide 880 | `NK/UI/NotebookSettings.swift:65`, `:66`, `:67`, `:80` |
| Paragraph spacing | 0 before, 2 after; fixed line height with text centred in the line | `NK/Editor/EditorStyle.swift:172`, `:173`, `:180`, `:212` |
| Code block font | System monospaced, body × 0.87 rounded; line height code size × spacing × 0.96, rounded down | `NK/Editor/EditorStyle.swift:46`, `:47`, `:82` |
| Inline code | System monospaced, × 0.88 of the surrounding text; semibold inside bold text | `NK/Editor/MarkdownStyler.swift:669` |
| Bold | Body text becomes **semibold**, text already semibold becomes heavy, monospaced becomes bold | `NK/Editor/EditorStyle.swift:222`, `:224` |
| List numbers | Monospaced digits | `NK/Editor/MarkdownStyler.swift:303` |
| Display maths | 19 at the default body size, scales with it | `NK/Editor/EditorStyle.swift:49` |
| Footnote definition | System 13, line height 20 | `NK/Editor/MarkdownStyler.swift:203`, `:204` |
| Footnote reference | System 11 medium, raised 9 | `NK/Editor/MarkdownStyler.swift:717` |
| Super/subscript | × 0.75; offset +6 / −2 | `NK/Editor/MarkdownStyler.swift:726`, `:727` |

**Headings.** Scale is relative to body (`NK/Editor/EditorStyle.swift:139`, `:140`, `:141`, `:142`), weight bold for level 1 and semibold below (`:147`), line height scaled by body size and spacing (`:157`), spacing before from `:162`, 4 after (`NK/Editor/MarkdownStyler.swift:170`). The first line of a note gets no space before (`:166`).

| Level | Factor | Mac 15 pt (computed) | iOS 17 pt (computed) | Line height Mac / iOS, Normal (computed) | Before |
|---|---|---|---|---|---|
| 1 | 28/15 | 28 bold | 32 bold | 36 / 41 | 18 |
| 2 | 22/15 | 22 semibold | 25 semibold | 30 / 34 | 14 |
| 3 | 18/15 | 18 semibold | 20 semibold | 26 / 29 | 10 |
| 4 to 6 | 16/15 | 16 semibold | 18 semibold | 24 / 27 | 8 |

**Note title.** It is the file name, in its own field above the text, not a heading in the Markdown.

- iOS: body × 2, bold, placeholder "Untitled" (`NK/Editor/MarkdownTextView+UIKit.swift:93`, `:95`). Line under it: 13 scaled as footnote (`:84`).
- Mac: 30 bold (`NK/Editor/MarkdownTextView.swift:71`). Line under it: 12.5 (`:47`).

**Style names in menus and the Format panel** are set in their own style: 1 + (heading scale − 1) × 0.75 of the row's size (`NK/Editor/EditorStyle.swift:133`).

### 2.2 User-adjustable type settings

Settings › Text, in this order: Font, Size, Line spacing, Line width (hidden on iPhone), Edit tables as Markdown, Preview (`NK/UI/SettingsForms.swift:14`, `:22`, `:31`, `:36`, `:47`, `:57`). The size command in the menus calls `changeTextSize` (`NK/UI/NotebookSettings.swift:338`).

### 2.3 UI text by component

| Component | Style | Source |
|---|---|---|
| Mac general UI | 13 regular / medium / semibold; small 12; tiny 11 | `NK/UI/Theme.swift:145`, `:146`, `:147`, `:148`, `:150` |
| Mac menu row, section title, keys | 13; 11 semibold; 12 | `NK/UI/Menus/MenuEntry.swift:259`, `:260` |
| Mac sidebar row, header, count | 13; 11 semibold; 12 monospaced digits | `NK/UI/SidebarController.swift:1571`, `:1410`, `:1581` |
| Home tile count | Mac `title3`, iOS `title2`; rounded bold | `NK/UI/HomeSections.swift:87`, `:93` |
| Home tile name | Mac `callout`, iOS `subheadline`; semibold | `NK/UI/HomeSections.swift:88`, `:94` |
| Recent card | name `callout` / `subheadline` semibold; place `caption` secondary | `NK/UI/HomeSections.swift:166`, `:185` |
| iOS file row | body name (system), `subheadline` secondary detail | `NK/UI/iOS/FileRows.swift:42` |
| To-do row | title 14 Mac / 17 iOS; notes 12.5 / 15; meta 12 / 14 | `NK/UI/TodosView.swift:245`, `:246`, `:247`, `:256`, `:257`, `:258` |
| To-do section header | 15 Mac / 19 iOS | `NK/UI/TodosView.swift:244`, `:255` |
| Palette | field 19; section 11 semibold; row 14; snippet 12 | `NK/UI/CommandPalette.swift:75`, `:168`, `:230` |
| Format panel | heading `title2` bold; style row 15; tool symbols 18 medium | `NK/Editor/FormatPanel.swift:37`, `:69`, `:106` |
| Mac toolbar title | 13 semibold, at most 220 wide | `NK/UI/MainView.swift:118` |
| Welcome | iOS `largeTitle` bold; Mac 32 bold, body 15 | `NK/UI/iOS/TouchScene.swift:212`; `NK/UI/MainView.swift:333`, `:336` |
| Copied capsule | `callout` medium | `NK/UI/CopiedCapsule.swift:14` |
| Table | body × 0.93, header semibold | `NK/Render/TableModel.swift:37`, `:38` |

## 3. Colour

Every app colour is a light/dark pair made by `NSColor(light:dark:)` (`NK/UI/Theme.swift:89`; `UIColor` on iOS). Use the token, not the hex.

### 3.1 Theme tokens (`NK/UI/Theme.swift`)

| Token | Light | Dark | Line | Use |
|---|---|---|---|---|
| `panel` | system | system | `NK/UI/Theme.swift:12`, `:16` | text background (Mac), `systemBackground` (iOS) |
| `separator` | system | system | `NK/UI/Theme.swift:13`, `:17` | hairlines |
| `panelBorder` | E3E4E8 | 343437 | `NK/UI/Theme.swift:19` | panel edges |
| `card` / `cardBorder` | FFFFFF / E6E7EB | 262628 / 343437 | `NK/UI/Theme.swift:20`, `:21` | cards in notes, tables, rules |
| `hover` / `selected` / `control` | E8E9ED / E3E4E8 / E7E8EC | 2A2A2D / 303033 / 2A2A2D | `NK/UI/Theme.swift:22`, `:23`, `:24` | rows, quiet controls |
| `popover` / `popoverBorder` / `popoverSelected` | FFFFFF / DDDEE3 / EEEFF2 | 2A2A2C / 3A3A3D / 38383B | `NK/UI/Theme.swift:25`, `:26`, `:27` | popovers |
| `keycap` | D0D2D8 | 4A4A4E | `NK/UI/Theme.swift:28` | key labels |
| `text` | 1A1B1E | E8E9EB | `NK/UI/Theme.swift:30` | titles, headings |
| `textSecondary` | 5F636B | 9A9FA8 | `NK/UI/Theme.swift:31` | quotes, details |
| `textTertiary` | 6E727B | 7C818A | `NK/UI/Theme.swift:32` | bullets, numbers, done |
| `textBody` | 2E3035 | C9CCD1 | `NK/UI/Theme.swift:33` | note body |
| `faint` | A3A7AF | 5A5E66 | `NK/UI/Theme.swift:35` | Markdown marks, empty circles |
| `accent` | Mac: the user's system accent; iOS: 34508F | iOS: 93ABE3 | `NK/UI/Theme.swift:39`, `:43` | links, selection, checked |
| `positive` | 2F9B67 | 4CB782 | `NK/UI/Theme.swift:45` | tip, success |
| `warning` | B8791C | E5A84B | `NK/UI/Theme.swift:46` | warning, question |
| `red` | D64545 | EB6A6A | `NK/UI/Theme.swift:47` | destructive, danger |
| `blue` | 2F86B5 | 5AB0D8 | `NK/UI/Theme.swift:48` | |
| `purple` | 6E56CF | A08CF2 | `NK/UI/Theme.swift:49` | important, example |
| `code` / `codeBorder` / `inlineCode` | F5F5F7 / E8E8EB / EFEFF2 | 262628 / 313134 / 2E2E31 | `NK/UI/Theme.swift:51`, `:52`, `:53` | code |
| `tableHeader` / `tableStripe` | EDEEF2 / F4F5F8 | 333336 / 2A2A2D | `NK/UI/Theme.swift:54`, `:55` | tables |
| `highlight` | FCEFA1 | 6B5A12 | `NK/UI/Theme.swift:57` | `==text==` |
| `searchMark` | F0B429 at 38% | same | `NK/UI/Theme.swift:58` | find results |
| `menuText` / `Secondary` / `Tertiary` | 1D1D1F / 5E5E63 / 6E6E73 | F2F2F4 / AEAEB4 / 8E8E95 | `NK/UI/Theme.swift:63`, `:64`, `:65` | Mac glass menus |
| `menuHighlight` | accent 14% | accent 24% | `NK/UI/Theme.swift:67` | highlighted menu row |
| `menuBackdrop` | white 55% | 0.11 grey 62% | `NK/UI/Theme.swift:69` | under menu glass |
| `chip` / `chipHover` / `chipOpen` | 3.5 / 6 / 9% | 7.5 / 11 / 15% | `NK/UI/Theme.swift:73`, `:74`, `:75` | to-do editor chips |

The iOS accent and the widgets' accent come from `Notebook/Assets.xcassets/AccentColor.colorset/Contents.json` and the matching set in `NotebookWidgets`. On the Mac the app follows the system accent, so never assume blue.

### 3.2 Other palettes

- **Code tokens:** keyword 8B3FC8 / C792EA, string 2F8F5B / 8BD49C, comment `textTertiary`, number B86A12 / F0A05A, type 2F72B5 / 7FB5E8 (`NK/Render/CodeHighlighter.swift:16`, `:17`, `:18`, `:19`, `:20`).
- **PDF highlighter:** yellow FFE14D (default), green 9BE27A, blue 8CC8FF, pink FF9DC6, purple C9A6FF (`NK/UI/PDFHighlights.swift:17`, `:18`, `:19`, `:20`, `:21`). The last one picked is kept (`:28`).
- **Folder colours,** in order: red, orange, yellow, green, blue, purple, gray (`NK/Files/FolderIcon.swift:25`), mapped to system colours (`NK/UI/Workspace+FolderIcons.swift:79`). Files use the accent by default (`NK/Files/FileNode.swift:73`).
- **Favorites** tile: system orange (`NK/UI/HomeSections.swift:39`).
- **Mac drawing palette:** 1C1C1E, 2F6FDE, 2FA84F, F2C230, E5483E (`NK/Editor/DrawingCanvas+AppKit.swift:64`).
- **Paper:** ruling RGB .70 .78 .87, margin .93 .56 .56, dots .60 .65 .72 (`NK/Files/NotebookPaper.swift:168`, `:169`, `:170`).
- **Callouts:** section 9.
- **Version changes:** green and red tints of the line and the changed words (`NK/Editor/NotebookLayoutManager.swift:359`).

## 4. Layout metrics

### 4.1 Editor page

| Metric | iOS | Mac | Source |
|---|---|---|---|
| Side margin | 20 when narrower than 500, else at least 48, centred | at least 52, centred | `NK/Editor/MarkdownTextView+UIKit.swift:26`, `:33`; `NK/Editor/MarkdownTextView.swift:102` |
| Title top | 10 compact / 28 | 44 | `NK/Editor/MarkdownTextView+UIKit.swift:27`; `NK/Editor/MarkdownTextView.swift:21` |
| Title height, header height | sized to the text | 40, 112 | `NK/Editor/MarkdownTextView.swift:22`, `:23` |
| List indent per level | 24 | 24 | `NK/Editor/EditorStyle.swift:51` |
| Checkbox circle | body × 1.3 | body × 1.15 | `NK/Editor/EditorStyle.swift:56`, `:58` |
| Checkbox to text | circle + 10 | same | `NK/Editor/EditorStyle.swift:62` |
| Quote indent per level | 18 | 18 | `NK/Editor/EditorStyle.swift:63` |
| Code padding | 14 | 14 | `NK/Editor/EditorStyle.swift:64` |
| Block picture spacing | 6 before, 8 after | same | `NK/Editor/EditorStyle.swift:192` |
| Insertion point | system | 2 wide, radius 1 | `NK/Editor/MarkdownTextView.swift:238` |

### 4.2 Tiles, cards, sidebar

| Metric | iOS | Mac | Source |
|---|---|---|---|
| Tile radius / card radius | 20 / 20 | 10 / 12 | `NK/UI/HomeSections.swift:31`, `:32`, `:19`, `:20` |
| Picture in a card | 128 × 96, radius 12 | 104 × 78, radius 6 | `NK/UI/HomeSections.swift:34`, `:33`, `:23`, `:21` |
| Card padding | 8 | 6 | `NK/UI/HomeSections.swift:35`, `:26` |
| Spacing between tiles | 12 | 6 | `NK/UI/HomeSections.swift:41` |
| Tile padding, symbol circle | 12, 30 | 8, 24 | `NK/UI/HomeSections.swift:95`, `:91`, `:89`, `:85` |
| Sidebar column (min / ideal / max) | iPad 260 / 320 / 420 | 200 / 250 / 400 | `NK/UI/iOS/PadBrowser.swift:186`; `NK/UI/MainView.swift:43` |
| Inspector | iPad 220 / 260 / 360 | 200 / 200 / 360 | `NK/UI/iOS/PadBrowser.swift:207`; `NK/UI/DocumentPanels.swift:60` |
| Folder indent per level | iPhone home 28, Move sheet 18 | 14 | `NK/UI/iOS/PhoneHome.swift:116`; `NK/UI/iOS/FileRows.swift:349`; `NK/UI/SidebarController.swift:99` |
| Sidebar tiles row height | n/a | 74 | `NK/UI/SidebarController.swift:588` |
| Sidebar row label start | n/a | 32, icon centre 14.5 | `NK/UI/SidebarController.swift:1606`, `:1604` |
| Sidebar row height | system | system default row size | `NK/UI/SidebarController.swift:97` |
| Window | n/a | minimum 760 × 480, default 1280 × 820 | `NK/UI/MainView.swift:21`; `NK/UI/NotebookScene.swift:27` |

### 4.3 Menus, dropdowns, palette

- Mac glass menu (`NK/UI/Menus/MenuEntry.swift:259`, `:260`): width 272, row 30, icon column 16, gap 9, row padding 9, outer padding 6, search field 32, divider 11, radius 14, submenu indent 16, at most 640 high (`:246`). Rows set in a text style are 6 taller (`:328`).
- Dropdown radius 14 (`NK/UI/Dropdown.swift:24`), border `popoverBorder` 35% at 0.5 (`:64`).
- Palette: at most 640 wide, field 56, list at most 420, radius 24, rows at least 38 with radius 10 (`NK/UI/CommandPalette.swift:99`, `:87`, `:199`, `:101`, `:257`, `:258`).

### 4.4 Writing bar, Format panel, link suggestions

- Writing bar: height 48, tools 53 wide, spacing 8, 6 above, 12 to the keyboard, caret-tool spacing 6 (`NK/Editor/WritingBar.swift:9`, `:13`, `:14`, `:8`, `:10`, `:16`). Width is the available width − 24, at most 620 (`:19`). At most 2 caret tools (`:182`).
- Format panel: buttons and style capsules 46 high; group gap 10, inner gap 2 (`NK/Editor/FormatPanel.swift:72`, `:107`, `:90`, `:92`). iPad popover 460 wide (`NK/UI/iOS/DocumentScreen.swift:339`).
- Link suggestions: iOS rows 44, at most 380 wide, radius 18 (`NK/Editor/LinkSuggestionPanel+UIKit.swift:16`, `:24`, `:82`); Mac rows 24, width 340, radius 10 (`NK/Editor/LinkSuggestionPanel.swift:39`, `:40`, `:84`).

### 4.5 To-dos and pickers

- Mac: width 680, margin 52, header 30, indent 20 (`NK/UI/TodosView.swift:242`, `:243`, `:248`, `:251`). iOS: margin 20, header 30 (`:254`, `:259`). Row padding 9 (`:978`).
- Circle 18 Mac, 22 iOS scaled (`NK/UI/TodosView.swift:1309`, `:1312`).
- iOS swipe: button 75, gap 8, pill 59 × 42, card radius 18, full swipe at 55% (`NK/UI/iOS/TodoSwipe.swift:27`, `:29`, `:30`, `:43`, `:34`).
- Editor chips 26 high (`NK/UI/TodoEditor.swift:329`). Month cell 26 Mac / 40 iOS (`NK/UI/TodoSchedulePickers.swift:874`).
- Reminder form 340 wide on the Mac (`NK/UI/ReminderPicker.swift:121`); folder icon editor 344 (`NK/UI/FolderIconEditor.swift:75`).

### 4.6 Paper

A4 595 × 842, US Letter 612 × 792 (`NK/Files/NotebookPaper.swift:86`, `:87`). Line spacing 8 mm, grid 5 mm (`:104`, `:105`). Lined: 30 mm heading, margin line 25 mm from the **left** (`:178`, `:190`). Cornell: 25 mm heading, cue column is the **left** 30% (`:229`, `:231`).

## 5. Materials, shadows, motion, haptics

**Glass.** Liquid Glass is used for floating controls, not for content.

| Where | Source |
|---|---|
| Writing bar capsule, caret circles, hide-keyboard button | `NK/Editor/WritingBar.swift:411`, `:426`, `:530` |
| Format panel close button | `NK/Editor/FormatPanel.swift:44` |
| iOS link suggestions, radius 18 | `NK/Editor/LinkSuggestionPanel+UIKit.swift:82` |
| Mac menus and dropdowns (`NSGlassEffectView`) | `NK/UI/Dropdown.swift:338` |
| Palette, Copied capsule, drawing palette | `NK/UI/CommandPalette.swift:101`; `NK/UI/CopiedCapsule.swift:20`; `NK/UI/DrawingPalette.swift:66` |
| Prominent: Done, welcome button | `NK/UI/iOS/DocumentScreen.swift:199`; `NK/UI/iOS/TouchScene.swift:241` |
| Mac New Note circle | `NK/UI/MainView.swift:111` |
| To-do keyboard bar and typed pickers | `NK/UI/TodoEditor.swift:414`; `NK/UI/TodoSchedulePickers.swift:623` |

Other materials: Mac link suggestions use `NSVisualEffectView` (`NK/Editor/LinkSuggestionPanel.swift:79`); the dragged to-do uses `regularMaterial` (`NK/UI/TodosView.swift:1430`).

**Shadows** are rare: PDF page cells 18%, radius 3, y 1, none in dark (`NK/UI/iOS/PageOverview.swift:302`, `:358`); table delete button 18%, blur 4, y 1 (`NK/Render/TableModel.swift:552`); iOS suggestions 12%, radius 16, y 6 (`NK/Editor/LinkSuggestionPanel+UIKit.swift:83`); paper choice tiles 12%, radius 3, y 1 (`NK/UI/iOS/NewNoteChooser.swift:171`); a 40 wide edge shadow while swiping between notes on the Mac (`NK/UI/SwipeNavigation.swift:350`). Home tiles, cards and cards in notes have none.

**Motion**

| Name | Value | Source |
|---|---|---|
| `Theme.spring` | response 0.3, damping 0.82 | `NK/UI/Theme.swift:77` |
| `Theme.quick` | ease out 0.14 | `NK/UI/Theme.swift:78` |
| `keyboardBarSpring` | duration 0.32, bounce 0.16 | `NK/UI/Theme.swift:84` |
| Markdown marks appear and hide | 0.16 s | `NK/UI/Theme.swift:82`; `NK/Editor/MarkdownRevealAnimator.swift:98` |
| Text style change | 0.18 s | `NK/UI/Theme.swift:80`; `NK/Editor/MarkdownStyleAnimator.swift:114` |
| Palette | 0.26 / 0.86, background dims 18% | `NK/UI/CommandPalette.swift:554`, `:538` |
| Copied capsule | 0.35, bounce 0.2; shown 1.6 s | `NK/UI/CopiedCapsule.swift:76`, `:26` |
| Swipe between notes | 0.35 | `NK/UI/SwipeNavigation.swift:408` |
| To-do swipe | 0.32 / 0.88 | `NK/UI/iOS/TodoSwipe.swift:35` |
| iPad folder tree | `.snappy` | `NK/UI/iOS/PadBrowser.swift:351` |

Reduce Motion is honoured, e.g. `NK/Editor/WritingBar.swift:372`, `NK/UI/CopiedCapsule.swift:48`, `NK/UI/SwipeNavigation.swift:222`, `NK/UI/TodosView.swift:208`, `NK/Editor/MarkdownStyleAnimator.swift:51`. New motion must do the same.

**Haptics**

- Success when a to-do is ticked (`NK/UI/TodosView.swift:1353`).
- Selection change in table handles and editor choices (`NK/Editor/EditorController+Tables.swift:492`; `NK/Editor/EditorController+UIKit.swift:453`, `:481`).
- Medium impact at a full to-do swipe and when pulling adds a PDF page (`NK/UI/iOS/TodoSwipe.swift:75`; `NK/UI/iOS/PDFDrawing.swift:811`).
- Refusal: `beep()`, the system beep on the Mac and an error notification on iOS (`NK/Platform/Platform.swift:122`).

## 6. Icons

All UI icons are SF Symbols.

| Function | Symbols | Source |
|---|---|---|
| File kinds | `folder`, `doc.text`, `doc.richtext`, `photo`, `film`, `waveform`, `doc` | `NK/Files/FileNode.swift:48` |
| Note kinds | `text.alignleft` typed, `pencil.and.scribble` handwritten | `NK/Files/NotebookPaper.swift:44` |
| Paper | `doc`, `line.3.horizontal`, `squareshape.split.3x3`, `circle.grid.3x3`, `rectangle.split.1x2` | `NK/Files/NotebookPaper.swift:29` |
| Text styles | `textformat.size.larger` Title, `textformat.size` Heading, `textformat.size.smaller` Subheading, `text.alignleft` Body | `NK/Editor/FormatCommand.swift:38` |
| Inline formatting | `bold`, `italic`, `strikethrough`, `highlighter`, `chevron.left.forwardslash.chevron.right` Code, `link` | `NK/Editor/FormatCommand.swift:42` |
| Lists, blocks | `checklist`, `list.bullet`, `list.number`, `text.quote`, `increase.indent`, `decrease.indent`, `tablecells` | `NK/Editor/FormatCommand.swift:48` |
| Writing bar | `textformat` Format, `paperclip` Attach, `pencil.tip.crop.circle` Drawing, `arrow.uturn.backward` / `.forward` Undo / Redo, `bell` Remind Me; files are `folder` here | `NK/Editor/WritingBar.swift:119`, `:117` |
| Caret tools, besides the above | `arrow.up.right.square` Open Link, `arrow.right.to.line` Next Cell | `NK/Editor/WritingBar.swift:176` |
| Create | `square.and.pencil` note, `folder.badge.plus` folder, `plus.rectangle.on.folder` open a folder | `NK/UI/SidebarController.swift:892`, `:901`, `:893` |
| File actions | `pencil` Rename, `plus.square.on.square` Duplicate, `bell` Remind Me…, `star` / `star.slash` Favorites, `paintpalette` Customize, `eye.slash` / `eye` Hide / Unhide, `eye` Quick Look | `NK/UI/iOS/FileRows.swift:275`, `:277`, `:272`, `:280`, `:284`, `:288`, `:265` |
| Copy, share, remove | `doc.on.doc` Copy, `link` Copy Link, `square.and.arrow.up` Share, `minus.circle` Remove, `trash` Delete | `NK/UI/iOS/FileRows.swift:295`, `:298`, `:307`, `:313`; `NK/UI/iOS/DocumentScreen.swift:187` |
| Document menu | `magnifyingglass` Find, `list.bullet.indent` Outline, `clock.arrow.circlepath` Version History, `doc.richtext` PDF, `printer` Print, `ellipsis` More | `NK/UI/iOS/DocumentScreen.swift:237`, `:239`, `:241`, `:256`, `:257`, `:271` |
| Home tiles | `checklist` To-dos, `star.fill` Favorites | `NK/UI/HomeSections.swift:140`, `:146` |
| Attach | `photo.on.rectangle`, `camera`, `doc.viewfinder`, `paperclip` | `NK/UI/iOS/Attachments.swift:25` |
| Drawing tools (Mac) | `pencil.tip`, `pencil`, `highlighter`, `eraser` | `NK/Editor/DrawingCanvas+AppKit.swift:27` |
| To-do pills | `bell.fill` date with time, `calendar` date, `location.fill` place | `NK/Editor/EditorObject.swift:156`, `:160` |
| Links in notes | `doc.text`, `doc`, `plus` missing, `rectangle.on.rectangle` embed; `pencil.line` edits an address | `NK/Editor/NotebookLayoutManager.swift:493`, `:573` |
| Reschedule a to-do | `star` Today, `sunrise` Tomorrow, `sofa` This Weekend, `calendar` Next Week | `NK/UI/TodosView.swift:1157` |
| Reminder presets | `clock` Later Today, `moon` This Evening, `sunrise` Tomorrow | `NK/UI/ReminderPicker.swift:372` |
| Sidebar badges | `bell.fill`, `location.fill`, `icloud.and.arrow.down` | `NK/UI/SidebarController.swift:1756`, `:1759` |
| Mac settings tabs | `gearshape`, `textformat`, `sidebar.left`, `book.closed` | `NK/UI/NotebookScene.swift:327` |
| iPad outline | `sidebar.right` | `NK/UI/iOS/DocumentScreen.swift:208` |
| Back / Forward | iOS and Go menu `chevron.backward` / `.forward`; Mac toolbar `chevron.left` / `.right` | `NK/UI/iOS/DocumentScreen.swift:124`; `NK/UI/NotebookScene.swift:168`; `NK/UI/MainView.swift:92` |

**App icon.** A leather notebook in Icon Composer format: gradient fill with a dark variant, and the groups Ribbon, Band and Cover (`Notebook/AppIcon.icon/icon.json:5`, `:24`, `:43`, `:73`, `:103`). The standard drawing uses leather A8403F, ribbon E9B04A and a leather band (`NK/UI/NotebookIcon.swift:94`).

**Mac variants** (Settings › App Icon, `NK/UI/AppIconSettings.swift:7`):

- Leather: Oxblood A8403F, Cognac C98B4E, Tan D7A56B, Red E04A41, Plum 7E4A7A, Navy 405E9E, Forest 3F7D5D, Black 4A4C52 (`NK/UI/NotebookIcon.swift:104`).
- Ribbon: Gold E9B04A, Wine 7E1D22, Red D9443C, Cream F3E3C8, Navy 2B3E73, Green 2E6B4A (`NK/UI/NotebookIcon.swift:108`).
- Band: leather or white (`NK/UI/NotebookIcon.swift:75`).

No alternate icons for iOS were found.

## 7. Component inventory

P = iPhone, T = iPad, M = Mac.

### Menus and dropdowns

| Component | Source | On | Purpose; when to use | Key parameters |
|---|---|---|---|---|
| `MenuEntry` | `NK/UI/Menus/MenuEntry.swift:11` | P T M | The one model for every menu. Always describe a menu with it | `title, symbol, keys, checked, enabled, destructive, action` (`:61`); `submenu` (`:79`), `divider` (`:87`), `section` (`:90`) |
| `MenuContent` | `NK/UI/Menus/MenuEntry.swift:133` | P T M | Builder for entry lists | |
| `GlassMenu` | `NK/UI/Menus/GlassMenu+AppKit.swift:9` | M | Pop-up and right-click menu, with optional search | `show` at an event (`:11`) or a rect (`:18`) |
| `AppMenuButton` | `NK/UI/Menus/GlassMenu+AppKit.swift:698`; `NK/UI/Menus/SystemMenus+UIKit.swift:12` | P T M | Button that opens a menu: glass on Mac, system on iOS | entries, label |
| `appContextMenu` | `NK/UI/Menus/GlassMenu+AppKit.swift:606`; `NK/UI/Menus/SystemMenus+UIKit.swift:104` | P T M | Right-click or touch-and-hold menu on any view | entries |
| `HeaderMenuButton` | `NK/UI/Menus/SystemMenus+UIKit.swift:24` | P T | Menu on a section header | |
| `SharedMenus` | `NK/UI/Menus/SharedMenus.swift:38`, `:64` | P T M | Format and Move To lists. Reuse, do not retype | |
| `MoveToSubmenu` | `NK/UI/MoveToSubmenu.swift:8` | M | Searchable folder submenu | |
| `Dropdown`, `DropdownPanel` | `NK/UI/Dropdown.swift:10`, `:311` | M | Floating panel under a control, for content that is not a plain menu | placement (`:273`) |
| `SortByPicker` | `NK/UI/SortByPicker.swift:5` | P T M | File order: Name, Date Edited, Date Created | |

### Home, sidebar, rows, tiles, cards

| Component | Source | On | Purpose; when to use | Key parameters |
|---|---|---|---|---|
| `HomeStyle` | `NK/UI/HomeSections.swift:13` | P T M | Metrics for tiles and cards. Use for any new card | |
| `HomeTileLabel`, `HomeTileGrid` | `NK/UI/HomeSections.swift:77`, `:131` | all; T M | Count tiles (To-dos, Favorites); selected tile fills with its colour | symbol, colour, count, selected |
| `RecentCardLabel`, `RecentCardRow` | `NK/UI/HomeSections.swift:159`, `:205` | P T M | Recent files as cards in a row that scrolls sideways | |
| `RecentCardMenu` | `NK/UI/HomeSections.swift:338` | P T M | Menu of a recent card | |
| `FileThumbnailView` | `NK/UI/HomeSections.swift:353` | P T M | Any file thumbnail, 8% black border | |
| `HomeTiles`, `RecentCards`, `HomeFileRows`, `KeptFileRows` | `NK/UI/iOS/PhoneHome.swift:7`, `:48`, `:80`, `:173` | P | Sections of the iPhone home list | |
| `FileRow` | `NK/UI/iOS/FileRows.swift:7` | P T | A file or folder in a list | node, dimmed, detail |
| `FolderLoadingIndicator`, `UnreadableLocationRows` | `NK/UI/iOS/FileRows.swift:175`, `:191` | P T | Loading and no-access rows | |
| `SearchResultsList` | `NK/UI/iOS/FileRows.swift:369` | P T | Search results | |
| `FolderTree` | `NK/UI/iOS/PadBrowser.swift:337` | T | Folder tree in the sidebar | |
| `LocationHeader`, `HideFolderButton`, `ShowHiddenFolders` | `NK/UI/iOS/HiddenFolderControls.swift:48`, `:5`, `:21` | P T | Location header with menu; hidden folders | |
| `SidebarController` | `NK/UI/SidebarController.swift:66` | M | AppKit outline: search, tiles, Recent, locations | |
| `SidebarHeaderCell`, `SidebarFileCell`, `SidebarHostedCell` | `NK/UI/SidebarController.swift:1379`, `:1535`, `:1507` | M | Header with ••• and + on hover; file row; SwiftUI in a row | |
| `FavoritesPage` | `NK/UI/FavoritesPage.swift:8` | M | Favorites as a grid | |

### Forms, sheets, pickers, alerts, panels

| Component | Source | On | Purpose; when to use | Key parameters |
|---|---|---|---|---|
| `TextSettings`, `TodosSetting`, `SidebarSettings` | `NK/UI/SettingsForms.swift:7`, `:92`, `:109` | P T M | Shared settings sections. Add shared settings here | |
| `FileColorPicker`, `FileColorList` | `NK/UI/SettingsForms.swift:146`, `:194` | P T M | Colour per file kind | |
| `TouchSettings`, `WritingBarSettings` | `NK/UI/iOS/TouchScene.swift:287`, `:396` | P T | iOS settings sheet and bar editor | |
| `GeneralSettings` | `NK/UI/NotebookScene.swift:336` | M | General tab | |
| `DefaultFolderPopUp`, `DefaultFolderList` | `NK/UI/DefaultFolderPopUp.swift:9`; `NK/UI/iOS/DefaultFolderList.swift:6` | M; P T | Folder for new notes | |
| `MoveSheet`, `MoveToMenu` | `NK/UI/iOS/FileRows.swift:326`; `NK/UI/DocumentPanels.swift:12` | P T; M | Choose a folder | |
| `FileAlerts` | `NK/UI/iOS/FileRows.swift:440` | P T | All file alerts and sheets, attached once | |
| `NewNoteButton`, `NewNoteChooser` | `NK/UI/iOS/NewNoteChooser.swift:7`, `:65` | P T | New note; typed or paper chooser | |
| `ChoiceTile`, `PressedTileStyle` | `NK/UI/iOS/NewNoteChooser.swift:148`, `:185` | P T | Page-shaped choice, ratio 1.414 | |
| `ReminderForm` | `NK/UI/ReminderPicker.swift:39` | P T M | Remind Me… form | |
| `PlacePicker` | `NK/UI/PlacePicker.swift:8` | P T M | Place for a reminder | |
| `FolderIconEditor`, `ColorSwatch` | `NK/UI/FolderIconEditor.swift:10`, `:265` | P T M | Folder symbol, emoji and colour. Reuse the swatch for any colour choice | |
| `VersionsSheet`, `VersionHistorySheet`, `VersionRow` | `NK/UI/VersionViews.swift:166`, `:260`, `:139` | M; P T; all | Version history | |
| `CopiedCapsule` | `NK/UI/CopiedCapsule.swift:10` | P T M | The app's only toast: "Copied “X”" | |
| `CommandPalette`, `PaletteHost` | `NK/UI/CommandPalette.swift:45`, `:530` | P T M | Search and commands (⌘K) | |
| `ContextChip`, `Keycap` | `NK/UI/CommandPalette.swift:492`, `:510` | P T M | Scope chip; key label | |
| `EmptyState` | `NK/UI/DocumentPanels.swift:31` | T M | "No Note Open" | |
| `InspectorPanel`, `OutlinePanel`, `FileInfoPanel` | `NK/UI/DocumentPanels.swift:48`, `:66`, `:180` | M; all; all | Inspector on Mac and iPad, a sheet on iPhone | |
| `ReminderRow` | `NK/UI/DocumentPanels.swift:144` | P T M | Reminder above the outline | |
| `WaitingIndicator`, `NoteWaitingView` | `NK/UI/FileLoadingView.swift:126`, `:155` | P T M | iCloud download in progress | |
| `WelcomeView`, `TouchWelcomeView` | `NK/UI/MainView.swift:322`; `NK/UI/iOS/TouchScene.swift:197` | M; P T | First launch | |

### Editor, blocks, documents

| Component | Source | On | Purpose; when to use | Key parameters |
|---|---|---|---|---|
| `WritingBar`, `WritingBarView` | `NK/Editor/WritingBar.swift:206`, `:341` | P T | Tools over the keyboard. New editor actions become a `WritingTool` (`:57`) | |
| `HideKeyboardButton` | `NK/Editor/WritingBar.swift:518` | P T | Hides the keyboard | |
| `FormatPanelView`, `FormatInputView` | `NK/Editor/FormatPanel.swift:22`, `:125` | P T | Format panel; replaces the keyboard | |
| `TextStyleList` | `NK/Editor/FormatPanel.swift:195` | P T | Popover of the margin heading button | |
| `FormatCommand` | `NK/Editor/FormatCommand.swift:5` | P T M | Names and symbols of formatting commands | |
| `FormatMenu` | `NK/UI/MainView.swift:207`; `NK/UI/iOS/DocumentScreen.swift:322` | M; T | Toolbar Format | |
| `TableButton` | `NK/UI/TableButton.swift:5` | P T M | Insert a table | |
| `TableModel` | `NK/Render/TableModel.swift:258` | P T M | Draws tables, handles, add bars | overlay |
| `EditorObject`, `TodoPill`, `CalloutStyle` | `NK/Editor/EditorObject.swift:11`, `:148`, `:242` | P T M | Drawn objects in a note | |
| `SuggestionCard` | `NK/Editor/LinkSuggestionPanel+UIKit.swift:63` | P T | Note link suggestions; Mac panel at `NK/Editor/LinkSuggestionPanel.swift:31` | |
| `CodeCopyButton` | `NK/Editor/EditorController+CodeCopy.swift:80` | M | Copies a code block on hover | |
| `DrawingToggle`, `DrawingPalette` | `NK/UI/DrawingPalette.swift:6`, `:19` | M | Drawing in a note; iOS uses `DrawingButton` (`NK/UI/iOS/DocumentScreen.swift:420`) | |
| `AttachmentMenu` | `NK/UI/iOS/Attachments.swift:171` | P T | Photo, camera, scan, file | |
| `PDFFileView`, `NotebookPDFView` | `NK/UI/PDFFileView.swift:7`; `NK/UI/PDFHighlights.swift:173` | all; M | PDF reading; text selection and highlighting on the Mac | |
| `PageOverview` | `NK/UI/iOS/PageOverview.swift:9` | P T | All pages grid | |
| `PageAdder`, `PDFEditing` | `NK/UI/iOS/PDFDrawing.swift:1161`, `:1261` | P T | Pull to add a page; drawing on PDFs | |
| `PDFAddMenu`, `PDFPageMenu` | `NK/UI/iOS/DocumentScreen.swift:346`, `:369` | P T | PDF toolbar menus | |
| `Markup` | `NK/UI/iOS/Markup.swift:10` | P T | System markup of pictures | |
| `PictureFileView`, `VideoFileView`, `QuickLookView` | `NK/UI/PictureFileView.swift:9` (Mac), `NK/UI/FileViews+UIKit.swift:36` (iOS); `NK/UI/VideoFileView.swift:7`; `NK/UI/FileViews+UIKit.swift:9` | all; all; P T | Other files | |

### To-dos

| Component | Source | On | Purpose; when to use |
|---|---|---|---|
| `TodosView` | `NK/UI/TodosView.swift:10` | P T M | All to-dos by date |
| `TodoRowView`, `TodoCircle` | `NK/UI/TodosView.swift:893`, `:1302` | P T M | Row and its circle. Never draw another checkbox |
| `NewTodoButton`, `TodosFolderChip` | `NK/UI/TodosView.swift:817`, `:1383` | P T M | Add; folder filter |
| `TodoEditBar`, `TodoChip`, `TodoKeyboardBar` | `NK/UI/TodoEditor.swift:236`, `:317`, `:385` | M; all; P T | Editing a to-do in place |
| `TodoDatePicker`, `TodoTimePicker`, `TodoPlaceDropdown`, `MonthGrid` | `NK/UI/TodoSchedulePickers.swift:9`, `:76`, `:133`, `:858` | P T M | Typed date, time and place pickers |
| `CalendarPanel` | `NK/UI/CalendarPanel.swift:8` | M | Month in the To-dos inspector |
| `TodoSwipe` | `NK/UI/iOS/TodoSwipe.swift:9` | P T | Swipe to delete |

### Widgets and extensions

| Component | Source | On | Notes |
|---|---|---|---|
| New Note widget | `NotebookWidgets/NewNoteWidget.swift:7` | P T M | Small; iOS also Lock Screen (`:20`, `:22`). Icon 48 (`:103`), pencil `title2` semibold (`:107`), name `title3` bold (`:114`) |
| New Note control | `NotebookWidgets/NewNoteControl.swift:6` | system surfaces | Control Center control |
| Note widget | `NotebookWidgets/NoteWidget.swift:8` | P T M | One note's text at 11 to 13 (`:128`), title 15 / 18 bold (`:138`) |
| To-dos widget "Today" | `NotebookWidgets/TodosWidget.swift:9` | P T M | 3 / 4 / 10 rows (`:122`), count 34 bold rounded (`:131`), "Nothing to do" (`:232`) |
| Share | `NotebookShare/ShareView.swift:7` | P T M | iOS Cancel / Save (`:29`); Mac 420 wide (`:57`) |
| Quick Look, thumbnails | `NotebookQuickLook/PreviewViewController.swift`, `NotebookThumbnail/ThumbnailProvider.swift` | P T M | Notes rendered as in the app |

## 8. Screen map

**iPhone** (`TouchRootView` chooses the phone layout when compact, `NK/UI/iOS/TouchScene.swift:40`): `NavigationStack` (`NK/UI/iOS/PhoneBrowser.swift:40`).

- **Home** "Notebook" (`NK/UI/iOS/PhoneBrowser.swift:164`): tiles, recents, locations, kept files, Open Folder / Open File (`:185`); ••• menu (`:222`); bottom bar New Folder, search, New Note (`:241`).
- **Folder** (`NK/UI/iOS/PhoneBrowser.swift:307`): rows with swipes and menus; empty text "No Notes" (`:368`).
- **Favorites** (`NK/UI/iOS/PhoneHome.swift:199`) and **To-dos** (`NK/UI/TodosView.swift:10`).
- **Document** (`NK/UI/iOS/DocumentScreen.swift:7`): Share, •••, Done; bottom bar Checklist, Attach, Drawing, New Note (`:213`); outline as a medium/large sheet (`:30`).

**iPad:** `NavigationSplitView` (`NK/UI/iOS/PadBrowser.swift:150`). Sidebar `PadSidebar` (`:219`); detail is To-dos, Favorites, a document or `EmptyState` (`:188`); outline in a trailing inspector (`:207`). Document toolbar: Back, Forward, New Note leading (`NK/UI/iOS/DocumentScreen.swift:122`, `:133`); Format, Checklist, Table, Attach, Drawing centred (`:140`); Share, •••, Done, Outline trailing (`:187`). PDFs swap in All Pages, Add, Page, Draw (`:169`).

**Mac:** one window with sidebar, detail and inspector (`NK/UI/MainView.swift:33`), unified toolbar (`NK/UI/NotebookScene.swift:26`). Toolbar: Back, Forward (`NK/UI/MainView.swift:92`), New Note (`:102`), title (`:118`), Format, Checklist, Table, Attach, Drawing (`:134`), Share and ••• (`:169`). Files can open in windows of their own (`NK/UI/FileWindow.swift:10`). Welcome shows until a folder is open (`NK/UI/MainView.swift:322`).

**Settings**

| Mac window, 540 × 460 (`NK/UI/NotebookScene.swift:332`) | iOS sheet (`NK/UI/iOS/TouchScene.swift:287`) |
|---|---|
| General: Folders, Notes, Search (`NK/UI/NotebookScene.swift:341`, `:356`, `:378`) | Folders |
| Text | Notes: Text, Files, Writing Bar, Default Folder, Delete Notes Left Empty, Ask Before Deleting Notes |
| Sidebar | Show To-dos |
| App Icon | New Notes: New Note, Paper, Page Size |
| | Search: Indexed, Find Text in Pictures |
| | Rate; Version; Acknowledgements |

**Defaults** (`NK/UI/NotebookSettings.swift`): show only notes off `:249`, dim other files off `:250`, folders first on `:251`, edit tables as Markdown off `:256`, find text in pictures on `:257`, delete empty notes on `:258`, ask before deleting on `:260`, lined paper `:262`, show to-dos on `:264`, heading marks in the margin `:289`.

## 9. Editor rendering

The editor is a live preview: Markdown marks are hidden and show in `faint` next to the caret. `NK/Editor/MarkdownStyler.swift` sets attributes; `NK/Editor/NotebookLayoutManager.swift` draws shapes. In this section "Styler" and "Layout" mean those files.

| Block | Look | Source |
|---|---|---|
| Heading | `text` colour, table in 2.1. With the caret on it, a tag "H1" sits in the margin 34 left of the line: 24 × 18, radius 5, 10.5 bold on `control` | `NK/Editor/MarkdownStyler.swift:163`; `NK/Editor/NotebookLayoutManager.swift:397`, `:403` |
| Heading level button (iOS) | Same tag as a button when the side margin is at least 44; opens `TextStyleList` | `NK/Editor/EditorController+UIKit.swift:233`, `:240` |
| Bullet list | 5.5 mark in `textTertiary`: dot, ring, square by level; 3 after | `NK/Editor/NotebookLayoutManager.swift:468`, `:472`; `NK/Editor/MarkdownStyler.swift:298` |
| Numbered list | The typed number in `textTertiary`, digits of equal width | `NK/Editor/MarkdownStyler.swift:275` |
| Checkbox | A **circle**. To do: 1.5 ring in `faint`. Done: filled accent with a cut-out tick. In progress: accent ring, **right** half filled. Cancelled: `faint` with a cross | `NK/Editor/NotebookLayoutManager.swift:734`, `:755`, `:762` |
| Checkbox text | Done: `textTertiary`, **not** struck through. Cancelled: also struck through | `NK/Editor/MarkdownStyler.swift:292`, `:294` |
| To-do date or place | Capsule, system medium at 0.8 of body (at least 11), accent on a 12 / 18% tint; overdue system red; done grey | `NK/Editor/EditorObject.swift:171`; `NK/Editor/NotebookLayoutManager.swift:702`, `:711` |
| Quote | `textSecondary`; bar 3 wide, radius 1.5, at the left of each level | `NK/Editor/MarkdownStyler.swift:188`; `NK/Editor/NotebookLayoutManager.swift:489` |
| Code block | `code` fill, 1 pt `codeBorder`, radius 8, 8 before and 10 after; fences hidden until edited; language 11 medium in the **top right** | `NK/Editor/NotebookLayoutManager.swift:842`, `:850`, `:852`; `NK/Editor/MarkdownStyler.swift:350`, `:366` |
| Inline code | `inlineCode` fill, radius 4, 3 beyond the text each side | `NK/Editor/NotebookLayoutManager.swift:865`, `:867` |
| Table | `card` fill, radius 8, header `tableHeader`, every other row `tableStripe`, only columns ruled, 1 pt border; cell padding 12 × 7 | `NK/Render/TableModel.swift:261`, `:271`, `:274`, `:297`, `:318`, `:36` |
| Table editing | Typed in the grid. Focused cell: 2 pt accent ring, radius 4. Three-dot handles: column at the top, row at the **left**; add bars at the **right** and bottom | `NK/Render/TableModel.swift:322`, `:488`, `:494`, `:500`, `:506` |
| Table as Markdown | Monospaced source, line height 22, when the setting is on or rows do not fit the grid | `NK/Editor/MarkdownStyler.swift:387`, `:403` |
| Callout | Type colour at 9 / 14%, radius 8, no border or bar; 16 padding; symbol 14 semibold; title semibold in the type colour | `NK/Editor/NotebookLayoutManager.swift:859`, `:562`; `NK/Editor/MarkdownStyler.swift:449`, `:472` |
| Divider | 1 pt `cardBorder`, 4 before and 6 after | `NK/Editor/NotebookLayoutManager.swift:525`; `NK/Editor/MarkdownStyler.swift:201` |
| Link | Accent, **no underline**; a small pencil after it edits the address | `NK/Editor/MarkdownStyler.swift:674`, `:681` |
| Bare address | Accent with a 35% underline | `NK/Editor/MarkdownStyler.swift:688` |
| Note link `[[…]]` | Chip 22 high, radius 5, icon in front, medium weight, accent on 12 / 18%; missing note: dashed outline and plus | `NK/Editor/NotebookLayoutManager.swift:871`, `:874`, `:878` |
| Embedded note | Card 116 high, radius 10, title 14 semibold, then its first 4 non-empty lines run together at 13 | `NK/Editor/NotebookLayoutManager.swift:235`, `:669`, `:678`, `:686`, `:693` |
| File card | At most 440 × 68, radius 10; 40-wide thumbnail at the left; title 14 semibold; type badge 10.5 bold; size and date 12.5 | `NK/Editor/NotebookLayoutManager.swift:233`, `:627`, `:633`, `:645`, `:654`, `:664` |
| Picture | Fits the width, at most 560 high, radius 8; inline 1.4 × the font, radius 3 | `NK/Editor/NotebookLayoutManager.swift:223`, `:224`, `:217`, `:505` |
| Drawing | As wide as the text | `NK/Editor/NotebookLayoutManager.swift:231` |
| Maths block | Centred, 10 above and below | `NK/Editor/NotebookLayoutManager.swift:548`, `:549` |
| Inline maths | 1.08 × the font, on the baseline | `NK/Editor/NotebookLayoutManager.swift:555` |
| Mermaid | Theme colours, scaled to the width; 120 high while drawing, 64 on failure | `NK/Editor/NotebookLayoutManager.swift:245`, `:250`, `:248` |
| Front matter | Folds to a pill "N properties", 26 high, radius 7, 12 medium | `NK/Editor/NotebookLayoutManager.swift:590`, `:592`, `:298` |
| Strikethrough, comment | `textTertiary`, struck; `textTertiary`, italic | `NK/Editor/MarkdownStyler.swift:660`, `:210` |
| Highlight | `highlight` fill, radius 3.5, 2 beyond the text | `NK/Editor/NotebookLayoutManager.swift:888`, `:890` |
| Selected block | Accent 16% fill and 2 pt accent ring, radius 8 | `NK/Editor/NotebookLayoutManager.swift:600`, `:603` |
| Placeholder | `code` fill, radius 8, symbol and 13 pt `textTertiary` text | `NK/Editor/NotebookLayoutManager.swift:719` |

**Callout types** (`NK/Editor/EditorObject.swift`): colours `:245` to `:250`, symbols `:256` to `:268`; without a title the type's name is shown with a capital (`:273`).

| Types | Colour | Symbol |
|---|---|---|
| tip, hint | `positive` | `lightbulb` |
| success, check, done | `positive` | `checkmark.circle` |
| important | `purple` | `exclamationmark.bubble` |
| abstract, summary, tldr | `purple` | `list.bullet.rectangle` |
| example | `purple` | `list.bullet` |
| warning, attention | `warning` | `exclamationmark.triangle` |
| caution | `warning` | `exclamationmark.octagon` |
| danger, error | `red` | `exclamationmark.octagon` |
| failure, fail, missing | `red` | `xmark.circle` |
| bug | `red` | `ladybug` |
| question, help, faq | `warning` | `questionmark.circle` |
| quote, cite | accent | `quote.opening` |
| sidebar | `textSecondary` | `sidebar.right` |
| anything else | accent | `info.circle` |

**Messages in notes:** "Picture not found: …" (`NK/Editor/NotebookLayoutManager.swift:611`), "Not found" (`:648`), "This note doesn't exist yet. Click to create it." (`:680`), "Mermaid diagram couldn't be drawn. Click to edit it." (`:540`), "Drawing diagram…" (`:542`), "This formula couldn't be read. Click to edit it." (`:551`).

## 10. Interaction conventions

**Swipes (iOS).** File rows: trailing Delete (red), Move (indigo) (`NK/UI/iOS/PhoneBrowser.swift:331`, `:335`); leading Favorite (orange), Hide (gray) for folders (`:341`, `:346`). Favorites page: Unfavorite, orange (`NK/UI/iOS/PhoneHome.swift:220`). To-dos: delete, own implementation (`NK/UI/iOS/TodoSwipe.swift:9`).

**Other gestures** are listed in `README.md:985` onwards: swipe from the edge to go back, touch and hold for menus, pull to refresh, pull past the last PDF page to add one, shake to undo in To-dos, touch and hold the writing bar to edit it, drag down to hide the keyboard. The back swipe starts at the left edge upstream (`README.md:987`). Mac swipes between notes use `PageSwiper` (`NK/UI/SwipeNavigation.swift:13`).

**Keyboard shortcuts** (full list `README.md:881` to `README.md:983`; menu key labels `NK/UI/Menus/SharedMenus.swift:10`)

| Group | Shortcuts |
|---|---|
| Files | ⌘N new, ⇧⌘N folder, ⌥⌘N handwritten (iPad), ⌘D duplicate, ⇧⌘C copy the file, ⌘O open a file or folder (on iPad, Open File), ⌥⌘E PDF, ⌘P print |
| Find and go | ⌘K palette, ⌥⌘F search, ⌘F / ⇧⌘F find / replace, ⌘G / ⇧⌘G next / previous, ⇧⌘R To-dos, ⌘[ / ⌘] back and forward |
| View | ⌃⌘S sidebar, ⌃⌘I outline (beside To-dos, the month), ⇧⌘. hidden folders, ⌘+ / ⌘− / ⌘0 text size, ⌘, settings |
| Inline | ⌘B, ⌘I, ⇧⌘X strikethrough, ⌃⌘H highlight, ⌘E code, ⌘L link |
| Style | ⇧⌘T title, ⇧⌘H heading, ⇧⌘J subheading, ⇧⌘B body |
| Lists | ⇧⌘L checklist, ⇧⌘U mark as checked, ⇧⌘7 bullets, ⇧⌘9 numbers, ⌘' quote, ⇧⌘A attach, Tab / ⇧Tab nest, ⌥⌘] / ⌥⌘[ indent |
| Tables | ⌥⌘T insert, ⌥⌘arrows add, ⌥⌘⌫ delete row, ⌃⌘⌫ delete column |

**Menu order.** Groups separated by dividers: create, then look at or organise, then copy and share, then the destructive item last and red.

- Mac sidebar row (`NK/UI/SidebarController.swift:900`): New Note in “X”, New Folder | Show To-dos, Open in New Window, Quick Look, Remind Me…, Rename, Move To, Duplicate, Add to Favorites, Customize Folder…, Hide Folder | Copy “X”, Copy Link, Show in Finder | Move to Trash.
- iOS file (`NK/UI/iOS/FileRows.swift:245`): New Note, New Handwritten Note, New Folder | Quick Look | Show To-dos, Remind Me…, Rename, Move To, Duplicate, Add to Favorites, Customize Folder…, Hide Folder | Copy, Copy Link, Share | Delete.
- Mac document ••• (`NK/UI/MainView.swift:221`): Favorites, Remind Me… | Rename, Move To, Duplicate | Copy File, Copy Link, Show in Finder | Export As, Print… | Move to Trash.
- iOS document ••• (`NK/UI/iOS/DocumentScreen.swift:234`): Find in Note, Outline, Version History | Favorites, Remind Me…, Rename, Move To, Duplicate | Copy, Copy Link, Export as PDF, Print | Delete.
- To-do (`NK/UI/TodosView.swift:1157`): Move to Note…, Open Note | Today, Tomorrow, This Weekend, Next Week, Remind Me…, Remove Date | states | Delete.
- Table column, row, table (`NK/Editor/EditorController+Tables.swift:666`, `:687`, `:698`).
- Format (`NK/UI/Menus/SharedMenus.swift:38`): styles | inline and link | lists.

**Copy**

- Commands and menu items in Title Case, verb first. "…" only when more input follows (Rename has none, Remind Me… has). File names in curly quotes.
- iOS settings use Title Case ("Delete Notes Left Empty", `NK/UI/iOS/TouchScene.swift:327`); Mac settings use sentence case ("Delete notes left empty", `NK/UI/NotebookScene.swift:369`).
- Alerts ask a short question with the file's name and say how to undo: "Move “X” to the Trash?" / "You can put it back with Undo, or from the Trash in the Finder." (`NK/UI/Workspace+AskBeforeTrash.swift:52`); iOS "Delete “X”?" (`NK/UI/iOS/FileRows.swift:540`).
- Empty states: a short title, "No Favorites" (`NK/UI/FavoritesPage.swift:42`), "No Note Open" (`NK/UI/DocumentPanels.swift:34`), "No Outline" (`:79`), and one plain sentence on what to do. No exclamation marks, no jokes.
- Conflicts: "Keep Both", "Keep This Version", "Use the Other Version" (`NK/UI/iOS/TouchScene.swift:60`).
- To-do sections: Overdue, Today, Tomorrow, Next 7 Days, Later, No Date (`NK/Index/TodoList.swift:359`).
- Upstream ships in English only (`README.md:1045`).

## 11. Review checklist for a fork UI change

**Origin**

- [ ] The original component was looked up in section 7 and reused with its own parameters.
- [ ] Anything self-made is labelled fork-only in code, with the reason and the originals considered.
- [ ] Menus are `MenuEntry` lists; toasts are `CopiedCapsule`; checkboxes are `TodoCircle` or the editor's; colour choices use `ColorSwatch`.

**Look**

- [ ] Colours, fonts, radii and spacing come from the tokens in sections 2 to 5; checked in light and dark.
- [ ] The accent is `Theme.accent`, checked on a Mac with an accent other than blue.
- [ ] Glass only on floating controls; no new shadows on cards.
- [ ] Symbols match section 6; the same function keeps the same symbol.

**Behaviour**

- [ ] Item placed in the existing menu order; destructive last and red, with the upstream confirmation.
- [ ] Mac, iPad and iPhone each keep their own layout and wording style.
- [ ] Dynamic Type, Reduce Motion and VoiceOver labels work; haptics only for the cases in section 5.
- [ ] Settings go in the matching existing section and keep upstream defaults.

**RTL adaptations allowed**

Upstream says Hebrew and Arabic paragraphs still run from the left, with list marks and checkboxes there too (`README.md:1025`). Only the outline (`NK/UI/OutlineTextDirection.swift:5`) and table cells (`NK/Render/TableModel.swift:175`) follow the text's direction. These changes are allowed in the fork:

- [ ] `leading` / `trailing` instead of left / right. Mirror the position only; sizes, gaps and colours stay.
- [ ] `chevron.backward` / `.forward` instead of `chevron.left` / `.right`. Upstream has fixed ones at `NK/UI/MainView.swift:92`, `NK/UI/Menus/MenuEntry.swift:292`, `NK/UI/CalendarPanel.swift:59`, `NK/UI/TodoSchedulePickers.swift:509`, `:558`, `:899`, `NK/UI/iOS/PhoneHome.swift:125` and `NK/UI/SidebarController.swift:1475`.
- [ ] Leave the angle of `rotationEffect` as it is: SwiftUI mirrors the turn right to left. Changing it for Hebrew made the unfolded folder's chevron point up (seen in the simulator, 2026-12-23).
- [ ] Direction per paragraph from its first strong letter, as the outline does it. Code blocks, addresses and formulas stay left to right.
- [ ] Mirror what the editor draws at a fixed side, in RTL paragraphs only: heading tag (`NK/Editor/NotebookLayoutManager.swift:397`), bullet (`:469`), checkbox (`:484`), quote bar (`:489`), callout symbol (`:562`), front matter pill (`:590`), file card (`:633`), embedded note (`:677`), to-do pill (`:709`), link chip icon (`:499`).
- [ ] Mirror table column order, the row handle and the add-column bar together (`NK/Render/TableModel.swift:303`, `:494`, `:500`), with hit testing and "Add Column Left / Right" still matching what is seen.
- [ ] Mirror the direction of submenus (`NK/UI/Dropdown.swift:77`), of swipes (`NK/UI/iOS/TodoSwipe.swift:9`, `NK/UI/SwipeNavigation.swift:337`) and of edge gestures.
- [ ] The language label and copy button of a code block may stay on the right, because code stays left to right.
- [ ] Writing bar: upstream puts the caret tools at the left (`NK/Editor/WritingBar.swift:132`); in RTL they go to the leading side, in the same order from the edge.
- [ ] Hit areas, the caret and selection move with whatever is mirrored.

**Do not mirror** the tick, clock, media and brand symbols, drawings, pictures or PDF pages. Paper margins and the Cornell cue column (`NK/Files/NotebookPaper.swift:190`, `:231`) are drawn into the PDF: a right-hand version would be a new paper style, not a mirrored view. The half-filled "in progress" circle (`NK/Editor/NotebookLayoutManager.swift:762`) needs a product decision; whichever side is chosen, use it everywhere. These are recommendations of this document, not rules found upstream.

## 12. Known limits of this catalogue

- Read from source only; nothing was built or run, and no screenshots were compared.
- System-provided values (iOS row heights, glass, system colours, text style sizes) are named, not measured.
- Computed sizes assume default settings and standard Dynamic Type.
- No iOS alternate app icons were found, and no written upstream policy on copy; the copy rules above are observed patterns.
