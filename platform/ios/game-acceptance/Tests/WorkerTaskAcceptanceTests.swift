import XCTest

/// Normal UIKit player actions. Screenshots and the original task log must be
/// reviewed together; selection assertions alone do not prove harvesting/building.
final class WorkerTaskAcceptanceTests: XCTestCase {
    private let bundle = "org.refrozen.local.kevin.game"
    private func capture(_ name: String) {
        let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        a.name = name; a.lifetime = .keepAlways; add(a)
    }
    func test01PrepareHumanMap() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: bundle)
        game.setValue(3, forKey: "currentInteractionOptions")
        game.terminate()
        game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]
        game.launchEnvironment = ["REFROZEN_TRACE_TOUCH_TARGET": "1", "REFROZEN_FPS_REPORT": "2"]
        game.launch()
        let start = game.buttons["launcher.primary"].firstMatch
        if start.waitForExistence(timeout: 8) { start.tap() }
        XCTAssertTrue(game.buttons["rf.touch.settings"].waitForExistence(timeout: 65))
        let wait = expectation(description: "bounded map loading observation")
        DispatchQueue.main.asyncAfter(deadline: .now() + 30) { wait.fulfill() }
        self.wait(for: [wait], timeout: 35)
        capture("worker-map-baseline-review")
        XCTAssertEqual(game.state, .runningForeground)
    }
    func test02LiveWorkerOperations() throws {
        continueAfterFailure = false
        let game = XCUIApplication(bundleIdentifier: bundle)
        game.setValue(3, forKey: "currentInteractionOptions")
        XCTAssertEqual(game.state, .runningForeground, "Requires visually verified live map")
        let raw = try XCTUnwrap(ProcessInfo.processInfo.environment["RF_WORKER_STEPS"])
        let data = try XCTUnwrap(raw.data(using: .utf8))
        let steps = try XCTUnwrap(JSONSerialization.jsonObject(with: data) as? [[String: Any]])
        XCTAssertTrue(!steps.isEmpty && steps.count <= 80)
        var totalWait: Double = 0
        func point(_ x: Double, _ y: Double) -> XCUICoordinate {
            XCTAssertTrue(x.isFinite && y.isFinite && (0...1).contains(x) && (0...1).contains(y))
            return game.coordinate(withNormalizedOffset: CGVector(dx:x,dy:y))
        }
        for step in steps {
            switch try XCTUnwrap(step["kind"] as? String) {
            case "tap":
                point(try XCTUnwrap(step["x"] as? Double),try XCTUnwrap(step["y"] as? Double)).tap()
            case "drag":
                let from=point(try XCTUnwrap(step["x"] as? Double),try XCTUnwrap(step["y"] as? Double))
                let to=point(try XCTUnwrap(step["toX"] as? Double),try XCTUnwrap(step["toY"] as? Double))
                from.press(forDuration:0.12,thenDragTo:to)
            case "button":
                let b=game.buttons["rf.touch." + (try XCTUnwrap(step["id"] as? String))]
                XCTAssertTrue(b.isHittable);b.tap()
            case "selection":
                let count=try XCTUnwrap(step["count"] as? Int)
                XCTAssertTrue((0...256).contains(count))
                let predicate=NSPredicate(format:"value ENDSWITH %@",";selected=\(count)")
                let ack=XCTNSPredicateExpectation(predicate:predicate,object:game.buttons["rf.touch.settings"])
                XCTAssertEqual(XCTWaiter.wait(for:[ack],timeout:5),.completed,"Expected original selection count \(count)")
            case "capture":capture(try XCTUnwrap(step["name"] as? String))
            case "wait":
                let seconds=try XCTUnwrap(step["seconds"] as? Double)
                totalWait += seconds
                XCTAssertTrue(seconds.isFinite && seconds >= 0 && seconds <= 20 && totalWait <= 180)
                let e=expectation(description:"normal simulation")
                DispatchQueue.main.asyncAfter(deadline:.now()+seconds){e.fulfill()}
                wait(for:[e],timeout:seconds+5)
            default:XCTFail("Unsupported player operation")
            }
            XCTAssertEqual(game.state,.runningForeground)
        }
    }
}
