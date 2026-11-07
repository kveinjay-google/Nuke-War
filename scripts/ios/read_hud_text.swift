// Read-only screenshot OCR. Preserve orientation from actual XCTest PNG metadata.
import Foundation
import ImageIO
import Vision

do {
    guard CommandLine.arguments.count == 2 else {
        throw NSError(domain: "hud-ocr", code: 1, userInfo: [NSLocalizedDescriptionKey: "usage: read_hud_text image"])
    }
    let path = CommandLine.arguments[1]
    guard let source = CGImageSourceCreateWithURL(URL(fileURLWithPath: path) as CFURL, nil),
          let image = CGImageSourceCreateImageAtIndex(source, 0, nil) else {
        throw NSError(domain: "hud-ocr", code: 2, userInfo: [NSLocalizedDescriptionKey: "unreadable image"])
    }
    let metadata = CGImageSourceCopyPropertiesAtIndex(source, 0, nil) as? [CFString: Any]
    let raw = (metadata?[kCGImagePropertyOrientation] as? NSNumber)?.uint32Value ?? 1
    guard let orientation = CGImagePropertyOrientation(rawValue: raw) else {
        throw NSError(domain: "hud-ocr", code: 3, userInfo: [NSLocalizedDescriptionKey: "invalid orientation"])
    }
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.recognitionLanguages = ["en-US"]
    request.usesLanguageCorrection = false
    // Only the original resource strip; never read tooltip costs as balances.
    request.regionOfInterest = CGRect(x: 0.58, y: 0.955, width: 0.32, height: 0.045)
    try VNImageRequestHandler(cgImage: image, orientation: orientation).perform([request])
    let rows: [[String: Any]] = (request.results ?? []).compactMap { observation in
        guard let candidate = observation.topCandidates(1).first else { return nil }
        let b = observation.boundingBox
        return ["text": candidate.string, "confidence": candidate.confidence,
                // Vision reports observations relative to this request ROI.
                "x": 0.58 + b.minX * 0.32, "y": 0.955 + b.minY * 0.045,
                "width": b.width * 0.32, "height": b.height * 0.045]
    }
    let data = try JSONSerialization.data(withJSONObject: rows, options: [.sortedKeys])
    FileHandle.standardOutput.write(data)
    print("")
} catch {
    FileHandle.standardError.write("hud-ocr: \(error)\n".data(using: .utf8)!)
    exit(1)
}
