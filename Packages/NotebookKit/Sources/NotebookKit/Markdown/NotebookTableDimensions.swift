extension AsciiDocTable {
    // A few digits in a note can otherwise allocate an entire table per row.
    // Ignore an invalid declaration so the parser infers the width from the cells.
    static func fitsColumns(_ count: Int, after existing: Int = 0) -> Bool {
        count > 0 && count <= 4096 - existing
    }
}
