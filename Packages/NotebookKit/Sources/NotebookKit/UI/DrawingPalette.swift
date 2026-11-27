#if os(macOS)
import AppKit
import SwiftUI

/// The pencil in the toolbar, as in Notes: on while the note or the PDF is drawn on.
struct DrawingToggle: View {
    let workspace: Workspace

    var body: some View {
        Toggle(isOn: Binding(get: { workspace.isDrawingInFront }, set: { _ in workspace.toggleDrawing() })) {
            Label(String(localized: "Drawing", bundle: .module), systemImage: "pencil.tip.crop.circle")
        }
        .help(workspace.isDrawingInFront ? String(localized: "Stop drawing (Esc)", bundle: .module) : workspace.note == nil ? String(localized: "Draw on the PDF", bundle: .module) : String(localized: "Draw in the note", bundle: .module))
    }
}

/// The drawing tools on the Mac, floating at the bottom of the note or the PDF while you draw, as Notes has them: what
/// draws, its width and colour, and Done. The iPad's tool picker is PencilKit's own; the Mac has none.
struct DrawingPalette: View {
    let workspace: Workspace
    @Bindable private var tools = DrawingTools.shared
    @Environment(\.colorScheme) private var colorScheme

    var body: some View {
        HStack(spacing: 10) {
            Picker(String(localized: "Tool", bundle: .module), selection: $tools.tool) {
                ForEach(DrawingTools.Tool.allCases) { tool in
                    Label(tool.name, systemImage: tool.symbol).tag(tool)
                }
            }
            .pickerStyle(.segmented)
            .labelStyle(.iconOnly)
            .labelsHidden()
            .fixedSize()
            .help(tools.tool.name)

            Divider().frame(height: 20)

            widthMenu
            if tools.tool == .eraser {
                Picker(String(localized: "Eraser", bundle: .module), selection: $tools.eraser) {
                    ForEach(DrawingTools.Eraser.allCases) { eraser in Text(eraser.name).tag(eraser) }
                }
                .labelsHidden()
                .fixedSize()
            } else {
                HStack(spacing: 6) {
                    ForEach(Array(DrawingTools.palette.enumerated()), id: \.offset) { _, color in swatch(color) }
                    ColorPicker(String(localized: "Colour", bundle: .module), selection: Binding(get: { Color(nsColor: tools.color) }, set: { tools.color = NSColor($0) }), supportsOpacity: false)
                        .labelsHidden()
                        .controlSize(.small)
                        .help(String(localized: "Other colour", bundle: .module))
                }
            }

            Divider().frame(height: 20)

            Button(String(localized: "Done", bundle: .module)) {
                if workspace.isDrawing { workspace.editor.endDrawing() } else { workspace.drawsOnPDF = nil }
            }
            .buttonStyle(.borderedProminent)
            .keyboardShortcut(.cancelAction)
        }
        .padding(.horizontal, 14)
        .padding(.vertical, 8)
        .glassEffect(.regular, in: .capsule)
    }

    private var widthMenu: some View {
        AppMenuButton {
            for (level, name) in [String(localized: "Fine", bundle: .module), String(localized: "Medium", bundle: .module), String(localized: "Bold", bundle: .module)].enumerated() {
                MenuEntry(name, checked: tools.widthLevel == level) { tools.widthLevel = level }
            }
        } label: {
            Image(systemName: "lineweight")
        }
        .buttonStyle(.borderless)
        .fixedSize()
        .help(String(localized: "Width", bundle: .module))
        .accessibilityLabel(String(localized: "Width", bundle: .module))
    }

    private func swatch(_ color: NSColor) -> some View {
        let selected = tools.color.hexValue == color.hexValue
        // Black ink is drawn white in dark mode, as PencilKit draws it; on a PDF's page, which is paper, it stays black.
        let rgba = color.rgba
        let shown = colorScheme == .dark && workspace.isDrawing && rgba.red + rgba.green + rgba.blue < 0.4 ? NSColor.white : color
        return Button { tools.color = color } label: {
            Circle()
                .fill(Color(nsColor: shown))
                .frame(width: 18, height: 18)
                .padding(2.5)
                .overlay(Circle().strokeBorder(selected ? Color.accentColor : .clear, lineWidth: 2))
                .contentShape(.circle)
        }
        .buttonStyle(.plain)
        .accessibilityLabel(color.accessibilityName)
        .accessibilityAddTraits(selected ? .isSelected : [])
    }
}
#endif
