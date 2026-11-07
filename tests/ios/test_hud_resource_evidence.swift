import Foundation
import ImageIO
import CoreGraphics

@main struct TestHUDEvidence {
    static func main() throws {
        let args = Array(CommandLine.arguments.dropFirst())
        precondition(!args.isEmpty && args.count % 5 == 0, "image gold lumber used cap tuples required")
        var count = 0
        for i in stride(from: 0, to: args.count, by: 5) {
            let snapshot = try HUDResourceEvidence.read(Data(contentsOf: URL(fileURLWithPath: args[i])))
            let actual = [snapshot.gold, snapshot.lumber, snapshot.foodUsed, snapshot.foodCap]
            let expected = args[(i+1)...(i+4)].map { Int($0)! }
            precondition(actual == expected, "actual \(actual), expected \(expected)")
            count += 1
        }
        do {
            _ = try HUDResourceEvidence.read(Data("not an image".utf8))
            fatalError("corrupt screenshot accepted")
        } catch { count += 1 }
        // A screenshot with lost orientation metadata must not silently read
        // unrelated side-panel numbers as resource balances.
        let source = CGImageSourceCreateWithURL(URL(fileURLWithPath: args[0]) as CFURL, nil)!
        let raw = CGImageSourceCreateImageAtIndex(source, 0, nil)!
        let unoriented = NSMutableData()
        let destination = CGImageDestinationCreateWithData(unoriented, "public.png" as CFString, 1, nil)!
        CGImageDestinationAddImage(destination, raw, [kCGImagePropertyOrientation: 1] as CFDictionary)
        precondition(CGImageDestinationFinalize(destination))
        do {
            _ = try HUDResourceEvidence.read(unoriented as Data)
            fatalError("lost-orientation screenshot accepted")
        } catch { count += 1 }
        print("PASS \(count) native HUD evidence cases; no device access")
    }
}
