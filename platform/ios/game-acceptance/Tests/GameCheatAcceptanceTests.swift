import XCTest

final class GameCheatAcceptanceTests: XCTestCase {
    func testOriginalCheatsOnOfflineMap() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        game.setValue(3, forKey: "currentInteractionOptions")
        game.terminate()
        game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]
        game.launchEnvironment = [:]
        game.launch()
        let start = game.buttons["launcher.primary"]
        if start.waitForExistence(timeout: 8) { start.tap() }
        let gear = game.buttons["rf.touch.settings"]
        XCTAssertTrue(gear.waitForExistence(timeout: 65))
        func shot(_ name: String) {
            let attachment = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
            attachment.name = name; attachment.lifetime = .keepAlways; add(attachment)
        }
        func panel() {
            gear.tap(); game.buttons["rf.touch.language.zh"].tap()
            game.buttons["rf.touch.settings.tab.3"].tap()
        }
        func accepted(_ command: String) {
            let status = game.staticTexts["rf.cheat.status"]
            let button = game.buttons["rf.cheat." + command]
            if !button.isHittable { game.scrollViews.firstMatch.swipeUp() }
            XCTAssertTrue(button.isHittable)
            button.tap()
            let ack = XCTNSPredicateExpectation(predicate: NSPredicate(format: "value CONTAINS %@", "原版已接收"), object: status)
            XCTAssertEqual(XCTWaiter.wait(for: [ack], timeout: 6), .completed)
        }
        shot("before-resource-cheat")
        panel(); shot("original-cheat-panel-zh")
        accepted("greedisgood")
        game.buttons["rf.touch.settings.close"].tap()
        shot("after-resource-cheat-10000")
        panel(); accepted("iseedeadpeople")
        game.buttons["rf.touch.settings.close"].tap()
        shot("after-original-reveal-map")
        panel(); accepted("iseedeadpeople")
        accepted("warpten"); accepted("warpten")
        // Check the English catalogue uses the same original command IDs.
        game.buttons["rf.touch.settings.tab.0"].tap()
        game.buttons["rf.touch.language.en"].tap()
        game.buttons["rf.touch.settings.tab.3"].tap()
        XCTAssertEqual(game.buttons["rf.cheat.greedisgood"].label, "Add gold & lumber")
        shot("original-cheat-panel-en")
        game.buttons["rf.touch.settings.close"].tap()
        XCTAssertEqual(game.state, .runningForeground)
    }
}
