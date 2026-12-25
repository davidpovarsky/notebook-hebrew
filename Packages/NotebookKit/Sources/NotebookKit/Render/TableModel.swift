#if os(macOS)
import AppKit
#else
import UIKit
#endif
import NotesRichImport

/// A Markdown table, ready to draw: the cells as styled text and, for each, where its Markdown is, so a click on a
/// cell can put the caret in it.
@MainActor
final class TableModel {
    let rows: [[NSAttributedString]]
    let alignments: [TableAlignment]
    /// For each drawn row (the header first), the ranges of its cells in the note.
    let cellRanges: [[NSRange]]
    let signature: String
    /// How wide the columns are relative to each other, as AsciiDoc's `cols` says; empty to fit them to their text.
    let weights: [CGFloat]
    /// The first row is a header, tinted. AsciiDoc tables may have none.
    let hasHeader: Bool
    private let cellLayouts: [[CellLayout]]

    private struct CellLayout {
        let top: CGFloat
        let right: CGFloat
        let bottom: CGFloat
        let left: CGFloat
        let verticalAlignment: String

        @MainActor init(_ style: RichMarkdownStyle? = nil) {
            top = style?.cellPaddingTop.map { CGFloat($0) } ?? TableModel.padding.height
            right = style?.cellPaddingRight.map { CGFloat($0) } ?? TableModel.padding.width
            bottom = style?.cellPaddingBottom.map { CGFloat($0) } ?? TableModel.padding.height
            left = style?.cellPaddingLeft.map { CGFloat($0) } ?? TableModel.padding.width
            verticalAlignment = style?.cellVerticalAlignment ?? "top"
        }
    }

    private static func cellLayout(in source: String) -> CellLayout {
        let units = Array(source.utf16)
        for span in InlineParser.spans(in: units, range: NSRange(location: 0, length: units.count)) {
            if case .richStyle(let style) = span.kind,
               style.cellPaddingTop != nil || style.cellPaddingRight != nil ||
               style.cellPaddingBottom != nil || style.cellPaddingLeft != nil ||
               style.cellVerticalAlignment != nil {
                return CellLayout(style)
            }
        }
        return CellLayout()
    }

    private func cellLayout(row: Int, column: Int) -> CellLayout {
        cellLayouts[safe: row]?[safe: column] ?? CellLayout()
    }

    /// Typed in as a grid (a Markdown table whose rows all have its columns): for each drawn row and column, where
    /// its text is in the note, or for an empty cell where typing goes, and for each place in that text the place in
    /// what the cell shows. Empty for other tables.
    let contents: [[NSRange]]
    let maps: [[[Int]]]
    /// The cell the caret is in, while the table is typed in.
    let focus: Focus?

    struct Focus: Equatable {
        var row: Int
        var column: Int
        /// The spans of the cell whose marks show, relative to its text: those next to the caret, with a keyboard.
        var revealing: [NSRange] = []
    }

    static let padding = CGSize(width: 12, height: 7)
    static var font: NSFont { EditorStyle.face((EditorStyle.bodySize * 0.93).rounded()) }
    static var headerFont: NSFont { EditorStyle.face((EditorStyle.bodySize * 0.93).rounded(), weight: .semibold) }

    init(text: NSString, lines: [MarkdownLine], alignments: [TableAlignment], focus: Focus? = nil) {
        let units = text.units(of: lines)
        var rows: [[NSAttributedString]] = []
        var ranges: [[NSRange]] = []
        var contents: [[NSRange]] = []
        var maps: [[[Int]]] = []
        var signature = ""
        var cellLayouts: [[CellLayout]] = []
        let grid = Self.fitsGrid(units, lines: lines, columns: alignments.count)
        var headerless = false
        for line in lines where line.kind != .tableDelimiter {
            let slots = MarkdownParser.tableSlots(units, line.range)
            let cells = MarkdownParser.tableCells(units, line.range)
            if rows.isEmpty, let first = cells.first {
                let source = Array(text.substring(with: first).utf16)
                headerless = InlineParser.spans(in: source, range: NSRange(location: 0, length: source.count)).contains {
                    if case .richStyle(let style) = $0.kind { return style.tableHeaderless == true }
                    return false
                }
            }
            let isHeader = line.kind == .tableHeader && !headerless
            let rowIndex = rows.count
            var row: [NSAttributedString] = []
            var rowMaps: [[Int]] = []
            var layouts: [CellLayout] = []
            for index in 0..<alignments.count {
                let source = index < cells.count ? text.substring(with: cells[index]) : ""
                let revealing = focus.flatMap { $0.row == rowIndex && $0.column == index ? $0.revealing : nil } ?? []
                let rendered = InlineRenderer.renderMapped(source, font: isHeader ? Self.headerFont : Self.font,
                                                           color: isHeader ? Theme.text : Theme.textBody, revealing: revealing)
                row.append(rendered.shown)
                rowMaps.append(rendered.map)
                layouts.append(Self.cellLayout(in: source))
            }
            rows.append(row)
            ranges.append(cells)
            cellLayouts.append(layouts)
            if grid {
                contents.append(zip(slots, cells).map { slot, cell in Self.content(of: cell, in: slot, units) })
                maps.append(rowMaps)
            }
            signature += text.substring(with: line.range) + "\n"
        }
        self.rows = Self.aligned(rows, columns: alignments)
        self.alignments = alignments
        self.cellRanges = ranges
        self.cellLayouts = cellLayouts
        self.contents = contents
        self.maps = maps
        self.focus = grid ? focus : nil
        self.signature = signature + (focus.map { "\($0.row),\($0.column),\($0.revealing)" } ?? "")
        weights = []
        hasHeader = !headerless
    }

    /// Whether a table is typed in as a grid: every row has as many cells as the table has columns. A row with more
    /// would lose the cells the grid can't show, one with fewer has nowhere for what is typed in the rest: such a
    /// table shows its Markdown, as all of them do with Settings › Text › Edit tables as Markdown.
    /// A row being written by hand, its closing pipe still to come where the header has one, shows its Markdown too.
    nonisolated static func fitsGrid(_ units: [UInt16], lines: [MarkdownLine], columns: Int) -> Bool {
        guard let first = lines.first else { return false }
        let closed = MarkdownParser.tableHasClosingPipe(units, first.range)
        return lines.allSatisfy {
            MarkdownParser.tableSlots(units, $0.range).count == columns &&
            MarkdownParser.tableHasClosingPipe(units, $0.range) == closed
        }
    }

    /// Where a cell's text is, or in an empty cell where typing goes: after the space that follows the pipe, as Tab
    /// leaves it.
    nonisolated static func content(of cell: NSRange, in slot: NSRange, _ units: [UInt16]) -> NSRange {
        guard cell.length == 0 else { return cell }
        return NSRange(location: slot.length > 0 && units[slot.location] == 32 ? slot.location + 1 : slot.location, length: 0)
    }

    /// An AsciiDoc table (`|===`), its lines from its attributes to its closing delimiter: cells may run over lines
    /// and span columns, and `cols` sets how wide the columns are.
    init(asciidoc text: NSString, lines: [MarkdownLine], alignments: [TableAlignment]) {
        let units = text.units(of: lines)
        let attributes = lines.filter { $0.kind == .markup }.compactMap { line -> String? in
            let trimmed = text.substring(with: line.range).trimmingCharacters(in: .whitespaces)
            return trimmed.hasPrefix("[") && trimmed.hasSuffix("]") ? String(trimmed.dropFirst().dropLast()) : nil
        }
        let spec = AsciiDocTable.Spec(attributes: attributes)
        let delimiters = lines.indices.filter { lines[$0].kind == .tableDelimiter }
        let open = delimiters.first ?? 0
        let close = delimiters.count > 1 ? delimiters[delimiters.count - 1] : lines.count
        let separator = lines.indices.contains(open) && lines[open].range.length > 0 ? units[lines[open].range.location] : 124
        let columns = max(1, alignments.count)
        let found = AsciiDocTable.rows(units, lines: lines, inner: (open + 1)..<max(open + 1, close), separator: separator, columns: columns)
        let header = lines.contains { $0.kind == .tableHeader }
        var rows: [[NSAttributedString]] = []
        var ranges: [[NSRange]] = []
        for (index, row) in found.enumerated() {
            let isHeader = header && index == 0
            var drawn: [NSAttributedString] = []
            var cells: [NSRange] = []
            for cell in row.cells {
                // Lines of a cell run on as one paragraph; a blank line between them starts another.
                let source = text.substring(with: cell.range)
                    .replacingOccurrences(of: #"\n[ \t]*\n"#, with: "\u{2029}", options: .regularExpression)
                    .replacingOccurrences(of: "\n", with: " ")
                    .replacingOccurrences(of: "\u{2029}", with: "\n")
                    .replacingOccurrences(of: "\\" + String(UnicodeScalar(separator)!), with: String(UnicodeScalar(separator)!))
                drawn.append(InlineRenderer.render(source, font: isHeader ? Self.headerFont : Self.font, color: isHeader ? Theme.text : Theme.textBody, syntax: .asciidoc))
                cells.append(cell.range)
                for _ in 1..<max(1, cell.span) {
                    drawn.append(NSAttributedString())
                    cells.append(NSRange(location: cell.range.upperBound, length: 0))
                }
            }
            if drawn.count < columns {
                drawn += Array(repeating: NSAttributedString(), count: columns - drawn.count)
                cells += Array(repeating: NSRange(location: row.cells.last?.range.upperBound ?? 0, length: 0), count: columns - cells.count)
            }
            rows.append(Array(drawn.prefix(columns)))
            ranges.append(Array(cells.prefix(columns)))
        }
        if rows.isEmpty {
            rows = [Array(repeating: NSAttributedString(), count: columns)]
            ranges = [Array(repeating: NSRange(location: lines.first?.range.location ?? 0, length: 0), count: columns)]
        }
        self.rows = Self.aligned(rows, columns: alignments)
        self.alignments = Array((alignments + Array(repeating: .leading, count: columns)).prefix(columns))
        cellRanges = ranges
        cellLayouts = []
        contents = []
        maps = []
        focus = nil
        signature = lines.map { text.substring(with: $0.range) }.joined(separator: "\n")
        weights = spec.weights.count == columns ? spec.weights.map { CGFloat($0) } : []
        hasHeader = header
    }

    struct Layout {
        var columnWidths: [CGFloat]
        var rowHeights: [CGFloat]
        var size: CGSize
    }

    /// TextKit positions each paragraph inside its cell, including right-to-left and mixed-direction text. Drawing and
    /// caret hit testing share this exact paragraph style and the same full-width text container.
    private static func aligned(_ rows: [[NSAttributedString]], columns: [TableAlignment]) -> [[NSAttributedString]] {
        rows.map { row in
            row.enumerated().map { column, text in
                let result = NSMutableAttributedString(attributedString: text)
                let imported = result.length > 0 ? result.attribute(.paragraphStyle, at: 0, effectiveRange: nil) as? NSParagraphStyle : nil
                let style = imported?.mutableCopy() as? NSMutableParagraphStyle ?? NSMutableParagraphStyle()
                if imported == nil {
                    style.baseWritingDirection = .natural
                    switch columns[safe: column] ?? .leading {
                    case .leading: style.alignment = .natural
                    case .center: style.alignment = .center
                    case .trailing: style.alignment = .right
                    }
                }
                if result.length > 0 { result.addAttribute(.paragraphStyle, value: style, range: NSRange(location: 0, length: result.length)) }
                return result
            }
        }
    }

    /// Layouts made, by the width they were made for: layout asks for the page's width and drawing for the table's
    /// own, so one alone was made again on every frame the table is in.
    private var cachedLayouts: [(width: CGFloat, layout: Layout)] = []

    /// Columns as wide as their widest cell; when that is wider than the page, wide columns give up room first and
    /// their text wraps.
    func layout(maxWidth: CGFloat) -> Layout {
        if let cached = cachedLayouts.first(where: { abs($0.width - maxWidth) < 0.5 }) { return cached.layout }
        let columns = alignments.count
        var natural = Array(repeating: CGFloat(40), count: columns)
        var minimums = Array(repeating: CGFloat(72), count: columns)
        for (rowIndex, row) in rows.enumerated() {
            for (index, cell) in row.enumerated() where index < columns {
                let insets = cellLayout(row: rowIndex, column: index)
                let horizontal = insets.left + insets.right
                let width = ceil(cell.boundingRect(with: CGSize(width: 10_000, height: 1_000), options: [.usesLineFragmentOrigin], context: nil).width)
                natural[index] = max(natural[index], width + horizontal, horizontal + 10)
                minimums[index] = max(minimums[index], horizontal + 10)
            }
        }
        var widths = natural
        let total = natural.reduce(0, +)
        if weights.count == columns, columns > 0 {
            // Keep a usable cell even when the table must extend past a narrow page.
            let minimum: CGFloat = 56
            let available = max(maxWidth, minimum * CGFloat(columns))
            let sum = weights.reduce(0, +)
            widths = weights.map { max(minimum, floor(available * $0 / max(1, sum))) }
            var excess = widths.reduce(0, +) - available
            while excess > 0.5 {
                let shrinkable = widths.indices.filter { widths[$0] > minimum }
                guard !shrinkable.isEmpty else { break }
                let share = excess / CGFloat(shrinkable.count)
                for index in shrinkable {
                    let cut = min(share, widths[index] - minimum)
                    widths[index] -= cut
                    excess -= cut
                }
            }
        } else if total > maxWidth {
            var excess = total - maxWidth
            while excess > 0.5 {
                let shrinkable = widths.indices.filter { widths[$0] > minimums[$0] }
                guard !shrinkable.isEmpty else { break }
                let share = excess / CGFloat(shrinkable.count)
                for index in shrinkable {
                    let cut = min(share, widths[index] - minimums[index])
                    widths[index] -= cut
                    excess -= cut
                }
            }
        }
        var heights: [CGFloat] = []
        for (rowIndex, row) in rows.enumerated() {
            var height: CGFloat = 0
            for (index, cell) in row.enumerated() where index < columns {
                let insets = cellLayout(row: rowIndex, column: index)
                let textWidth = widths[index] - insets.left - insets.right
                let rect = cell.boundingRect(with: CGSize(width: max(10, textWidth), height: 10_000), options: [.usesLineFragmentOrigin, .usesFontLeading], context: nil)
                height = max(height, max(ceil(rect.height), 18) + insets.top + insets.bottom)
            }
            heights.append(height)
        }
        let layout = Layout(columnWidths: widths, rowHeights: heights, size: CGSize(width: ceil(widths.reduce(0, +)), height: ceil(heights.reduce(0, +))))
        cachedLayouts.append((maxWidth, layout))
        if cachedLayouts.count > 4 { cachedLayouts.removeFirst() }
        return layout
    }

    /// What is drawn over a table while it is typed in, beyond the cell the caret is in: the text selected in its cell
    /// (the Mac's; UIKit draws its own), a row or column picked by its handle, and the + along its edges while the
    /// pointer is over it.
    struct Overlay {
        var selection: NSRange?
        var selectionColor: NSColor = Theme.accent.withAlphaComponent(0.25)
        var band: TableBand?
        /// What Delete, pressed again, takes: tinted red, with a button that deletes it, named by `deleteTitle`.
        var deleting: TableDeletion?
        var deleteTitle = ""
        var showsAdd = false
        var showsHandles = true
        /// The Mac's text view keeps its text from the margin, where half of the row's handle is: it draws that one
        /// itself, over the text (`drawRowHandle`).
        var drawsRowHandle = true
    }

    func draw(in rect: CGRect, overlay: Overlay = Overlay()) {
        let layout = layout(maxWidth: rect.width)
        let frame = CGRect(origin: rect.origin, size: layout.size)
        let outline = NSBezierPath(roundedRect: frame.insetBy(dx: 0.5, dy: 0.5), xRadius: 8, yRadius: 8)
        Theme.card.setFill()
        outline.fill()

        NSGraphicsContext.saveGraphicsState()
        outline.addClip()
        // A tinted header and every other row striped; only the columns are ruled.
        var y = frame.minY
        for (index, height) in layout.rowHeights.enumerated() {
            if index == 0, hasHeader {
                Theme.tableHeader.setFill()
                CGRect(x: frame.minX, y: y, width: frame.width, height: height).fill()
            } else if index % 2 == (hasHeader ? 0 : 1) {
                Theme.tableStripe.setFill()
                CGRect(x: frame.minX, y: y, width: frame.width, height: height).fill()
            }
            y += height
        }
        if let band = overlay.band {
            Theme.accent.withAlphaComponent(0.12).setFill()
            switch band {
            case .row(let row): if let cell = cellFrame(row: row, column: 0, in: rect) { CGRect(x: frame.minX, y: cell.minY, width: frame.width, height: cell.height).fill() }
            case .column(let column): if let cell = cellFrame(row: 0, column: column, in: rect) { CGRect(x: cell.minX, y: frame.minY, width: cell.width, height: frame.height).fill() }
            }
        }
        if let deleting = overlay.deleting, let area = area(of: deleting, in: rect) {
            Self.deleteColor.withAlphaComponent(0.1).setFill()
            area.fill()
        }
        if let selection = overlay.selection {
            overlay.selectionColor.setFill()
            for box in selectionBoxes(for: selection, in: rect) { box.fill() }
        }
        Theme.cardBorder.setFill()
        var x = frame.minX
        for (index, width) in layout.columnWidths.enumerated() {
            if index > 0 { CGRect(x: x, y: frame.minY, width: 1, height: frame.height).fill() }
            x += width
        }

        for (rowIndex, row) in rows.enumerated() {
            for (index, cell) in row.enumerated() where index < layout.columnWidths.count {
                if let textFrame = textFrame(row: rowIndex, column: index, in: rect) {
                    cell.draw(with: textFrame, options: [.usesLineFragmentOrigin, .usesFontLeading], context: nil)
                }
            }
        }
        NSGraphicsContext.restoreGraphicsState()

        Theme.cardBorder.setStroke()
        outline.lineWidth = 1
        outline.stroke()

        if let focus, let cell = cellFrame(row: focus.row, column: focus.column, in: rect) {
            // The cell you type in, ringed as a field you type in is; its corner rounded where the table's is.
            let ring = NSBezierPath(roundedRect: cell.insetBy(dx: 1, dy: 1), xRadius: 4, yRadius: 4)
            ring.lineWidth = 2
            Theme.accent.setStroke()
            ring.stroke()
            if overlay.showsHandles {
                if let handle = columnHandleRect(in: rect) {
                    let marked = overlay.deleting == .column(focus.column) || overlay.deleting == .table
                    Self.drawHandle(in: handle, vertical: false, picked: overlay.band == .column(focus.column) || marked, deleting: marked)
                }
                if overlay.drawsRowHandle { drawRowHandle(in: rect, band: overlay.band, deleting: overlay.deleting) }
            }
        }
        if let deleting = overlay.deleting, let button = deleteButtonRect(deleting, title: overlay.deleteTitle, in: rect) {
            Self.drawDeleteButton(in: button, title: overlay.deleteTitle)
        }
        if overlay.showsAdd {
            for (bar, vertical) in [(addColumnRect(in: rect), true), (addRowRect(in: rect), false)] {
                Theme.tableStripe.blended(withFraction: 0.5, of: Theme.cardBorder)?.setFill()
                NSBezierPath(roundedRect: bar, xRadius: 4, yRadius: 4).fill()
                let side: CGFloat = 9
                let center = CGPoint(x: bar.midX, y: vertical ? min(bar.midY, bar.minY + 40) : bar.midY)
                Theme.textTertiary.setFill()
                CGRect(x: center.x - side / 2, y: center.y - 0.75, width: side, height: 1.5).fill()
                CGRect(x: center.x - 0.75, y: center.y - side / 2, width: 1.5, height: side).fill()
            }
        }
    }

    /// The handle across the left edge of the row the caret is in.
    func drawRowHandle(in rect: CGRect, band: TableBand?, deleting: TableDeletion? = nil) {
        guard let focus, let handle = rowHandleRect(in: rect) else { return }
        let marked = deleting == .row(focus.row) || deleting == .table
        Self.drawHandle(in: handle, vertical: true, picked: band == .row(focus.row) || marked, deleting: marked)
    }

    /// A handle: a capsule with three dots, across a column's top edge or a row's left one. Red while what it is for
    /// is marked to be deleted.
    static func drawHandle(in rect: CGRect, vertical: Bool, picked: Bool, deleting: Bool = false) {
        let capsule = NSBezierPath(roundedRect: rect, xRadius: min(rect.width, rect.height) / 2, yRadius: min(rect.width, rect.height) / 2)
        let tint = deleting ? deleteColor : Theme.accent
        (picked ? tint : Theme.card).setFill()
        capsule.fill()
        capsule.lineWidth = 1
        (picked ? tint : Theme.cardBorder.blended(withFraction: 0.3, of: Theme.textTertiary) ?? Theme.cardBorder).setStroke()
        capsule.stroke()
        (picked ? NSColor.white : Theme.textSecondary).setFill()
        for step in -1...1 {
            let center = vertical ? CGPoint(x: rect.midX, y: rect.midY + CGFloat(step) * 4.5) : CGPoint(x: rect.midX + CGFloat(step) * 4.5, y: rect.midY)
            NSBezierPath(ovalIn: CGRect(x: center.x - 1.25, y: center.y - 1.25, width: 2.5, height: 2.5)).fill()
        }
    }

    // MARK: - Typing in the grid

    /// Where a cell is, in a table drawn in `rect`.
    func cellFrame(row: Int, column: Int, in rect: CGRect) -> CGRect? {
        let layout = layout(maxWidth: rect.width)
        guard layout.rowHeights.indices.contains(row), layout.columnWidths.indices.contains(column) else { return nil }
        return CGRect(x: rect.minX + layout.columnWidths[..<column].reduce(0, +), y: rect.minY + layout.rowHeights[..<row].reduce(0, +),
                      width: layout.columnWidths[column], height: layout.rowHeights[row])
    }

    /// Where a cell's text is drawn: inside its padding. The cell's paragraph style lines it up in there (`aligned`).
    func textFrame(row: Int, column: Int, in rect: CGRect) -> CGRect? {
        guard let cell = cellFrame(row: row, column: column, in: rect) else { return nil }
        let insets = cellLayout(row: row, column: column)
        let width = max(10, cell.width - insets.left - insets.right)
        let availableHeight = max(0, cell.height - insets.top - insets.bottom)
        var offset: CGFloat = 0
        if insets.verticalAlignment != "top", let text = rows[safe: row]?[safe: column] {
            let measured = text.boundingRect(with: CGSize(width: width, height: 10_000),
                                             options: [.usesLineFragmentOrigin, .usesFontLeading], context: nil)
            let extra = max(0, availableHeight - max(ceil(measured.height), 18))
            offset = insets.verticalAlignment == "middle" ? extra / 2 : extra
        }
        return CGRect(x: cell.minX + insets.left, y: cell.minY + insets.top + offset,
                      width: width, height: availableHeight - offset)
    }

    /// The caret at a place in what a cell shows: as tall as its text, from above the letters to below them.
    func caretRect(row: Int, column: Int, at offset: Int, in rect: CGRect) -> CGRect? {
        guard let frame = textFrame(row: row, column: column, in: rect), let text = rows[safe: row]?[safe: column] else { return nil }
        #if !os(macOS)
        // Use UIKit's caret for this logical position, including its bidi affinity
        // and pixel rounding. The empty-cell fallback remains below.
        let place = min(max(0, offset), text.length)
        if text.length > 0, let caret = CellSelection.carets(text, width: frame.width, offsets: [place])[place] {
            return caret.offsetBy(dx: frame.minX, dy: frame.minY)
        }
        #endif
        let fallback = row == 0 && hasHeader ? Self.headerFont : Self.font
        return CellText.measure(text, width: frame.width) { layout, container in
            let length = text.length
            let place = min(max(0, offset), length)
            guard length > 0 else {
                // No letters to go by: the caret waits where the first one will appear, as its column is aligned.
                var x = frame.minX
                switch alignments[safe: column] ?? .leading {
                case .center: x = frame.midX
                case .trailing: x = frame.maxX
                case .leading: break
                }
                return Self.caret(x: x, baseline: frame.minY + layout.defaultBaselineOffsetFor(fallback), font: fallback)
            }
            let character = place < length ? place : length - 1
            let glyph = layout.glyphIndexForCharacter(at: character)
            let line = layout.lineFragmentRect(forGlyphAt: glyph, effectiveRange: nil)
            let location = layout.location(forGlyphAt: glyph)
            // TextKit's own caret places, which know the direction of every run: before the first letter of a
            // Hebrew word is at its right end.
            let point = layout.insertionPoint(forCharacterAt: character, at: place, in: container)
            let x = line.minX + (point?.x ?? location.x)
            let font = (text.attribute(.font, at: character, effectiveRange: nil) as? NSFont) ?? fallback
            return Self.caret(x: frame.minX + x, baseline: frame.minY + line.minY + location.y, font: font)
        }
    }

    private static func caret(x: CGFloat, baseline: CGFloat, font: NSFont) -> CGRect {
        CGRect(x: x, y: baseline - font.ascender - 1, width: 2, height: font.ascender - font.descender + 2)
    }

    /// The place in what a cell shows nearest a point, as a click puts the caret there.
    func offset(row: Int, column: Int, at point: CGPoint, in rect: CGRect) -> Int {
        guard let frame = textFrame(row: row, column: column, in: rect), let text = rows[safe: row]?[safe: column], text.length > 0 else { return 0 }
        return CellText.measure(text, width: frame.width) { layout, container in
            let local = CGPoint(x: point.x - frame.minX, y: min(max(point.y - frame.minY, 0), max(0, layout.usedRect(for: container).height - 1)))
            // The caret place on the clicked line nearest the click, in Hebrew as in English, never inside a letter
            // with vowel points or an emoji.
            #if os(iOS)
            // Native hit testing resolves the run at a bidi edge. A list of only
            // primary insertion points can put both logical ends on the wrong side.
            var fraction: CGFloat = 0
            let character = layout.characterIndex(for: local, in: container,
                fractionOfDistanceBetweenInsertionPoints: &fraction)
            guard character >= 0, character < text.length else { return text.length }
            let composed = (text.string as NSString).rangeOfComposedCharacterSequence(at: character)
            return fraction > 0.5 ? composed.upperBound : composed.location
            #else
            let glyph = layout.glyphIndex(for: local, in: container)
            let line = layout.lineFragmentRect(forGlyphAt: glyph, effectiveRange: nil)
            let points = layout.insertionPoints(forCharacterAt: layout.characterIndexForGlyph(at: glyph))
            let nearest = points.min { abs(line.minX + $0.x - local.x) < abs(line.minX + $1.x - local.x) }
            return min(text.length, nearest?.index ?? 0)
            #endif
        }
    }

    /// Arrow keys move visually through a cell, including across a Hebrew/English run boundary. Source offsets
    /// are not visual positions in bidi text; sorting the laid-out insertion points avoids reversing code or words.
    func horizontalOffset(row: Int, column: Int, from offset: Int, right: Bool, in rect: CGRect) -> Int? {
        guard let frame = textFrame(row: row, column: column, in: rect), let text = rows[safe: row]?[safe: column], text.length > 0 else { return nil }
        return CellText.measure(text, width: frame.width) { layout, container in
            let string = text.string as NSString
            var places = [0]
            var index = 0
            while index < string.length {
                index = string.rangeOfComposedCharacterSequence(at: index).upperBound
                places.append(index)
            }
            let currentPlace = min(max(0, offset), text.length)
            #if !os(macOS)
            // Prepare the same private UIKit cache once for the whole cell. Keep
            // TextKit's original line grouping while using the drawn caret's x.
            let carets = CellSelection.carets(text, width: frame.width, offsets: places + [currentPlace])
            #endif
            func point(_ place: Int) -> CGPoint {
                let glyph = layout.glyphIndexForCharacter(at: min(place, text.length - 1))
                let character = min(place, text.length - 1)
                let line = layout.lineFragmentRect(forGlyphAt: glyph, effectiveRange: nil)
                #if !os(macOS)
                if let caret = carets[place] { return CGPoint(x: caret.minX, y: line.midY) }
                #endif
                let location = layout.location(forGlyphAt: glyph)
                let insertion = layout.insertionPoint(forCharacterAt: character, at: place, in: container)
                return CGPoint(x: line.minX + (insertion?.x ?? location.x), y: line.midY)
            }
            let current = point(currentPlace)
            let candidates = places.filter { $0 != offset }.map { ($0, point($0)) }
            let sameLine = candidates.filter { abs($0.1.y - current.y) < 1 && (right ? $0.1.x > current.x + 0.5 : $0.1.x < current.x - 0.5) }
            if let nearest = sameLine.min(by: { abs($0.1.x - current.x) < abs($1.1.x - current.x) }) { return nearest.0 }
            let explicit = text.length > 0 ? (text.attribute(.paragraphStyle, at: 0, effectiveRange: nil) as? NSParagraphStyle)?.baseWritingDirection : nil
            let rtl = (explicit == .rightToLeft || (explicit != .leftToRight && NoteTextDirection.firstStrong(in: text.string) == .rightToLeft))
            let forward = right != rtl
            let otherLines = candidates.filter { forward ? $0.1.y > current.y + 1 : $0.1.y < current.y - 1 }
            guard let nextY = otherLines.min(by: { abs($0.1.y - current.y) < abs($1.1.y - current.y) })?.1.y else { return nil }
            return otherLines.filter { abs($0.1.y - nextY) < 1 }.min(by: { right ? $0.1.x < $1.1.x : $0.1.x > $1.1.x })?.0
        }
    }

    /// The place on the line above or below in a cell whose text wraps, nearest `x`; nil on its first or last line.
    func offset(row: Int, column: Int, from offset: Int, lines direction: Int, x: CGFloat, in rect: CGRect) -> Int? {
        guard let frame = textFrame(row: row, column: column, in: rect), let text = rows[safe: row]?[safe: column], text.length > 0,
              let caret = caretRect(row: row, column: column, at: offset, in: rect) else { return nil }
        let lineHeight = caret.height
        let target = CGPoint(x: x, y: direction < 0 ? caret.minY - lineHeight / 2 : caret.maxY + lineHeight / 2)
        guard target.y >= frame.minY - 1, target.y <= frame.minY + CellText.measure(text, width: frame.width, { $0.usedRect(for: $1).height }) + 1 else { return nil }
        return self.offset(row: row, column: column, at: target, in: rect)
    }

    /// The boxes a selection in a cell is drawn in, as the text of a note is: `range` is in the note.
    func selectionRects(row: Int, column: Int, range: NSRange, in rect: CGRect) -> [CGRect] {
        guard let content = contents[safe: row]?[safe: column], let map = maps[safe: row]?[safe: column],
              let frame = textFrame(row: row, column: column, in: rect), let text = rows[safe: row]?[safe: column] else { return [] }
        let start = max(range.location, content.location) - content.location
        let end = min(range.upperBound, content.upperBound) - content.location
        guard end > start, start >= 0, end < map.count else { return [] }
        let shown = NSRange(location: map[start], length: map[end] - map[start])
        guard shown.length > 0 else { return [] }
        return CellText.measure(text, width: frame.width) { layout, container in
            var rects: [CGRect] = []
            let glyphs = layout.glyphRange(forCharacterRange: shown, actualCharacterRange: nil)
            layout.enumerateEnclosingRects(forGlyphRange: glyphs, withinSelectedGlyphRange: glyphs, in: container) { box, _ in
                rects.append(box.offsetBy(dx: frame.minX, dy: frame.minY))
            }
            return rects
        }
    }

    /// What a selection takes in the grid: the text selected in one cell, or every cell a selection over several
    /// of them reaches into, whole.
    func selectionBoxes(for range: NSRange, in rect: CGRect) -> [CGRect] {
        var touched: [(row: Int, column: Int)] = []
        for (row, cells) in contents.enumerated() {
            for (column, content) in cells.enumerated() {
                if NSIntersectionRange(range, content).length > 0 || (content.length == 0 && content.location > range.location && content.location < range.upperBound) {
                    touched.append((row, column))
                }
            }
        }
        if touched.count == 1, let only = touched.first { return selectionRects(row: only.row, column: only.column, range: range, in: rect) }
        return touched.compactMap { cellFrame(row: $0.row, column: $0.column, in: rect)?.insetBy(dx: 1, dy: 1) }
    }

    #if !os(macOS)
    /// UIKit needs the logical endpoints and the direction of each native glyph run as well as its box.
    /// The AppKit drawing path continues to use selectionBoxes and its original whole-cell highlights.
    struct SelectionFragment {
        let rect: CGRect
        let writingDirection: NSWritingDirection
        let containsStart: Bool
        let containsEnd: Bool
    }

    private func selectionFragments(row: Int, column: Int, range: NSRange, in rect: CGRect) -> [SelectionFragment] {
        guard let content = contents[safe: row]?[safe: column], let map = maps[safe: row]?[safe: column],
              let frame = textFrame(row: row, column: column, in: rect), let text = rows[safe: row]?[safe: column] else { return [] }
        let start = max(range.location, content.location) - content.location
        let end = min(range.upperBound, content.upperBound) - content.location
        guard end > start, start >= 0, end < map.count else { return [] }
        let shown = NSRange(location: map[start], length: map[end] - map[start])
        guard shown.length > 0 else { return [] }
        let fragments: [SelectionFragment] = CellText.measure(text, width: frame.width) { layout, container in
            let glyphs = layout.glyphRange(forCharacterRange: shown, actualCharacterRange: nil)
            guard glyphs.length > 0 else { return [] }
            var levels = [UInt8](repeating: 0, count: glyphs.length)
            guard layout.getGlyphs(in: glyphs, glyphs: nil, properties: nil,
                                   characterIndexes: nil, bidiLevels: &levels) == glyphs.length else { return [] }
            var fragments: [SelectionFragment] = []
            var cursor = glyphs.location
            while cursor < glyphs.upperBound {
                var line = NSRange()
                _ = layout.lineFragmentRect(forGlyphAt: cursor, effectiveRange: &line)
                let level = levels[cursor - glyphs.location]
                var end = cursor + 1
                while end < min(glyphs.upperBound, line.upperBound), levels[end - glyphs.location] == level { end += 1 }
                let run = NSRange(location: cursor, length: end - cursor)
                var boxes: [CGRect] = []
                layout.enumerateEnclosingRects(forGlyphRange: run, withinSelectedGlyphRange: glyphs, in: container) { box, _ in
                    boxes.append(box)
                }
                // TextKit may enumerate boxes in display order. The logical endpoint glyph, rather than
                // the order of that enumeration, identifies the box that owns a selection handle.
                func endpointBox(_ glyph: Int) -> Int? {
                    guard NSLocationInRange(glyph, run) else { return nil }
                    let glyphBox = layout.boundingRect(forGlyphRange: NSRange(location: glyph, length: 1), in: container)
                    let point = CGPoint(x: glyphBox.midX, y: glyphBox.midY)
                    func distance(_ box: CGRect) -> CGFloat {
                        let dx = max(max(box.minX - point.x, 0), point.x - box.maxX)
                        let dy = max(max(box.minY - point.y, 0), point.y - box.maxY)
                        return dx * dx + dy * dy
                    }
                    return boxes.indices.min { distance(boxes[$0]) < distance(boxes[$1]) }
                }
                let first = endpointBox(glyphs.location)
                let last = endpointBox(glyphs.upperBound - 1)
                for (index, box) in boxes.enumerated() {
                    fragments.append(SelectionFragment(rect: box.offsetBy(dx: frame.minX, dy: frame.minY),
                        writingDirection: level.isMultiple(of: 2) ? .leftToRight : .rightToLeft,
                        containsStart: index == first, containsEnd: index == last))
                }
                cursor = end
            }
            return fragments
        }
        // UIKit's handle envelopes are distinct from the glyph-run highlight boxes above.
        // Query its original TextKit 1 input once for this rendered cell/range, then translate
        // value snapshots. Keep the existing TextKit fallback if no native endpoints exist.
        let endpoints = CellSelection.endpoints(text, width: frame.width, range: shown)
        guard endpoints.count == 2 else { return fragments }
        return fragments.map {
            SelectionFragment(rect: $0.rect, writingDirection: $0.writingDirection,
                              containsStart: false, containsEnd: false)
        } + endpoints.map {
            SelectionFragment(rect: $0.rect.offsetBy(dx: frame.minX, dy: frame.minY),
                              writingDirection: $0.writingDirection,
                              containsStart: $0.containsStart, containsEnd: $0.containsEnd)
        }
    }

    /// Keep the original whole-cell highlight when several cells are selected. Its handles still belong
    /// at the selected text's native endpoints, not at the physical corners of the first and last cells.
    func selectionFragments(for range: NSRange, in rect: CGRect) -> [SelectionFragment] {
        guard range.length > 0 else { return [] }
        var touched: [(row: Int, column: Int)] = []
        for (row, cells) in contents.enumerated() {
            for (column, content) in cells.enumerated() {
                if NSIntersectionRange(range, content).length > 0 || (content.length == 0 && content.location > range.location && content.location < range.upperBound) {
                    touched.append((row, column))
                }
            }
        }
        if touched.count == 1, let only = touched.first {
            return selectionFragments(row: only.row, column: only.column, range: range, in: rect)
        }
        var fragments = touched.compactMap { cell -> SelectionFragment? in
            guard let box = cellFrame(row: cell.row, column: cell.column, in: rect)?.insetBy(dx: 1, dy: 1) else { return nil }
            return SelectionFragment(rect: box, writingDirection: .natural, containsStart: false, containsEnd: false)
        }
        for start in [true, false] {
            guard let cell = start ? touched.first : touched.last else { continue }
            let native = selectionFragments(row: cell.row, column: cell.column, range: range, in: rect)
            if let endpoint = native.first(where: { start ? $0.containsStart : $0.containsEnd }) {
                let rightEdge = start == (endpoint.writingDirection == .rightToLeft)
                let box = CGRect(x: rightEdge ? endpoint.rect.maxX : endpoint.rect.minX,
                                 y: endpoint.rect.minY, width: 0, height: endpoint.rect.height)
                fragments.append(SelectionFragment(rect: box, writingDirection: endpoint.writingDirection,
                    containsStart: start, containsEnd: !start))
            } else if let content = contents[safe: cell.row]?[safe: cell.column],
                      let map = maps[safe: cell.row]?[safe: cell.column] {
                // An empty cell or hidden-only range has no selected glyph. Its existing native caret
                // remains the endpoint; no visible text direction is invented for an empty selection.
                let source = min(max((start ? range.location : range.upperBound) - content.location, 0), content.length)
                if let shown = map[safe: source],
                   let caret = caretRect(row: cell.row, column: cell.column, at: shown, in: rect) {
                    fragments.append(SelectionFragment(rect: CGRect(x: caret.minX, y: caret.minY, width: 0, height: caret.height),
                        writingDirection: .natural, containsStart: start, containsEnd: !start))
                }
            }
        }
        return fragments
    }
    #endif

    // MARK: - Handles and the + along the edges

    /// Across the top edge of the column the caret is in, as in Notes.
    func columnHandleRect(in rect: CGRect) -> CGRect? {
        guard let focus, let cell = cellFrame(row: 0, column: focus.column, in: rect) else { return nil }
        return CGRect(x: cell.midX - 13, y: cell.minY - 6, width: 26, height: 12)
    }

    /// Across the left edge of the row the caret is in.
    func rowHandleRect(in rect: CGRect) -> CGRect? {
        guard let focus, let cell = cellFrame(row: focus.row, column: 0, in: rect) else { return nil }
        return CGRect(x: cell.minX - 6, y: cell.midY - 13, width: 12, height: 26)
    }

    /// Along the right edge: adds a column at the end.
    func addColumnRect(in rect: CGRect) -> CGRect {
        let size = layout(maxWidth: rect.width).size
        return CGRect(x: rect.minX + size.width + 5, y: rect.minY, width: 16, height: size.height)
    }

    /// Along the bottom edge: adds a row at the end.
    func addRowRect(in rect: CGRect) -> CGRect {
        let size = layout(maxWidth: rect.width).size
        return CGRect(x: rect.minX, y: rect.minY + size.height + 5, width: size.width, height: 16)
    }

    // MARK: - Deleting an empty row or column

    static var deleteColor: NSColor { .systemRed }
    private static var deleteFont: NSFont { .systemFont(ofSize: 12, weight: .semibold) }

    /// The row, column or table marked to be deleted, as drawn in `rect`.
    func area(of deletion: TableDeletion, in rect: CGRect) -> CGRect? {
        let size = layout(maxWidth: rect.width).size
        let frame = CGRect(origin: rect.origin, size: size)
        switch deletion {
        case .row(let row):
            guard let cell = cellFrame(row: row, column: 0, in: rect) else { return nil }
            return CGRect(x: frame.minX, y: cell.minY, width: frame.width, height: cell.height)
        case .column(let column):
            guard let cell = cellFrame(row: 0, column: column, in: rect) else { return nil }
            return CGRect(x: cell.minX, y: frame.minY, width: cell.width, height: frame.height)
        case .table:
            return frame
        }
    }

    /// The button that deletes what is marked: in the middle of it, which holds nothing, inside the text's width.
    func deleteButtonRect(_ deletion: TableDeletion, title: String, in rect: CGRect) -> CGRect? {
        guard let area = area(of: deletion, in: rect) else { return nil }
        let text = (title as NSString).size(withAttributes: [.font: Self.deleteFont])
        let size = CGSize(width: ceil(text.width) + 20, height: 22)
        var x = area.midX - size.width / 2
        x = max(rect.minX, min(x, rect.maxX - size.width))
        return CGRect(x: x.rounded(), y: (area.midY - size.height / 2).rounded(), width: size.width, height: size.height)
    }

    /// Over a column it may lie across the text of the cells beside it: it floats over them, ringed in the table's
    /// colour and with a shadow, as a popover would.
    static func drawDeleteButton(in rect: CGRect, title: String) {
        #if os(macOS)
        let context = NSGraphicsContext.current?.cgContext
        #else
        let context = UIGraphicsGetCurrentContext()
        #endif
        let halo = rect.insetBy(dx: -2, dy: -2)
        context?.saveGState()
        context?.setShadow(offset: CGSize(width: 0, height: 1), blur: 4, color: NSColor.black.withAlphaComponent(0.18).cgColor)
        Theme.card.setFill()
        NSBezierPath(roundedRect: halo, xRadius: halo.height / 2, yRadius: halo.height / 2).fill()
        context?.restoreGState()
        let capsule = NSBezierPath(roundedRect: rect, xRadius: rect.height / 2, yRadius: rect.height / 2)
        deleteColor.setFill()
        capsule.fill()
        let attributes: [NSAttributedString.Key: Any] = [.font: deleteFont, .foregroundColor: NSColor.white]
        let size = (title as NSString).size(withAttributes: attributes)
        (title as NSString).draw(at: CGPoint(x: rect.midX - size.width / 2, y: rect.midY - size.height / 2), withAttributes: attributes)
    }

    /// Where a row is drawn, the header first, in a table drawn in `rect`.
    func rowRect(_ row: Int, in rect: CGRect) -> CGRect? {
        let heights = layout(maxWidth: rect.width).rowHeights
        guard heights.indices.contains(row) else { return nil }
        return CGRect(x: rect.minX, y: rect.minY + heights[..<row].reduce(0, +), width: rect.width, height: heights[row])
    }

    /// The cell in the point's row, with horizontal margins clamped to the nearest column.
    func cell(at point: CGPoint, in rect: CGRect) -> (row: Int, column: Int)? {
        let layout = layout(maxWidth: rect.width)
        var y = rect.minY
        for (rowIndex, height) in layout.rowHeights.enumerated() {
            if point.y >= y, point.y < y + height {
                var x = rect.minX
                for (columnIndex, width) in layout.columnWidths.enumerated() {
                    if point.x < x + width { return (rowIndex, columnIndex) }
                    x += width
                }
                return (rowIndex, max(0, layout.columnWidths.count - 1))
            }
            y += height
        }
        return nil
    }
}

extension NSString {
    /// The UTF-16 units of these lines (a table's), at their places in the text, the rest left 0: one copy of the
    /// part, where the whole note read a character at a time for every table took seconds in a note of many tables.
    func units(of lines: [MarkdownLine]) -> [UInt16] {
        let start = min(length, lines.first?.range.location ?? 0)
        let end = min(length, max(start, lines.last?.fullRange.upperBound ?? 0))
        var units = [UInt16](repeating: 0, count: end)
        units.withUnsafeMutableBufferPointer { buffer in
            if let base = buffer.baseAddress, end > start { getCharacters(base + start, range: NSRange(location: start, length: end - start)) }
        }
        return units
    }
}

/// A row or a column picked by its handle, shown while its menu is open.
enum TableBand: Equatable {
    case row(Int)
    case column(Int)
}

/// What Delete pressed in an empty cell marks to go, pressed again: the cell's row when nothing is in it, else its
/// column, or the whole table when none of its cells holds anything.
enum TableDeletion: Equatable {
    case row(Int)
    case column(Int)
    case table
}

/// One TextKit stack, its text swapped for each cell measured: where the caret goes in a cell, what a click hits,
/// what a selection covers. Laid out as `NSAttributedString` draws a cell, so the caret sits where its letters are.
@MainActor
enum CellText {
    private static let storage = NSTextStorage()
    private static let container: NSTextContainer = {
        let container = NSTextContainer(size: CGSize(width: 100, height: 10_000))
        container.lineFragmentPadding = 0
        return container
    }()
    private static let layout: NSLayoutManager = {
        let layout = NSLayoutManager()
        layout.usesFontLeading = true
        layout.addTextContainer(container)
        storage.addLayoutManager(layout)
        return layout
    }()

    static func measure<T>(_ text: NSAttributedString, width: CGFloat, _ body: (NSLayoutManager, NSTextContainer) -> T) -> T {
        let layout = self.layout
        if storage.length != text.length || !storage.isEqual(to: text) { storage.setAttributedString(text) }
        if container.size.width != width { container.size = CGSize(width: width, height: 10_000) }
        layout.ensureLayout(for: container)
        return body(layout, container)
    }
}


#if !os(macOS)
/// UIKit owns the geometry and affinity of carets and selection handles. This private TextKit 1 view
/// measures only the current rendered cell; it never joins an editor's window or text storage.
/// Keeping its stack separate leaves CellText's drawing and hit-test cache untouched.
@MainActor
private enum CellSelection {
    private static let view: UITextView = {
        let storage = NSTextStorage()
        let layout = NSLayoutManager()
        let container = NSTextContainer(size: CGSize(width: 100, height: 10_000))
        container.lineFragmentPadding = 0
        layout.usesFontLeading = true
        layout.addTextContainer(container)
        storage.addLayoutManager(layout)
        let view = UITextView(frame: CGRect(x: 0, y: 0, width: 100, height: 10_000),
                              textContainer: container)
        view.textContainerInset = .zero
        view.contentInset = .zero
        view.isScrollEnabled = false
        return view
    }()

    private static func preparedView(_ text: NSAttributedString, width: CGFloat) -> UITextView {
        let view = self.view
        if view.bounds.width != width {
            view.frame = CGRect(x: 0, y: 0, width: width, height: 10_000)
        }
        let storage = view.textStorage
        if storage.length != text.length || !storage.isEqual(to: text) {
            storage.setAttributedString(text)
        }
        view.layoutIfNeeded()
        let size = CGSize(width: width, height: 10_000)
        if view.textContainer.size != size { view.textContainer.size = size }
        view.layoutManager.ensureLayout(for: view.textContainer)
        return view
    }

    /// Snapshot values only; UIKit positions never outlive this cell measurement.
    static func carets(_ text: NSAttributedString, width: CGFloat, offsets: [Int]) -> [Int: CGRect] {
        guard width > 0, text.length > 0 else { return [:] }
        let view = preparedView(text, width: width)
        var result: [Int: CGRect] = [:]
        for offset in offsets where offset >= 0 && offset <= text.length {
            guard let position = view.position(from: view.beginningOfDocument, offset: offset) else { continue }
            let caret = view.caretRect(for: position)
            guard !caret.isNull, !caret.isInfinite, caret.height > 0 else { continue }
            result[offset] = caret
        }
        return result
    }

    static func endpoints(_ text: NSAttributedString, width: CGFloat,
                          range: NSRange) -> [TableModel.SelectionFragment] {
        guard width > 0, range.location >= 0, range.length > 0,
              range.upperBound <= text.length else { return [] }
        let view = preparedView(text, width: width)
        guard let first = view.position(from: view.beginningOfDocument, offset: range.location),
              let last = view.position(from: view.beginningOfDocument, offset: range.upperBound),
              let selected = view.textRange(from: first, to: last) else { return [] }
        let native = view.selectionRects(for: selected)
        return [true, false].compactMap { start in
            guard let endpoint = native.first(where: { start ? $0.containsStart : $0.containsEnd }) else { return nil }
            let right = start == (endpoint.writingDirection == .rightToLeft)
            let box = CGRect(x: right ? endpoint.rect.maxX : endpoint.rect.minX,
                             y: endpoint.rect.minY, width: 0, height: endpoint.rect.height)
            return TableModel.SelectionFragment(rect: box, writingDirection: endpoint.writingDirection,
                                                containsStart: start, containsEnd: !start)
        }
    }
}
#endif

extension NSLayoutManager {
    /// Where the caret can go on the line fragment with this character, as TextKit places it: in the order of the
    /// text, each with its distance from the fragment's left edge, between whole characters only. Where Hebrew meets
    /// English TextKit has two places for one caret; on the Mac this is the one at the letter that follows, or after
    /// the last letter at the end of the text. iOS chooses in insertionPoint(forCharacterAt:at:in:).
    func insertionPoints(forCharacterAt index: Int) -> [(index: Int, x: CGFloat)] {
        let primary = linePoints(forCharacterAt: index, alternate: false)
        #if os(macOS)
        let alternate = Dictionary(linePoints(forCharacterAt: index, alternate: true).map { ($0.index, $0.x) }, uniquingKeysWith: { first, _ in first })
        return primary.map { point in
            guard let other = alternate[point.index], abs(other - point.x) > 0.5, let edge = letterEdge(at: point.index) else { return point }
            return abs(other - edge) < abs(point.x - edge) ? (index: point.index, x: other) : point
        }
        #else
        return primary
        #endif
    }

    private func linePoints(forCharacterAt index: Int, alternate: Bool) -> [(index: Int, x: CGFloat)] {
        let count = getLineFragmentInsertionPoints(forCharacterAt: index, alternatePositions: alternate, inDisplayOrder: false, positions: nil, characterIndexes: nil)
        guard count > 0 else { return [] }
        var positions = [CGFloat](repeating: 0, count: count)
        var indexes = [Int](repeating: 0, count: count)
        _ = getLineFragmentInsertionPoints(forCharacterAt: index, alternatePositions: alternate, inDisplayOrder: false, positions: &positions, characterIndexes: &indexes)
        return zip(indexes, positions).map { (index: $0, x: $1) }
    }

    #if os(macOS)
    /// Where the letter at a place starts, by the direction it is written in, or where the last one ends for the
    /// place after it: its distance from the line fragment's left edge.
    private func letterEdge(at place: Int) -> CGFloat? {
        let length = textStorage?.length ?? 0
        guard length > 0, let container = textContainers.first else { return nil }
        let glyph = glyphIndexForCharacter(at: min(place, length - 1))
        guard glyph < numberOfGlyphs else { return nil }
        var level: UInt8 = 0
        getGlyphs(in: NSRange(location: glyph, length: 1), glyphs: nil, properties: nil, characterIndexes: nil, bidiLevels: &level)
        let box = boundingRect(forGlyphRange: NSRange(location: glyph, length: 1), in: container)
        let line = lineFragmentRect(forGlyphAt: glyph, effectiveRange: nil)
        let startsAtRight = level & 1 != 0
        return (startsAtRight == (place < length) ? box.maxX : box.minX) - line.minX
    }
    #endif

    /// Choose TextKit's insertion point beside the actual glyph run. At a bidi
    /// boundary UIKit's primary point may follow the paragraph's other direction.
    func insertionPoint(forCharacterAt character: Int, at place: Int,
                        in container: NSTextContainer) -> (index: Int, x: CGFloat)? {
        let points = insertionPoints(forCharacterAt: character)
        let primary = points.first { $0.index == place } ?? points.last { $0.index < place }
        #if os(iOS)
        guard let primary, primary.index == place, let text = textStorage,
              character >= 0, character < text.length,
              let alternate = linePoints(forCharacterAt: character, alternate: true)
                .first(where: { $0.index == place }),
              abs(alternate.x - primary.x) > 0.01 else { return primary }
        let composed = (text.string as NSString).rangeOfComposedCharacterSequence(at: character)
        let glyphs = glyphRange(forCharacterRange: composed, actualCharacterRange: nil)
        guard glyphs.length > 0 else { return primary }
        var level: UInt8 = 0
        guard getGlyphs(in: NSRange(location: glyphs.location, length: 1), glyphs: nil,
                        properties: nil, characterIndexes: nil, bidiLevels: &level) == 1 else { return primary }
        let box = boundingRect(forGlyphRange: glyphs, in: container)
        guard !box.isNull, box.width > 0 else { return primary }
        let rtl = level % 2 == 1
        let edge = place > character ? (rtl ? box.minX : box.maxX) : (rtl ? box.maxX : box.minX)
        let line = lineFragmentRect(forGlyphAt: glyphs.location, effectiveRange: nil)
        return abs(line.minX + alternate.x - edge) < abs(line.minX + primary.x - edge) ? alternate : primary
        #else
        return primary
        #endif
    }

    /// Where the baseline of an empty line of this font is, from its top.
    func defaultBaselineOffsetFor(_ font: NSFont) -> CGFloat {
        #if os(macOS)
        defaultBaselineOffset(for: font)
        #else
        font.ascender
        #endif
    }
}
