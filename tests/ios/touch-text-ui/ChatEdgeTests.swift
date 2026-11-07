import XCTest

// Queue-pressure behavior is a fixture; actual sender and UIKit actions are production.
final class ChatEdgeTests: XCTestCase {
    func testBoundsGuardsAndRejectedByte() throws {
        continueAfterFailure = false
        let app = XCUIApplication(bundleIdentifier: "org.refrozen.local.touch-layout-test")
        let chat = app.buttons["rf.touch.chat"]
        let field = app.textFields["rf.touch.text.field"]
        let status = app.staticTexts["rf.fixture.text.status"]
        let send = app.alerts.buttons.matching(NSPredicate(format: "label IN %@", ["发送", "Send"])).firstMatch
        let cancel = app.alerts.buttons.matching(NSPredicate(format: "label IN %@", ["取消", "Cancel"])).firstMatch
        func expect(_ value: String) {
            let expectation = XCTNSPredicateExpectation(predicate: NSPredicate(format: "label == %@", value), object: status)
            XCTAssertEqual(XCTWaiter.wait(for: [expectation], timeout: 8), .completed, "chat edge event sequence must equal \(value)")
        }
        XCTAssertTrue(chat.waitForExistence(timeout: 8)); chat.tap()
        XCTAssertTrue(field.waitForExistence(timeout: 8))
        XCTAssertFalse(send.isEnabled, "empty chat cannot send")
        field.typeText(String(repeating: "a", count: 128))
        XCTAssertFalse(send.isEnabled, "128 encoded bytes cannot send")
        field.typeText(XCUIKeyboardKey.delete.rawValue)
        XCTAssertTrue(send.isEnabled, "127 encoded bytes can send")
        cancel.tap(); XCTAssertTrue(field.waitForNonExistence(timeout: 8)); expect("4:")
        chat.tap(); XCTAssertTrue(field.waitForExistence(timeout: 8))
        field.typeText("ABCD"); send.tap()
        XCTAssertTrue(field.waitForNonExistence(timeout: 8)); expect("9:A")
    }
}
