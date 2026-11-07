import XCTest

// Only the production native editor is under test. The guest field is a
// copied-text fixture; no full-game or physical-keyboard acceptance is claimed.
final class TextPromptTests: XCTestCase {
    func testCancelConfirmReopen() throws {
        continueAfterFailure = false
        let app = XCUIApplication(bundleIdentifier: "org.refrozen.local.touch-layout-test")
        XCTAssertEqual(app.state, .runningForeground)
        let field = app.textFields["rf.game.text.field"]
        let status = app.staticTexts["rf.fixture.text.status"]
        let reopen = app.buttons["rf.fixture.text.reopen"]
        let cancel = app.alerts.buttons.matching(NSPredicate(format: "label IN %@", ["取消", "Cancel"])).firstMatch
        let done = app.alerts.buttons.matching(NSPredicate(format: "label IN %@", ["确定", "Done"])).firstMatch
        func expectField(_ value: String) {
            XCTAssertTrue(field.waitForExistence(timeout: 8))
            XCTAssertEqual(field.value as? String, value)
        }
        func replace(_ value: String) {
            field.typeText(String(repeating: XCUIKeyboardKey.delete.rawValue, count: 8) + value)
            XCTAssertEqual(field.value as? String, value)
        }
        func expectStatus(_ value: String) {
            let predicate = NSPredicate(format: "label == %@", value)
            let expected = XCTNSPredicateExpectation(predicate: predicate, object: status)
            XCTAssertEqual(XCTWaiter.wait(for: [expected], timeout: 8), .completed,
                           "native text commit must equal \(value)")
        }
        expectField("NukeHour")
        replace("Hero")
        let keyboard = app.keyboards.firstMatch
        let visibility = XCTAttachment(string: "simulator_software_keyboard_visible=\(keyboard.exists)")
        visibility.name = "simulator-keyboard-observation"
        visibility.lifetime = .keepAlways; add(visibility)
        let screen = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        screen.name = "native-editor-before-cancel"; screen.lifetime = .keepAlways; add(screen)
        cancel.tap()
        XCTAssertTrue(field.waitForNonExistence(timeout: 8))
        expectStatus("1:NukeHour:NukeHour")

        reopen.tap(); expectField("NukeHour")
        replace("Hero"); done.tap()
        XCTAssertTrue(field.waitForNonExistence(timeout: 8))
        expectStatus("2:NukeHour:Hero")

        reopen.tap(); expectField("Hero")
        cancel.tap()
        XCTAssertTrue(field.waitForNonExistence(timeout: 8))
        expectStatus("3:Hero:Hero")
    }
}
