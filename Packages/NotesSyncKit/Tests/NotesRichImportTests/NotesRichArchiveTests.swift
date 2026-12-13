import Foundation
import XCTest
@testable import NotesRichImport

final class NotesRichArchiveTests: XCTestCase {
    private func resource(_ url: String, _ mime: String, _ data: Data) -> [String:Any] {
        ["WebResourceURL":url, "WebResourceMIMEType":mime, "WebResourceData":data]
    }

    private func archive(_ html: String, _ resources: [[String:Any]] = []) throws -> Data {
        try PropertyListSerialization.data(fromPropertyList: [
            "WebMainResource":resource("file:///note.html","text/html",Data(html.utf8)),
            "WebSubresources":resources
        ], format:.binary, options:0)
    }

    private func styles(_ value: String) throws -> [RichMarkdownStyle] {
        let pattern = try NSRegularExpression(pattern: #"<span data-nb-style="([^"]+)">"#)
        let text = value as NSString
        return pattern.matches(in:value,range:NSRange(location:0,length:text.length)).compactMap {
            RichMarkdownStyle.decode(text.substring(with:$0.range(at:1)))
        }
    }

    func testWholeArchivePreservesRichRunsAndEmbeddedBytes() throws {
        let png = Data([0x89,0x50,0x4e,0x47,13,10,26,10,1,2,3])
        let pdf = Data("%PDF-1.7\nsynthetic\n%%EOF".utf8)
        let original = try archive("""
        <style>p.heading {font-size:31px; font-weight:bold} span.accent {color:#ff2d55;background-color:rgba(217,38,72,0.15)} span.small {font-size:17px}</style>
        <p class="heading" dir="rtl">כותרת <span class="accent">צבע</span><span class="small">&nbsp;</span></p>
        <p><a href="https://example.org/a">link</a></p>
        <table><tr><td>א</td><td>ב</td></tr><tr><td>ג</td><td>ד</td></tr></table>
        <p><img src="file:///picture.png"></p><p><a href="file:///document.pdf">PDF</a></p>
        """, [resource("file:///picture.png","image/png",png), resource("file:///document.pdf","application/pdf",pdf)])
        let output = try NotesRichArchive.convert(original)
        XCTAssertEqual(output.resources.first{$0.mime=="application/x-webarchive"}?.data,original)
        XCTAssertEqual(output.resources.first{$0.mime=="image/png"}?.data,png)
        XCTAssertEqual(output.resources.first{$0.mime=="application/pdf"}?.data,pdf)
        let runs = try styles(output.markdown)
        XCTAssertTrue(runs.contains{$0.direction=="rtl" && $0.paragraph==true})
        XCTAssertTrue(runs.contains{$0.fontSize==31 && $0.bold==true})
        XCTAssertTrue(runs.contains{$0.fontSize==17})
        XCTAssertTrue(runs.contains{$0.foreground=="ff2d55" && $0.background=="d9264826"})
        XCTAssertTrue(runs.contains{$0.tableHeaderless==true})
        let plain = RichMarkdownStyle.plainMarkup(output.markdown)
        XCTAssertTrue(plain.contains("כותרת צבע"))
        XCTAssertTrue(plain.contains("| --- | --- |"))
        XCTAssertTrue(plain.contains("https://example.org/a"))
        XCTAssertFalse(plain.contains("data-nb-style"))
        XCTAssertFalse(plain.contains("file:///"))
        XCTAssertEqual(try NotesRichArchive.convert(original).markdown,output.markdown)
    }

    func testUnsafeHTMLAndResourceURLsNeverBecomeActive() throws {
        let result = try NotesRichArchive.convertHTML("""
        <script>doNotExecute()</script><p><a href="javascript:bad()">label</a><img src="file:///etc/passwd" alt="missing"></p>
        """)
        XCTAssertFalse(result.markdown.contains("javascript:"))
        XCTAssertFalse(result.markdown.contains("doNotExecute"))
        XCTAssertFalse(result.markdown.contains("/etc/passwd"))
        XCTAssertTrue(result.markdown.contains("label"))
        XCTAssertTrue(result.limitations.contains("missingEmbeddedResource"))
    }

    func testRejectsCorruptAndConflictingResources() throws {
        XCTAssertThrowsError(try NotesRichArchive.convert(Data("bad".utf8)))
        let duplicate = try archive("<p>text</p>",[
            resource("file:///same.png","image/png",Data([1])),
            resource("file:///same.png","image/png",Data([2]))
        ])
        XCTAssertThrowsError(try NotesRichArchive.convert(duplicate)) {
            XCTAssertEqual($0 as? NotesRichArchive.Failure,.duplicateResource)
        }
        let badPDF = try archive("<p>text</p>",[resource("file:///bad.pdf","application/pdf",Data([1]))])
        XCTAssertThrowsError(try NotesRichArchive.convert(badPDF))
    }

    func testBoundedDataOnlyMarker() throws {
        var style=RichMarkdownStyle(); style.direction="rtl"; style.foreground="ff000080"
        let marked=style.wrap("שלום")
        XCTAssertEqual(try styles(marked),[style])
        XCTAssertEqual(RichMarkdownStyle.plainMarkup(marked),"שלום")
        XCTAssertNil(RichMarkdownStyle.decode(String(repeating:"A",count:2049)))
        style.fontSize=1_000
        XCTAssertEqual(style.wrap("text"),"text")
    }

    func testAppleMarkdownDirectionWrapperRetainsMarkdownAndLiteralCode() throws {
        let original = """
        <div dir="rtl">
        # כותרת
        **טקסט**
        </div>
        ```html
        <div dir="rtl">literal</div>
        ```
        """
        let rich = RichMarkdownStyle.normalizeAppleDirectionBlocks(original)
        let plain = RichMarkdownStyle.plainMarkup(rich)
        XCTAssertTrue(plain.hasPrefix("# כותרת\n**טקסט**"))
        XCTAssertTrue(plain.contains("<div dir=\"rtl\">literal</div>"))
        XCTAssertEqual(try styles(rich).filter{$0.paragraph==true && $0.direction=="rtl"}.count,2)
        XCTAssertEqual(RichMarkdownStyle.normalizeAppleDirectionBlocks("<div dir=\"rtl\">\ntext"),"<div dir=\"rtl\">\ntext")
    }

    func testFontShorthandMatchesLonghandsAndRetainsSource() throws {
        let cases = [("italic bold", "bold", "italic"),
                     ("700 oblique", "700", "oblique"),
                     ("normal", "normal", "normal")]
        for (prefix, weight, fontStyle) in cases {
            let source = try archive("<p style=\"font: \(prefix) 18pt Helvetica\">שלום English</p>")
            let control = try archive("<p style=\"font-size:18pt; font-family:Helvetica; font-weight:\(weight); font-style:\(fontStyle)\">שלום English</p>")
            let actual = try NotesRichArchive.convert(source)
            let expected = try NotesRichArchive.convert(control)
            XCTAssertEqual(actual.markdown, expected.markdown, prefix)
            XCTAssertTrue(try styles(actual.markdown).contains {
                $0.fontSize == 24 && $0.fontFamily == "Helvetica" &&
                $0.bold == (weight != "normal") && $0.italic == (fontStyle != "normal")
            }, prefix)
            XCTAssertEqual(RichMarkdownStyle.plainMarkup(actual.markdown),
                           RichMarkdownStyle.plainMarkup(expected.markdown), prefix)
            XCTAssertTrue(RichMarkdownStyle.plainMarkup(actual.markdown).contains("שלום English"))
            XCTAssertEqual(actual.resources.first { $0.mime == "application/x-webarchive" }?.data, source)
            XCTAssertTrue(actual.limitations.isEmpty)
        }
    }

    func testFontShorthandResetsInheritedTraitsAndHonorsDeclarationOrder() throws {
        let reset = try NotesRichArchive.convertHTML("<p style=\"font: normal 24px Helvetica\">שלום English</p>")
        let inherited = try NotesRichArchive.convertHTML("""
        <div style="font-weight:bold; font-style:italic"><p style="font:24px Helvetica">שלום English</p></div>
        """)
        let earlierLonghands = try NotesRichArchive.convertHTML("""
        <p style="font-weight:bold; font-style:italic; font:24px Helvetica">שלום English</p>
        """)
        let earlierRule = try NotesRichArchive.convertHTML("""
        <style>.note {font-weight:bold; font-style:italic} .note {font:24px Helvetica}</style>
        <p class="note">שלום English</p>
        """)
        XCTAssertEqual(inherited.markdown, reset.markdown)
        XCTAssertEqual(earlierLonghands.markdown, reset.markdown)
        XCTAssertEqual(earlierRule.markdown, reset.markdown)
        XCTAssertTrue(try styles(reset.markdown).contains { $0.bold == false && $0.italic == false })

        let laterLonghands = try NotesRichArchive.convertHTML("""
        <p style="font:24px Helvetica; font-weight:bold; font-style:italic">שלום English</p>
        """)
        let explicit = try NotesRichArchive.convertHTML("""
        <p style="font-size:24px; font-family:Helvetica; font-weight:bold; font-style:italic">שלום English</p>
        """)
        XCTAssertEqual(laterLonghands.markdown, explicit.markdown)
        XCTAssertTrue(try styles(laterLonghands.markdown).contains { $0.bold == true && $0.italic == true })
    }

    func testConcatenatedFontTokenPreservesPriorLonghands() throws {
        let text = "שלום English"
        let longhands = "font-size:18px; font-family:Helvetica; font-weight:normal; font-style:italic"
        let expected = try NotesRichArchive.convertHTML("<p style=\"\(longhands)\">\(text)</p>")
        let actual = try NotesRichArchive.convertHTML("<p style=\"\(longhands); font:bold12px Georgia\">\(text)</p>")
        XCTAssertEqual(actual.markdown, expected.markdown)
        XCTAssertTrue(try styles(actual.markdown).contains {
            $0.fontSize == 18 && $0.fontFamily == "Helvetica" &&
            $0.bold == false && $0.italic == true
        })
        XCTAssertTrue(RichMarkdownStyle.plainMarkup(actual.markdown).contains(text))
    }

    func testFontLineHeightMustBeValidBeforeTraitsReset() throws {
        let text = "שלום English"
        let longhands = "font-size:18px; font-family:Helvetica; font-weight:bold; font-style:italic"
        let expected = try NotesRichArchive.convertHTML("<p style=\"\(longhands)\">\(text)</p>")
        let malformed = try NotesRichArchive.convertHTML("<p style=\"\(longhands); font:12px /bogus Georgia\">\(text)</p>")
        XCTAssertEqual(malformed.markdown, expected.markdown)
        XCTAssertTrue(try styles(malformed.markdown).contains {
            $0.fontSize == 18 && $0.fontFamily == "Helvetica" &&
            $0.bold == true && $0.italic == true
        })
        XCTAssertTrue(RichMarkdownStyle.plainMarkup(malformed.markdown).contains(text))

        let valid = try NotesRichArchive.convertHTML("""
        <p style="font-weight:bold; font-style:italic; font:12px/14px Helvetica; font-family:Helvetica">שלום English</p>
        """)
        let reset = try NotesRichArchive.convertHTML("""
        <p style="font-size:12px; font-family:Helvetica; font-weight:normal; font-style:normal">שלום English</p>
        """)
        XCTAssertEqual(valid.markdown, reset.markdown)
        XCTAssertTrue(try styles(valid.markdown).contains {
            $0.fontSize == 12 && $0.fontFamily == "Helvetica" &&
            $0.bold == false && $0.italic == false
        })
    }


    func testStyledEmptyParagraphRetainsOneMarkerWithoutPlaceholderText() throws {
        let result = try NotesRichArchive.convertHTML("""
        <p>before</p><p dir="rtl" style="font-size:19px;margin:0px 0px 3px 0px;min-height:24px"><span></span><br></p><p>after</p>
        """)
        let paragraphs = try styles(result.markdown).filter { $0.paragraph == true }
        XCTAssertEqual(paragraphs.count, 1)
        let paragraph = try XCTUnwrap(paragraphs.first)
        XCTAssertEqual(paragraph.direction, "rtl")
        XCTAssertEqual(paragraph.fontSize, 19)
        XCTAssertEqual(paragraph.spacingAfter, 3)
        XCTAssertEqual(result.markdown.components(separatedBy: "\n").filter { $0 == paragraph.wrap("") }.count, 1)
        XCTAssertEqual(RichMarkdownStyle.plainMarkup(result.markdown), "before\n\n\n\nafter")
        for scalar in ["\u{00a0}", "\u{200b}", "\u{200c}", "\u{200d}", "\u{2060}", "\u{feff}"] {
            XCTAssertFalse(result.markdown.contains(scalar))
        }
        XCTAssertEqual(result.limitations, ["unrepresentedMinimumHeight"])
    }

    func testEachStyledEmptyParagraphSurvivesIncludingUnrepresentedMinimumHeight() throws {
        let result = try NotesRichArchive.convertHTML("""
        <p style="margin-bottom:4px"></p><p style="min-height:24px"><br></p>
        """)
        let paragraphs = try styles(result.markdown).filter { $0.paragraph == true }
        var spaced = RichMarkdownStyle(); spaced.paragraph = true; spaced.spacingAfter = 4
        var heightUnrepresented = RichMarkdownStyle(); heightUnrepresented.paragraph = true
        XCTAssertEqual(paragraphs, [spaced, heightUnrepresented])
        XCTAssertEqual(RichMarkdownStyle.plainMarkup(result.markdown), "\n\n")
        XCTAssertEqual(result.limitations, ["unrepresentedMinimumHeight"])
    }

    func testUnstyledEmptyParagraphsKeepTheirExistingBehavior() throws {
        let result = try NotesRichArchive.convertHTML("<p><br></p><p>text</p><p></p>")
        XCTAssertEqual(result.markdown, "\n\ntext\n\n")
        XCTAssertTrue(try styles(result.markdown).isEmpty)
        XCTAssertTrue(result.limitations.isEmpty)
    }

    func testLayoutLossReportUsesFixedCodesAndRetainsOriginalArchiveAndResource() throws {
        let png = Data([0x89, 0x50, 0x4e, 0x47, 13, 10, 26, 10, 7, 8, 9])
        let original = try archive("""
        <style>
        p.gap {font-size:19px;min-height:24px}
        table.grid {border-collapse:collapse}
        td.cell {border-style:solid;border-width:1px;border-color:#aaaaaa;padding:1px 5px}
        </style>
        <p class="gap" dir="rtl"><span></span><br></p>
        <p><a href="https://example.org/kept">private-synthetic-label</a></p>
        <table class="grid"><tr><td class="cell" valign="top">one</td><td class="cell" valign="top">two</td></tr></table>
        <p><img src="file:///picture.png"></p>
        """, [resource("file:///picture.png", "image/png", png)])
        let result = try NotesRichArchive.convert(original)
        let expected = [
            "unrepresentedMinimumHeight", "unrepresentedTableBorder",
            "unrepresentedTableBorderCollapse", "unrepresentedTablePadding",
            "unrepresentedTableVerticalAlignment"
        ]
        XCTAssertEqual(result.limitations, expected)
        let report = try XCTUnwrap(result.resources.first { $0.path == "rich-assets/import-limitations.json" })
        XCTAssertEqual(report.mime, "application/json")
        XCTAssertEqual(try JSONDecoder().decode([String].self, from: report.data), expected)
        XCTAssertFalse(String(decoding: report.data, as: UTF8.self).contains("private-synthetic-label"))
        XCTAssertEqual(result.resources.first { $0.mime == "application/x-webarchive" }?.data, original)
        XCTAssertEqual(result.resources.first { $0.mime == "image/png" }?.data, png)
        let plain = RichMarkdownStyle.plainMarkup(result.markdown)
        XCTAssertTrue(plain.contains("[private-synthetic-label](<https://example.org/kept>)"))
        XCTAssertTrue(plain.contains("| one | two |"))
        XCTAssertEqual(try NotesRichArchive.convert(original).resources, result.resources)
    }

}
