import XCTest

final class TouchCatalogueAcceptanceTests: XCTestCase {
    func testRuntimeOptionsPersistAndDisable() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        game.setValue(3, forKey: "currentInteractionOptions")
        game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]
        game.launchEnvironment = [:]
        let gear = game.buttons["rf.touch.settings"]
        let primary = game.buttons["launcher.primary"]
        func launch() {
            game.terminate(); game.launch()
            if primary.waitForExistence(timeout: 8) { primary.tap() }
            XCTAssertTrue(gear.waitForExistence(timeout: 65))
        }
        func options() {
            gear.tap(); game.buttons["rf.touch.settings.tab.1"].tap()
        }
        func option(_ id: String) -> XCUIElement { game.buttons["rf.touch.option." + id] }
        func set(_ id: String, _ on: Bool) {
            let row = option(id)
            if !row.isHittable { game.scrollViews.firstMatch.swipeUp() }
            XCTAssertTrue(row.isHittable)
            if (row.value as? String == "1") != on { row.tap() }
            let expected = XCTNSPredicateExpectation(predicate: NSPredicate(format: "value == %@", on ? "1" : "0"), object: row)
            XCTAssertEqual(XCTWaiter.wait(for: [expected], timeout: 4), .completed, id)
        }
        let hud = game.staticTexts["rf.performance"]
        launch(); options()
        for id in ["showPerformance", "hideControls", "invertMouseY"] { set(id, false) }
        game.buttons["rf.touch.settings.close"].tap()
        XCTAssertFalse(hud.exists)
        XCTAssertTrue(game.buttons["rf.touch.select"].isHittable)
        options()
        for id in ["showPerformance", "hideControls", "invertMouseY"] { set(id, true) }
        game.buttons["rf.touch.settings.close"].tap()
        XCTAssertFalse(game.buttons["rf.touch.select"].exists)
        XCTAssertFalse(game.buttons["rf.touch.collapse"].exists)
        XCTAssertTrue(gear.isHittable)
        XCTAssertTrue(hud.waitForExistence(timeout: 5))
        let numeric = XCTNSPredicateExpectation(predicate: NSPredicate { _, _ in
            let text = hud.value as? String ?? hud.label
            return text.range(of: "FPS [0-9]+[.][0-9]+   CPU [0-9]+%   RAM [0-9]+ MiB", options: .regularExpression) != nil
        }, object: nil)
        XCTAssertEqual(XCTWaiter.wait(for: [numeric], timeout: 8), .completed)
        print("PERFORMANCE actual " + (hud.value as? String ?? hud.label))
        let shot = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        shot.name = "runtime-performance-hidden-controls"; shot.lifetime = .keepAlways; add(shot)
        launch()
        XCTAssertFalse(game.buttons["rf.touch.select"].exists)
        XCTAssertFalse(game.buttons["rf.touch.joystick"].exists)
        XCTAssertTrue(hud.waitForExistence(timeout: 5))
        options()
        for id in ["showPerformance", "hideControls", "invertMouseY"] {
            XCTAssertEqual(option(id).value as? String, "1", "Cold launch must restore " + id)
            set(id, false)
        }
        game.buttons["rf.touch.settings.close"].tap()
        XCTAssertFalse(hud.exists)
        XCTAssertTrue(game.buttons["rf.touch.select"].isHittable)
        XCTAssertTrue(game.buttons["rf.touch.joystick"].isHittable)
        XCTAssertEqual(game.state, .runningForeground)
    }

    func testSettingsAndPaletteOnRealMap() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        game.setValue(3, forKey: "currentInteractionOptions")
        game.terminate()
        game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]
        game.launchEnvironment = [:]
        game.launch()
        let primary = game.buttons["launcher.primary"]
        if primary.waitForExistence(timeout: 8) { primary.tap() }
        let gear = game.buttons["rf.touch.settings"]
        XCTAssertTrue(gear.waitForExistence(timeout: 65), "Real map HUD must be ready")
        func shot(_ name: String) {
            let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
            a.name = name; a.lifetime = .keepAlways; add(a)
        }
        func button(_ id: String) -> XCUIElement {
            let element = game.buttons[id].firstMatch
            XCTAssertTrue(element.waitForExistence(timeout: 5), id)
            return element
        }
        func operations() {
            gear.tap(); button("rf.touch.settings.tab.1").tap()
        }
        func toggle(_ id: String, _ wanted: Bool) {
            let element = game.buttons["rf.touch.option." + id]
            if !element.isHittable { game.scrollViews.firstMatch.swipeUp() }
            XCTAssertTrue(element.isHittable, id)
            if (element.value as? String == "1") != wanted { element.tap() }
            let settled = NSPredicate(format: "value == %@", wanted ? "1" : "0")
            let state = XCTNSPredicateExpectation(predicate: settled, object: element)
            let result = XCTWaiter.wait(for: [state], timeout: 3)
            print("SETTINGS \(id) wanted=\(wanted) observed=\(element.value ?? "nil") frame=\(element.frame)")
            shot("option-" + id)
            XCTAssertEqual(result, .completed, "Switch must settle at requested value")
        }
        operations()
        toggle("hideControls", true)
        toggle("showPerformance", true)
        toggle("invertMouseY", true)
        shot("runtime-options-enabled")
        // Header can be scrolled off while reaching the third option.
        let close = game.buttons["rf.touch.settings.close"]
        if !close.isHittable { game.scrollViews.firstMatch.swipeDown() }
        close.tap()
        XCTAssertFalse(game.buttons["rf.touch.select"].exists)
        XCTAssertFalse(game.buttons["rf.touch.joystick"].exists)
        XCTAssertFalse(game.buttons["rf.touch.collapse"].exists)
        XCTAssertTrue(gear.isHittable, "Gear is the restoration entry")
        let hud = game.staticTexts["rf.performance"]
        XCTAssertTrue(hud.waitForExistence(timeout: 5))
        let valid = NSPredicate { _, _ in
            let value = hud.value as? String ?? hud.label
            return value.contains("FPS ") && value.contains("CPU ") && value.contains("RAM ") && !value.contains("—")
        }
        expectation(for: valid, evaluatedWith: nil)
        waitForExpectations(timeout: 8)
        shot("performance-controls-hidden")
        operations()
        toggle("hideControls", false)
        toggle("invertMouseY", false)
        if !close.isHittable { game.scrollViews.firstMatch.swipeDown() }
        close.tap()
        let attack = button("rf.touch.attack")
        attack.press(forDuration: 0.8)
        XCTAssertTrue(game.otherElements["rf.touch.palette"].waitForExistence(timeout: 5))
        let reserve = button("rf.touch.palette.move")
        let scroll = game.scrollViews["rf.touch.palette.scroll"]
        for _ in 0..<5 { if reserve.isHittable { break }; scroll.swipeUp() }
        XCTAssertTrue(reserve.isHittable)
        if reserve.value as? String == "added" { reserve.tap() }
        reserve.tap()
        XCTAssertEqual(reserve.value as? String, "added")
        button("rf.touch.edit.picker").tap() // fold the reserve before moving canvas controls
        let move = button("rf.touch.move")
        let original = move.frame
        let target = game.coordinate(withNormalizedOffset: CGVector(dx: 0.70, dy: 0.47))
        move.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5)).press(forDuration: 0.1, thenDragTo: target)
        button("rf.touch.edit.done").tap()
        XCTAssertGreaterThan(abs(move.frame.midX - original.midX), 20)
        let saved = move.frame
        shot("custom-layout-saved")
        // Normal joystick gesture must leave edit mode closed and release on lift.
        let stick = button("rf.touch.joystick")
        stick.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5)).press(forDuration: 0.05, thenDragTo: stick.coordinate(withNormalizedOffset: CGVector(dx: 0.85, dy: 0.5)))
        XCTAssertFalse(game.buttons["rf.touch.edit.done"].exists)
        game.terminate(); game.launch()
        if primary.waitForExistence(timeout: 8) { primary.tap() }
        XCTAssertTrue(gear.waitForExistence(timeout: 65))
        XCTAssertTrue(move.waitForExistence(timeout: 5))
        XCTAssertEqual(move.frame.midX, saved.midX, accuracy: 3)
        XCTAssertEqual(move.frame.midY, saved.midY, accuracy: 3)
        XCTAssertTrue(hud.waitForExistence(timeout: 5))
        shot("layout-and-performance-after-cold-launch")
        XCTAssertEqual(game.state, .runningForeground)
    }
}
