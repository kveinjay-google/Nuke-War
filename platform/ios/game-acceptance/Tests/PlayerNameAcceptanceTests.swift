import XCTest
final class PlayerNameAcceptanceTests: XCTestCase {
    func testProfileFieldShowsKeyboard() throws {
        continueAfterFailure = false
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        // Continuous SDL rendering never promises UIKit event-loop quiescence.
        // Xcode 26 test-only interaction flags skip pre/post idle waits;
        // all native keyboard/value assertions and normal touch delivery remain.
        game.setValue(3, forKey: "currentInteractionOptions")
        XCTAssertEqual(game.state, .runningForeground)
        game.coordinate(withNormalizedOffset: CGVector(dx: 0.27, dy: 0.52)).tap()
        Thread.sleep(forTimeInterval: 20)
        game.coordinate(withNormalizedOffset: CGVector(dx: 0.85, dy: 0.233)).tap()
        Thread.sleep(forTimeInterval: 3)
        // Existing profiles open the normal single-player menu first.
        game.coordinate(withNormalizedOffset: CGVector(dx: 0.95, dy: 0.195)).tap()
        Thread.sleep(forTimeInterval: 2)
        game.coordinate(withNormalizedOffset: CGVector(dx: 0.145, dy: 0.355)).tap()
        let field = game.textFields["rf.game.text.field"]
        XCTAssertTrue(field.waitForExistence(timeout: 8), "Guest profile edit must open native editor")
        XCTAssertTrue(game.keyboards.firstMatch.waitForExistence(timeout: 8))
        XCTAssertEqual(field.value as? String, "Nuke Hour")
        let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        a.name = "profile-native-keyboard"; a.lifetime = .keepAlways; add(a)
        let cancel = game.alerts.buttons.matching(NSPredicate(format: "label IN %@", ["取消", "Cancel"])).firstMatch
        XCTAssertTrue(cancel.exists)
        field.typeText("Nuke Verify")
        cancel.tap()
        XCTAssertTrue(field.waitForNonExistence(timeout: 5))
        Thread.sleep(forTimeInterval: 1)
        game.coordinate(withNormalizedOffset: CGVector(dx: 0.145, dy: 0.355)).tap()
        XCTAssertTrue(field.waitForExistence(timeout: 8))
        XCTAssertEqual(field.value as? String, "Nuke Hour", "Cancel preserves guest text")
        field.typeText("Nuke Verify")
        let done = game.alerts.buttons.matching(NSPredicate(format: "label IN %@", ["确定", "Done"])).firstMatch
        done.tap()
        Thread.sleep(forTimeInterval: 2)
        game.coordinate(withNormalizedOffset: CGVector(dx: 0.145, dy: 0.355)).tap()
        XCTAssertTrue(field.waitForExistence(timeout: 8))
        XCTAssertEqual(field.value as? String, "Nuke Verify", "Done updates real guest field")
        field.typeText("Nuke Hour")
        done.tap()
        Thread.sleep(forTimeInterval: 2)
        game.coordinate(withNormalizedOffset: CGVector(dx: 0.145, dy: 0.355)).tap()
        XCTAssertTrue(field.waitForExistence(timeout: 8))
        XCTAssertEqual(field.value as? String, "Nuke Hour")
        cancel.tap()
    }
}
