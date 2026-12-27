import Foundation
import CoreText
import CoreGraphics
import ImageIO

// Load one file per process so releases sharing a PostScript name stay isolated.
let args = CommandLine.arguments
let provider = CGDataProvider(url: URL(fileURLWithPath: args[1]) as CFURL)!
let face = CGFont(provider)!
let loose = ["ChmodMonoLoose-Regular", "ChmodMonoTerminal-Regular"].contains(face.postScriptName! as String)
let samples = ["chmod 755 script.sh", "chmod 644 config.yaml", "chmod 600 id_rsa",
               "chmod 4755 binary", "chmod 2755 directory", "chmod 1777 tmp",
               "chmod 4600 secret", "chmod -R 0755 directory", "HTTP 404"]
let size = CGFloat(Int(args[2])!)
let matrixProbe = args.last == "matrix"
let w = matrixProbe ? 420 : Int(size * 30)
let h = matrixProbe ? 144 : Int(size * 33)
let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8,
                    bytesPerRow: w*4, space: CGColorSpace(name: CGColorSpace.sRGB)!,
                    bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
if !matrixProbe {
    ctx.scaleBy(x: 2, y: 2)
    ctx.setFillColor(red: 0.085, green: 0.094, blue: 0.12, alpha: 1)
    ctx.fill(CGRect(x: 0, y: 0, width: w, height: h))
}
let font = CTFontCreateWithGraphicsFont(face, size, nil, nil)
let attrs: [NSAttributedString.Key: Any] = [
    .init(kCTFontAttributeName as String): font,
    .init(kCTForegroundColorAttributeName as String): CGColor(gray: 0.95, alpha: 1)
]
func glyphs(_ s: String, row: Int? = nil) -> [CGGlyph] {
    let line = CTLineCreateWithAttributedString(NSAttributedString(string: s, attributes: attrs))
    let direct = args.count > 4
    if let row, !direct {
        ctx.textPosition = CGPoint(x: size/2, y: size*(15.25-1.6*CGFloat(row)))
        CTLineDraw(line, ctx)
    }
    var ids = [CGGlyph]()
    for run in CTLineGetGlyphRuns(line) as! [CTRun] {
        let n = CTRunGetGlyphCount(run)
        var g = [CGGlyph](repeating: 0, count: n)
        var a = [CGSize](repeating: .zero, count: n)
        CTRunGetGlyphs(run, CFRange(), &g)
        CTRunGetAdvances(run, CFRange(), &a)
        precondition(a.allSatisfy { abs($0.width - size*0.6) < 0.01 }, s)
        if let row, matrixProbe {
            // Compare per-cell transforms at 2x. Keep the same shaped glyphs
            // and rounded cell origins. Leave alpha intact for the mask test.
            ctx.saveGState()
            let scale: CGFloat = row == 0 ? 2 : 1
            if row > 0 { ctx.scaleBy(x: 2, y: row == 2 ? -2 : 2) }
            ctx.setFillColor(gray: 0.85, alpha: 1)
            for i in g.indices {
                let x = 10 + CGFloat(ids.count + i) * round(size * 1.2)
                let y = CGFloat(h - 34 - row * 48)
                ctx.textMatrix = CGAffineTransform(a: scale, b: 0, c: 0,
                    d: row == 2 ? -1 : scale, tx: x * scale / 2,
                    ty: row == 2 ? -y / 2 : y * scale / 2)
                var p = CGPoint.zero
                CTFontDrawGlyphs(font, &g[i], &p, 1, ctx)
            }
            ctx.restoreGState()
        } else if let row, direct {
            var positions = [CGPoint](repeating: .zero, count: n)
            CTRunGetPositions(run, CFRange(), &positions)
            for i in positions.indices {
                positions[i].x += size/2
                positions[i].y += size*(15.25-1.6*CGFloat(row))
            }
            ctx.setFillColor(gray: 0.95, alpha: 1)
            CTFontDrawGlyphs(font, g, positions, n, ctx)
        }
        ids += g
    }
    precondition(ids.count == s.count)
    return ids
}
func checkSamples() {
    for (row,s) in samples.enumerated() {
        let actual = glyphs(s, row: row)
        let plain = s.flatMap { glyphs(String($0)) }
        let changes = actual.indices.filter { actual[$0] != plain[$0] }
        let digits = Array(s).indices.filter { Array(s)[$0].isNumber }
        precondition(changes == (loose || s != "HTTP 404" ? Array(digits.suffix(3)) : []), "\(s) \(changes)")
    }
    // Simulate a terminal shaping just the numeric argument.
    let isolated = glyphs("755", row: 9)
    precondition((isolated != glyphs("7")+glyphs("5")+glyphs("5")) == loose)
}
if matrixProbe {
    precondition(loose && size == 18)
    let text = "888 755 888   4755"
    let first = glyphs(text, row: 0)
    precondition(first == glyphs(text, row: 1))
    precondition(first == glyphs(text, row: 2))
} else {
    checkSamples()
}
let dest = CGImageDestinationCreateWithURL(URL(fileURLWithPath: args[3]) as CFURL, "public.png" as CFString, 1, nil)!
CGImageDestinationAddImage(dest, ctx.makeImage()!, nil)
precondition(CGImageDestinationFinalize(dest))
