import Foundation
import ImageIO
import Vision

/// Observes the original landscape HUD, never guest memory or synthetic state.
/// Resource changes alone cannot establish a finished match or building identity.
struct HUDResourceEvidence {
    let gold: Int
    let lumber: Int
    let foodUsed: Int
    let foodCap: Int

    static func read(_ data: Data) throws -> HUDResourceEvidence {
        func invalid(_ message: String) -> NSError {
            NSError(domain: "reFrozen.HUD", code: 1,
                    userInfo: [NSLocalizedDescriptionKey: message])
        }
        guard let source = CGImageSourceCreateWithData(data as CFData, nil),
              let image = CGImageSourceCreateImageAtIndex(source, 0, nil) else {
            throw invalid("Cannot decode HUD screenshot")
        }
        let metadata = CGImageSourceCopyPropertiesAtIndex(source, 0, nil) as? [CFString: Any]
        let raw = (metadata?[kCGImagePropertyOrientation] as? NSNumber)?.uint32Value ?? 1
        guard let orientation = CGImagePropertyOrientation(rawValue: raw) else {
            throw invalid("Unknown screenshot orientation")
        }
        let request = VNRecognizeTextRequest()
        request.recognitionLevel = .accurate
        request.recognitionLanguages = ["en-US"]
        request.usesLanguageCorrection = false
        request.regionOfInterest = CGRect(x: 0.58, y: 0.955, width: 0.32, height: 0.045)
        try VNImageRequestHandler(cgImage: image, orientation: orientation).perform([request])
        func number(_ left: Double, _ right: Double, food: Bool = false) throws -> String {
            let values: [String] = (request.results ?? []).compactMap { observation in
                guard let text = observation.topCandidates(1).first, text.confidence >= 0.5 else { return nil }
                // Vision boxes are relative to the request's resource-strip ROI.
                let x = 0.58 + Double(observation.boundingBox.midX) * 0.32
                guard x >= left && x <= right else { return nil }
                let value = text.string.trimmingCharacters(in: .whitespacesAndNewlines)
                let pattern = food ? "^[0-9]+\\s*/\\s*[0-9]+$" : "^[0-9]+$"
                return value.range(of: pattern, options: .regularExpression) != nil ? value : nil
            }
            guard values.count == 1 else { throw invalid("Missing/ambiguous HUD value: \(values)") }
            return values[0]
        }
        let gold = try number(0.59, 0.68)
        let lumber = try number(0.70, 0.79)
        let food = try number(0.84, 0.90, food: true).split(separator: "/")
        guard let g = Int(gold), let l = Int(lumber), food.count == 2,
              let used = Int(food[0].trimmingCharacters(in: .whitespaces)),
              let cap = Int(food[1].trimmingCharacters(in: .whitespaces)) else {
            throw invalid("HUD number overflow or malformed food")
        }
        return HUDResourceEvidence(gold: g, lumber: l, foodUsed: used, foodCap: cap)
    }
}

