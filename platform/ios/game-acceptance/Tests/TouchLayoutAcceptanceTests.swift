import XCTest

/// Uses actual UIKit controls and NSUserDefaults across complete app restarts.
final class TouchLayoutAcceptanceTests: XCTestCase {
    func testCameraGesturesAndRealSelection() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        game.terminate(); game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]; game.launchEnvironment = [:]; game.launch()
        let settings = game.buttons["rf.touch.settings"].firstMatch
        XCTAssertTrue(settings.waitForExistence(timeout: 65))
        func capture(_ name: String) {
            let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot()); a.name=name;a.lifetime = .keepAlways;add(a)
        }
        func point(_ x: Double,_ y: Double) -> XCUICoordinate {game.coordinate(withNormalizedOffset: CGVector(dx:x,dy:y))}
        sleep(7) // HUD allocation precedes completion of map loading.
        XCTAssertTrue((settings.value as? String ?? "").contains("selected=0"))
        capture("camera-01-initial")
        point(0.55,0.30).press(forDuration:0.1,thenDragTo:point(0.65,0.30))
        capture("camera-02-single-pan-right-finger")
        game.pinch(withScale: 1.8, velocity: 1)
        capture("camera-03-pinch-apart")
        game.pinch(withScale: 0.55, velocity: -1)
        capture("camera-04-pinch-together")
        XCTAssertEqual(game.state,.runningForeground)
        // Base centers the camera using a normal player shortcut. Explicit
        // Select provides box selection even before the first unit is picked.
        game.buttons["rf.touch.base"].tap();game.buttons["rf.touch.select"].tap()
        point(0.30,0.25).press(forDuration:0.1,thenDragTo:point(0.72,0.56))
        sleep(1)
        capture("camera-05-box-selection")
        let value=settings.value as? String ?? ""
        XCTAssertNotNil(value.range(of: "selected=[1-9][0-9]*", options: .regularExpression),
                        "Box selection requires a readable positive real selection count")
    }

    func testIndividualVisibilityAndPositionPersist() throws {
        continueAfterFailure = false
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        func button(_ id: String) -> XCUIElement { game.buttons["rf.touch." + id].firstMatch }
        func launchMap() {
            game.terminate()
            game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]
            game.launchEnvironment = [:]
            game.launch()
            XCTAssertTrue(button("settings").waitForExistence(timeout: 65))
        }
        func edit() {
            button("settings").tap()
            XCTAssertTrue(button("edit").waitForExistence(timeout: 5))
            button("edit").tap()
            XCTAssertTrue(button("edit.done").isHittable)
        }
        func capture(_ name: String) {
            let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
            a.name = name; a.lifetime = .keepAlways; add(a)
        }
        launchMap(); edit()
        let attack = button("attack")
        if attack.value as? String == "hidden" { attack.tap() }
        XCTAssertEqual(attack.value as? String, "visible")
        let original = attack.frame
        capture("layout-before-drag")
        // Anchor to the stable application, not the button being moved. XCTest
        // may resolve an element-relative endpoint after its frame has changed.
        let origin = game.coordinate(withNormalizedOffset: .zero)
        let start = origin.withOffset(CGVector(dx: original.midX - game.frame.minX,
                                               dy: original.midY - game.frame.minY))
        let end = origin.withOffset(CGVector(dx: original.midX - game.frame.minX - 45,
                                             dy: original.midY - game.frame.minY - 25))
        start.press(forDuration: 0.15, thenDragTo: end)
        XCTAssertEqual(attack.value as? String, "visible", "Dragging must not hide the icon")
        let moved = attack.frame
        capture("layout-after-drag")
        let geometry = XCTAttachment(string: "original=\(original) moved=\(moved)")
        geometry.name = "layout-drag-geometry"; geometry.lifetime = .keepAlways; add(geometry)
        XCTAssertGreaterThan(abs(moved.midX - original.midX), 20)
        attack.tap(); XCTAssertEqual(attack.value as? String, "hidden")
        capture("layout-hidden-ghost")
        button("edit.done").tap()
        XCTAssertFalse(attack.isHittable)
        launchMap()
        XCTAssertFalse(attack.isHittable, "Hidden state survives cold relaunch")
        edit()
        XCTAssertEqual(attack.value as? String, "hidden")
        XCTAssertEqual(attack.frame.midX, moved.midX, accuracy: 3)
        XCTAssertEqual(attack.frame.midY, moved.midY, accuracy: 3)
        attack.tap(); XCTAssertEqual(attack.value as? String, "visible")
        button("edit.done").tap(); XCTAssertTrue(attack.isHittable)
        capture("layout-restored-custom-position")
    }
}
