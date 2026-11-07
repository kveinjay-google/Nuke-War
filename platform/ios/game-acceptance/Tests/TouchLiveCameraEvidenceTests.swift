import XCTest

/// A live-process diagnostic avoids relaunch/loading contention with XCTest.
/// Attachments require visual review: successful delivery is not camera acceptance.
final class TouchLiveCameraEvidenceTests: XCTestCase {
    /// Prepare the original Load screen with a unique saved game highlighted.
    /// Coordinates are from the observed original game, which has no AX tree.
    func testLoadHighlightedSaveAndPinch() throws {
        continueAfterFailure = false
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        XCTAssertEqual(game.state, .runningForeground)
        let before = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        before.name = "load-highlighted-save-before"; before.lifetime = .keepAlways; add(before)
        game.coordinate(withNormalizedOffset: CGVector(dx: 0.861, dy: 0.846)).tap()
        XCTAssertTrue(game.buttons["rf.touch.settings"].firstMatch.waitForExistence(timeout: 65))
        try testLivePinchAndSelection()
    }

    func testLivePinchAndSelection() throws {
        continueAfterFailure = false
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        XCTAssertEqual(game.state, .runningForeground, "Prepare a live unpaused map first")
        let settings = game.buttons["rf.touch.settings"].firstMatch
        func capture(_ name: String) {
            let attachment = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
            attachment.name = name; attachment.lifetime = .keepAlways; add(attachment)
        }
        capture("live-camera-before")
        XCTAssertTrue(settings.exists, "Real map overlay required; inspect initial attachment before retrying")
        game.pinch(withScale: 1.8, velocity: 1)
        capture("live-camera-apart")
        game.pinch(withScale: 0.55, velocity: -1)
        capture("live-camera-together")
        XCTAssertEqual(game.state, .runningForeground)
        game.buttons["rf.touch.menu"].firstMatch.tap()
        capture("live-camera-paused")
    }
}
