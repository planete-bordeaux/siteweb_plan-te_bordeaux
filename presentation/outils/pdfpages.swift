import PDFKit
import AppKit
let args = CommandLine.arguments
let doc = PDFDocument(url: URL(fileURLWithPath: args[1]))!
let out = args[2]
let pages = args[3].split(separator: ",").compactMap { Int($0) }
for p in pages {
    guard let page = doc.page(at: p - 1) else { continue }
    let img = page.thumbnail(of: NSSize(width: 960, height: 540), for: .mediaBox)
    guard let tiff = img.tiffRepresentation, let rep = NSBitmapImageRep(data: tiff),
          let png = rep.representation(using: .png, properties: [:]) else { continue }
    try! png.write(to: URL(fileURLWithPath: "\(out)/p\(String(format: "%02d", p)).png"))
}
print("pages:", doc.pageCount)
