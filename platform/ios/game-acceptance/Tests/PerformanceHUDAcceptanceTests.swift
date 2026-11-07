import XCTest

/// Inspect the actual game overlay; a screenshot also verifies the absence of
/// a background plate, which accessibility cannot describe.
final class PerformanceHUDAcceptanceTests: XCTestCase {
    func testLiveHUDPlacementAndHintRemoval() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        game.setValue(3, forKey: "currentInteractionOptions")
        let gear = game.buttons["rf.touch.settings"]
        if game.state != .runningForeground || !gear.exists {
            game.terminate()
            game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]
            game.launchEnvironment = ["REFROZEN_FPS_REPORT": "2"]
            game.launch()
            let primary = game.buttons["launcher.primary"].firstMatch
            if primary.waitForExistence(timeout: 8) { primary.tap() }
            XCTAssertTrue(gear.waitForExistence(timeout: 65))
        }
        XCTAssertTrue(gear.isHittable, "Requires a loaded map")
        gear.tap()
        game.buttons["rf.touch.settings.tab.1"].tap()
        let performance = game.buttons["rf.touch.option.showPerformance"]
        XCTAssertTrue(performance.isHittable)
        if performance.value as? String != "1" { performance.tap() }
        game.buttons["rf.touch.settings.close"].tap()
        let hud = game.staticTexts["rf.performance"]
        XCTAssertTrue(hud.waitForExistence(timeout: 5))
        let numeric = XCTNSPredicateExpectation(predicate: NSPredicate { _, _ in
            let value = hud.value as? String ?? hud.label
            return value.range(of: "FPS [0-9]+[.][0-9]+   CPU [0-9]+%   RAM [0-9]+ MiB", options: .regularExpression) != nil
        }, object: nil)
        XCTAssertEqual(XCTWaiter.wait(for: [numeric], timeout: 8), .completed)
        XCTAssertLessThan(hud.frame.minX - game.frame.minX, game.frame.width * 0.1)
        XCTAssertLessThan(hud.frame.maxY - game.frame.minY, game.frame.height * 0.25)
        for hint in ["选择 · 拖动框选 / 双指移镜头", "Select · Drag a box / Two fingers to pan"] {
            XCTAssertFalse(game.staticTexts[hint].exists)
        }
        print("PERFORMANCE_HUD " + (hud.value as? String ?? hud.label) + " frame=\(hud.frame)")
        let shot = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        shot.name = "transparent-performance-upper-left-no-idle-hint"
        shot.lifetime = .keepAlways
        add(shot)
    }
}
