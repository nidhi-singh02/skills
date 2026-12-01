// Person matte (white = person) for one image, using Apple Vision. macOS 12+ only.
// Build once:  swiftc -O segment.swift -o segment
// Run:         ./segment frame.png matte.png
import Foundation
import Vision
import CoreImage
import AppKit
let args = CommandLine.arguments
let inURL = URL(fileURLWithPath: args[1]); let outURL = URL(fileURLWithPath: args[2])
let ci = CIImage(contentsOf: inURL)!
let req = VNGeneratePersonSegmentationRequest()
req.qualityLevel = .accurate
req.outputPixelFormat = kCVPixelFormatType_OneComponent8
let h = VNImageRequestHandler(ciImage: ci, options: [:])
try h.perform([req])
let mask = req.results!.first!.pixelBuffer
var m = CIImage(cvPixelBuffer: mask)
let sx = ci.extent.width / m.extent.width, sy = ci.extent.height / m.extent.height
m = m.transformed(by: CGAffineTransform(scaleX: sx, y: sy))
let ctx = CIContext()
let cg = ctx.createCGImage(m, from: ci.extent)!
let rep = NSBitmapImageRep(cgImage: cg)
try rep.representation(using: .png, properties: [:])!.write(to: outURL)
print("ok")
