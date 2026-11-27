import SwiftUI
#if os(macOS)
import AppKit
#endif

/// Notebook's own licence and those of the code it is built with, which every copy has to carry, the App Store's too:
/// in the About window on the Mac and in Settings › Acknowledgements on iPhone and iPad.
enum Acknowledgements {
    struct Entry: Identifiable {
        let name: String
        let source: URL
        let licence: String
        let text: String
        var id: String { name }
    }

    static let notebook = """
        Copyright © 2026 Lukas Kaibel.

        Notebook is free software: its source code is at github.com/lukaskaibel/notebook, under the GNU General \
        Public License, version 3, with an additional permission for elk-swift (see the README there). It comes \
        with no warranty.
        """

    static let notebookSource = URL(string: "https://github.com/lukaskaibel/notebook")!

    static let forkSource = URL(string: "https://github.com/davidpovarsky/notebook-hebrew")!
    static var forkCredit: String {
        String(localized: "Notebook Hebrew adds Hebrew localization and right-to-left support. Original Notebook copyright © 2026 Lukas Kaibel. This fork retains the original license and credits; its corresponding source is available below.", bundle: .module)
    }

    static let entries = [
        // Static Hebrew emoji labels from Unicode CLDR release 48 (annotations/he.xml and annotationsDerived/he.xml).
        Entry(name: "Unicode CLDR", source: URL(string: "https://github.com/unicode-org/cldr/tree/release-48")!,
              licence: "Unicode License v3", text: """
                  UNICODE LICENSE V3

                  COPYRIGHT AND PERMISSION NOTICE

                  Copyright © 2004-2025 Unicode, Inc.

                  NOTICE TO USER: Carefully read the following legal agreement. BY
                  DOWNLOADING, INSTALLING, COPYING OR OTHERWISE USING DATA FILES, AND/OR
                  SOFTWARE, YOU UNEQUIVOCALLY ACCEPT, AND AGREE TO BE BOUND BY, ALL OF THE
                  TERMS AND CONDITIONS OF THIS AGREEMENT. IF YOU DO NOT AGREE, DO NOT
                  DOWNLOAD, INSTALL, COPY, DISTRIBUTE OR USE THE DATA FILES OR SOFTWARE.

                  Permission is hereby granted, free of charge, to any person obtaining a
                  copy of data files and any associated documentation (the "Data Files") or
                  software and any associated documentation (the "Software") to deal in the
                  Data Files or Software without restriction, including without limitation
                  the rights to use, copy, modify, merge, publish, distribute, and/or sell
                  copies of the Data Files or Software, and to permit persons to whom the
                  Data Files or Software are furnished to do so, provided that either (a)
                  this copyright and permission notice appear with all copies of the Data
                  Files or Software, or (b) this copyright and permission notice appear in
                  associated Documentation.

                  THE DATA FILES AND SOFTWARE ARE PROVIDED "AS IS", WITHOUT WARRANTY OF ANY
                  KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
                  MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT OF
                  THIRD PARTY RIGHTS.

                  IN NO EVENT SHALL THE COPYRIGHT HOLDER OR HOLDERS INCLUDED IN THIS NOTICE
                  BE LIABLE FOR ANY CLAIM, OR ANY SPECIAL INDIRECT OR CONSEQUENTIAL DAMAGES,
                  OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS,
                  WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION,
                  ARISING OUT OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THE DATA
                  FILES OR SOFTWARE.

                  Except as contained in this notice, the name of a copyright holder shall
                  not be used in advertising or otherwise to promote the sale, use or other
                  dealings in these Data Files or Software without prior written
                  authorization of the copyright holder.

                  SPDX-License-Identifier: Unicode-3.0
                  """),
        Entry(name: "BeautifulMermaid", source: URL(string: "https://github.com/lukilabs/beautiful-mermaid-swift")!,
              licence: "MIT License", text: mit("Copyright (c) 2026 Craft Docs")),
        Entry(name: "elk-swift", source: URL(string: "https://github.com/lukilabs/elk-swift")!,
              licence: "Eclipse Public License 2.0", text: """
                  A Swift port of the Eclipse Layout Kernel (ELK). The original ELK source code is Copyright (c) Kiel \
                  University and others.

                  The source code of elk-swift is available under the Eclipse Public License 2.0 at \
                  github.com/lukilabs/elk-swift, and the licence at eclipse.org/legal/epl-2.0. It is provided "as is", \
                  without warranty of any kind, and its contributors are not liable for any damages arising from its use.
                  """),
        Entry(name: "SwiftMath", source: URL(string: "https://github.com/mgriebling/SwiftMath")!,
              licence: "MIT License", text: mit("Copyright (c) 2023 Computer Inspirations")),
    ]

    private static func mit(_ copyright: String) -> String {
        """
        \(copyright)

        Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated \
        documentation files (the "Software"), to deal in the Software without restriction, including without \
        limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the \
        Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

        The above copyright notice and this permission notice shall be included in all copies or substantial portions \
        of the Software.

        THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED \
        TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL \
        THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF \
        CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER \
        DEALINGS IN THE SOFTWARE.
        """
    }

    #if os(macOS)
    /// The credits of the About window: Notebook's licence, then each package's name, link and licence.
    static var credits: NSAttributedString {
        let paragraph = NSMutableParagraphStyle()
        paragraph.alignment = .center
        let body: [NSAttributedString.Key: Any] = [.font: NSFont.systemFont(ofSize: 11), .foregroundColor: NSColor.secondaryLabelColor,
                                                   .paragraphStyle: paragraph]
        let heading: [NSAttributedString.Key: Any] = [.font: NSFont.systemFont(ofSize: 11, weight: .semibold),
                                                      .foregroundColor: NSColor.labelColor, .paragraphStyle: paragraph]
        let credits = NSMutableAttributedString(string: forkCredit + "\n\n", attributes: body)
        var sourceLink = body
        sourceLink[.link] = forkSource
        credits.append(NSAttributedString(string: forkSource.absoluteString + "\n\n", attributes: sourceLink))
        credits.append(NSAttributedString(string: notebook + "\n\n", attributes: body))
        credits.append(NSAttributedString(string: String(localized: "Built with\n\n", bundle: .module), attributes: heading))
        for entry in entries {
            credits.append(NSAttributedString(string: entry.name + "\n", attributes: heading))
            var link = body
            link[.link] = entry.source
            credits.append(NSAttributedString(string: entry.source.host()! + entry.source.path() + "\n", attributes: link))
            credits.append(NSAttributedString(string: entry.licence + "\n\n" + entry.text + "\n\n", attributes: body))
        }
        return credits
    }

    static func showAbout() {
        NSApp.orderFrontStandardAboutPanel(options: [.credits: credits])
    }
    #endif
}

#if os(iOS)
/// Settings › Acknowledgements: Notebook's licence, then each package's, with a link to its source.
struct AcknowledgementsView: View {
    var body: some View {
        List {
            Section {
                Text(Acknowledgements.forkCredit).font(.footnote)
                Link(String(localized: "Hebrew Version Source Code", bundle: .module), destination: Acknowledgements.forkSource)
                Text(Acknowledgements.notebook).font(.footnote)
                    .environment(\.layoutDirection, .leftToRight)
                Link(String(localized: "Source Code", bundle: .module), destination: Acknowledgements.notebookSource)
            } header: {
                Text(String(localized: "Notebook", bundle: .module))
            }
            ForEach(Acknowledgements.entries) { entry in
                Section {
                    Text(entry.text).font(.footnote).environment(\.layoutDirection, .leftToRight)
                    Link(String(localized: "Source Code", bundle: .module), destination: entry.source)
                } header: {
                    Text(entry.name)
                } footer: {
                    Text(entry.licence)
                }
            }
        }
        .navigationTitle(String(localized: "Acknowledgements", bundle: .module))
        .navigationBarTitleDisplayMode(.inline)
    }
}
#endif
