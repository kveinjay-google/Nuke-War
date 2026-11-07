import XCTest

/// Normal player input against an existing foreground match. Screenshot review
/// of terrain/minimap is mandatory: input delivery alone is not camera success.
final class TouchCameraAcceptanceTests: XCTestCase {
    private let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")

    private func capture(_ name: String) {
        let image = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        image.name = "camera-current-" + name
        image.lifetime = .keepAlways
        add(image)
    }

    private func settle(_ seconds: Double) {
        let ready = expectation(description: "observe ordinary camera simulation")
        DispatchQueue.main.asyncAfter(deadline: .now() + seconds) { ready.fulfill() }
        wait(for: [ready], timeout: seconds + 3)
    }

    private func requireMap() {
        continueAfterFailure = false
        XCTAssertEqual(game.state, .runningForeground, "Never take over another app or relaunch a lost match")
        let settings = game.buttons["rf.touch.settings"].firstMatch
        XCTAssertTrue(settings.isHittable, "Prepare a live unpaused map with controls visible")
        capture("initial-review")
    }

    /// Public XCTest exposes single-pointer drag and pinch, but no parallel
    /// two-finger translation. This case deliberately does not claim that test.
    func testLiveSingleFingerAndJoystick() throws {
        requireMap()
        let cancel = game.buttons["rf.touch.escape"].firstMatch
        XCTAssertTrue(cancel.isHittable)
        cancel.tap() // Clear selection AND explicit initial box-selection mode.
        settle(0.5)
        let settings = game.buttons["rf.touch.settings"].firstMatch
        XCTAssertTrue((settings.value as? String ?? "").contains("selected=0"))
        capture("single-before")
        func point(_ x: Double, _ y: Double) -> XCUICoordinate {
            game.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y))
        }
        point(0.48, 0.36).press(forDuration: 0.05, thenDragTo: point(0.62, 0.36), withVelocity: 100, thenHoldForDuration: 0)
        settle(0.3); capture("single-right-after")
        settle(2); capture("single-right-released")
        point(0.62, 0.36).press(forDuration: 0.05, thenDragTo: point(0.48, 0.36), withVelocity: 100, thenHoldForDuration: 0)
        settle(0.3); capture("single-left-after")
        point(0.48, 0.30).press(forDuration: 0.05, thenDragTo: point(0.48, 0.45), withVelocity: 100, thenHoldForDuration: 0)
        settle(0.3); capture("single-down-after")
        point(0.48, 0.45).press(forDuration: 0.05, thenDragTo: point(0.48, 0.30), withVelocity: 100, thenHoldForDuration: 0)
        settle(0.3); capture("single-up-after")
        XCTAssertTrue((settings.value as? String ?? "").contains("selected=0"), "Camera drags must not box-select or issue commands")

        let stick = game.buttons["rf.touch.joystick"].firstMatch
        XCTAssertTrue(stick.isHittable, "Enable camera joystick in the icon palette before this test")
        capture("joystick-before")
        for (name, dx, dy) in [("right", 0.42, 0.0), ("left", -0.42, 0.0),
                               ("down", 0.0, 0.42), ("up", 0.0, -0.42)] {
            let center = stick.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5))
            let end = stick.coordinate(withNormalizedOffset: CGVector(dx: 0.5 + dx, dy: 0.5 + dy))
            center.press(forDuration: 0.05, thenDragTo: end, withVelocity: 250, thenHoldForDuration: 0.8)
            settle(0.3); capture("joystick-" + name + "-after")
            settle(2); capture("joystick-" + name + "-released")
            XCTAssertTrue(stick.isHittable, "Moving the stick must not open the layout editor")
            XCTAssertTrue((settings.value as? String ?? "").contains("selected=0"))
        }
        XCTAssertEqual(game.state, .runningForeground)
        // Leave the real map running. Never manufacture a gameplay result.
    }
}
