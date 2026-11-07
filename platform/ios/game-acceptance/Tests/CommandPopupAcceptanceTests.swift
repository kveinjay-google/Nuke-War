import XCTest

/// Touch-only original command grid. Attachments must be reviewed alongside
/// the owner-dispatch log; a delivered tap is not proof of production success.
final class CommandPopupAcceptanceTests: XCTestCase {
    private let bundle = "org.refrozen.local.kevin.game"
    // Existence alone also matches a hidden, off-screen or covered UIKit view.
    // Require the complete original 4x3 grid to be visible and touchable.
    private func popupUsable(_ game: XCUIApplication) -> Bool {
        let panel = game.otherElements["rf.command.popup"].firstMatch
        guard panel.exists else { return false }
        let bounds = panel.frame
        guard !bounds.isEmpty, !bounds.isNull,
              game.frame.contains(bounds) else { return false }
        return (0..<12).allSatisfy { index in
            let button = game.buttons["rf.command.slot.\(index)"].firstMatch
            return button.exists && button.isEnabled && button.isHittable &&
                !button.frame.isEmpty && bounds.contains(button.frame)
        }
    }
    private func popupHidden(_ game: XCUIApplication) -> Bool {
        let panel = game.otherElements["rf.command.popup"].firstMatch
        if !panel.exists { return true }
        return !panel.isHittable && (0..<12).allSatisfy {
            let button = game.buttons["rf.command.slot.\($0)"].firstMatch
            return !button.exists || !button.isHittable
        }
    }
    private func capture(_ name: String) {
        let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        a.name = "command-popup-" + name; a.lifetime = .keepAlways; add(a)
    }
    func test00ObserveScreen() throws {
        NSLog("Nuke War state: %lu", XCUIApplication(bundleIdentifier:bundle).state.rawValue)
        capture("observe-screen")
    }
    func test01PrepareMap() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: bundle)
        game.setValue(3, forKey: "currentInteractionOptions")
        game.terminate()
        game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]
        game.launchEnvironment = ["REFROZEN_TRACE_TOUCH_TARGET":"1", "REFROZEN_FPS_REPORT":"2"]
        game.launch()
        let start=game.buttons["launcher.primary"].firstMatch
        if start.waitForExistence(timeout:8) { start.tap() }
        XCTAssertTrue(game.buttons["rf.touch.settings"].waitForExistence(timeout:65))
        sleep(8)
        capture("fresh-map")
        XCTAssertEqual(game.state,.runningForeground)
    }
    func test02LiveCommands() throws {
        continueAfterFailure = false
        let game=XCUIApplication(bundleIdentifier:bundle)
        game.setValue(3, forKey:"currentInteractionOptions")
        XCTAssertEqual(game.state,.runningForeground,"Do not take over another foreground app")
        let raw=try XCTUnwrap(ProcessInfo.processInfo.environment["RF_POPUP_STEPS"])
        let data=try XCTUnwrap(raw.data(using:.utf8))
        let steps=try XCTUnwrap(JSONSerialization.jsonObject(with:data) as? [[String:Any]])
        XCTAssertTrue(!steps.isEmpty && steps.count<=50)
        var waited:Double=0
        for step in steps {
            switch try XCTUnwrap(step["kind"] as? String) {
            case "tap":
                let x=try XCTUnwrap(step["x"] as? Double),y=try XCTUnwrap(step["y"] as? Double)
                XCTAssertTrue(x.isFinite && y.isFinite && (0...1).contains(x) && (0...1).contains(y))
                game.coordinate(withNormalizedOffset:CGVector(dx:x,dy:y)).tap()
            case "button":
                let id=try XCTUnwrap(step["id"] as? String)
                let button=game.buttons[id].firstMatch
                XCTAssertTrue(button.waitForExistence(timeout:5) && button.isHittable,"Original or native button \(id)")
                button.tap()
            case "popup":
                let visible=try XCTUnwrap(step["visible"] as? Bool)
                let p=NSPredicate { _,_ in
                    visible ? self.popupUsable(game) : self.popupHidden(game)
                }
                let e=XCTNSPredicateExpectation(predicate:p,object:game)
                let result=XCTWaiter.wait(for:[e],timeout:5)
                // Keep UIKit pixels even on failure; GPU frame readback excludes
                // this overlay and cannot prove whether the player saw it.
                capture(visible ? "visible-grid-check" : "hidden-grid-check")
                if result != .completed {
                    let tree=XCTAttachment(string:game.debugDescription)
                    tree.name="command-popup-failed-accessibility-tree"
                    tree.lifetime = .keepAlways; add(tree)
                }
                XCTAssertEqual(result,.completed,
                    visible ? "All 12 command buttons must be on screen and hittable" :
                              "Popup and command buttons must be untouchable while hidden")
            case "capture": capture(try XCTUnwrap(step["name"] as? String))
            case "wait":
                let seconds=try XCTUnwrap(step["seconds"] as? Double);waited+=seconds
                XCTAssertTrue(seconds.isFinite && seconds>=0 && seconds<=20 && waited<=80)
                let e=expectation(description:"normal simulation")
                DispatchQueue.main.asyncAfter(deadline:.now()+seconds){e.fulfill()}
                wait(for:[e],timeout:seconds+5)
            default:XCTFail("Unsupported normal player operation")
            }
            XCTAssertEqual(game.state,.runningForeground)
        }
    }
}
