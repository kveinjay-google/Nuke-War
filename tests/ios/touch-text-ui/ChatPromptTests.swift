import XCTest

// Real production UIKit and SDL event boundary; not full-game acceptance.
final class ChatPromptTests: XCTestCase {
    func testChatCancelSendReopen() throws {
        continueAfterFailure = false
        let app = XCUIApplication(bundleIdentifier: "org.refrozen.local.touch-layout-test")
        let chat = app.buttons["rf.touch.chat"]
        let field = app.textFields["rf.touch.text.field"]
        let status = app.staticTexts["rf.fixture.text.status"]
        func expect(_ value: String) {
            let expectation = XCTNSPredicateExpectation(predicate: NSPredicate(format: "label == %@", value), object: status)
            XCTAssertEqual(XCTWaiter.wait(for: [expectation], timeout: 8), .completed, "chat event sequence must equal \(value)")
        }
        XCTAssertTrue(chat.waitForExistence(timeout: 8)); chat.tap()
        XCTAssertTrue(field.waitForExistence(timeout: 8), "input button opens native editor directly")
        field.typeText("CancelMe")
        let screenshot = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        screenshot.name = "chat-native-keyboard"; screenshot.lifetime = .keepAlways; add(screenshot)
        app.alerts.buttons.matching(NSPredicate(format: "label IN %@", ["取消", "Cancel"])).firstMatch.tap()
        XCTAssertTrue(field.waitForNonExistence(timeout: 8)); expect("4:")
        chat.tap(); XCTAssertTrue(field.waitForExistence(timeout: 8))
        field.typeText("NukeHour")
        XCTAssertEqual(field.value as? String, "NukeHour")
        app.alerts.buttons.matching(NSPredicate(format: "label IN %@", ["发送", "Send"])).firstMatch.tap()
        XCTAssertTrue(field.waitForNonExistence(timeout: 8)); expect("16:NukeHour")
    }
}
