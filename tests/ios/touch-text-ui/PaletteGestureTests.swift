import XCTest

// Synthesized touches pass through UIKit's real scroll/hold arbitration.
// The production overlay runs against isolated SDL/guest boundaries only.
final class PaletteGestureTests: XCTestCase {
    func testScrollFromIconsAndHoldToAdd() throws {
        continueAfterFailure = false
        let app = XCUIApplication(bundleIdentifier: "org.refrozen.local.touch-layout-test")
        let status = app.staticTexts["rf.fixture.palette.status"]
        XCTAssertTrue(status.waitForExistence(timeout: 8))
        let scroll = app.scrollViews["rf.touch.palette.scroll"]
        let reserve = scroll.buttons["rf.touch.palette.select"]
        func state() -> [String: Any] {
            let data = (status.value as? String ?? "{}").data(using: .utf8)!
            return (try? JSONSerialization.jsonObject(with: data)) as? [String: Any] ?? [:]
        }
        func expect(_ message: String, _ check: @escaping ([String: Any]) -> Bool) {
            let condition = XCTNSPredicateExpectation(
                predicate: NSPredicate { _, _ in check(state()) }, object: status)
            let result = XCTWaiter.wait(for: [condition], timeout: 8)
            XCTAssertEqual(result, .completed, "\(message): \(state())")
        }
        func preferences() -> NSDictionary { state()["preferences"] as? NSDictionary ?? [:] }
        func capture(_ name: String) {
            let shot = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
            shot.name = name; shot.lifetime = .keepAlways; add(shot)
        }
        func point(_ x: CGFloat, _ y: CGFloat) -> XCUICoordinate {
            app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: x, dy: y))
        }
        if !reserve.isHittable {
            capture("palette-initial-hit-failure")
            print("PALETTE initial accessibility tree: \(app.debugDescription)")
        }
        XCTAssertTrue(reserve.isHittable)
        let initial = preferences()
        // Start on an icon, cross the upper border: this must still scroll.
        let start = reserve.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5))
        let above = point(reserve.frame.midX, scroll.frame.minY - 75)
        start.press(forDuration: 0.01, thenDragTo: above, withVelocity: .fast, thenHoldForDuration: 0)
        expect("swiping an icon scrolls without editing") {
            ($0["offset"] as? Double ?? 0) > 30 && ($0["preview"] as? Bool) == false
        }
        XCTAssertEqual(preferences(), initial, "scroll crossing palette edge must not add controls")
        capture("palette-icon-scroll")
        // Downward icon swipes also browse. Return to the first row.
        let middle = scroll.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.35))
        let below = point(scroll.frame.midX, scroll.frame.maxY + 75)
        middle.press(forDuration: 0.01, thenDragTo: below, withVelocity: .fast, thenHoldForDuration: 0)
        expect("downward browsing returns first row") { abs($0["offset"] as? Double ?? 999) < 1 }
        XCTAssertEqual(preferences(), initial, "downward browse must preserve preferences")
        XCTAssertTrue(reserve.isHittable)
        reserve.tap()
        XCTAssertEqual(preferences(), initial, "short taps do not add or remove")
        // Hold and release inside the palette: no addition.
        reserve.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5)).press(forDuration: 0.55, thenDragTo: scroll.coordinate(withNormalizedOffset: CGVector(dx: 0.6, dy: 0.6)), withVelocity: .slow, thenHoldForDuration: 0.1)
        XCTAssertEqual(preferences(), initial, "held icon released inside stays in reserve")
        let dropX = scroll.frame.minX - 90, dropY = scroll.frame.midY
        print("PALETTE frames app=\(app.frame) scroll=\(scroll.frame) drop=\(dropX),\(dropY)")
        let drop = point(dropX, dropY)
        reserve.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5)).press(forDuration: 0.55, thenDragTo: drop, withVelocity: .slow, thenHoldForDuration: 0.1)
        expect("stationary hold then drag outside adds at physical point") {
            ($0["selectHidden"] as? Bool) == false &&
            ($0["preview"] as? Bool) == false
        }
        capture("palette-held-add")
        // Existing screen-to-palette removal must still work.
        let active = app.buttons["rf.touch.select"]
        XCTAssertTrue(active.isHittable)
        XCTAssertEqual(active.frame.midX, dropX, accuracy: 2, "added control matches screen drop X")
        XCTAssertEqual(active.frame.midY, dropY, accuracy: 2, "added control matches screen drop Y")
        active.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5)).press(forDuration: 0.05, thenDragTo: scroll.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5)))
        expect("screen control dragged into palette is hidden") { ($0["selectHidden"] as? Bool) == true }
        capture("palette-screen-remove")
        app.buttons["rf.fixture.palette.finish"].tap()
    }
}
