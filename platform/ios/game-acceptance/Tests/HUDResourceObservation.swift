import XCTest

extension XCTestCase {
    func observeHUD(_ name: String) throws -> HUDResourceEvidence {
        let screenshot = XCUIScreen.main.screenshot()
        let image = XCTAttachment(screenshot: screenshot)
        image.name = "hud-" + name; image.lifetime = .keepAlways; add(image)
        let result = try HUDResourceEvidence.read(screenshot.pngRepresentation)
        let text = XCTAttachment(string: "gold=\(result.gold);lumber=\(result.lumber);food=\(result.foodUsed)/\(result.foodCap)")
        text.name = "hud-values-" + name; text.lifetime = .keepAlways; add(text)
        return result
    }
}
