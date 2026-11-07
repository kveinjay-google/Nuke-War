import XCTest

/// Real UIKit input on a fresh, bounded map observation. Trace rows and screenshots
/// must be reviewed: a delivered tap alone does not prove gather/attack semantics.
final class TouchNativeRoutingTests: XCTestCase {
    func test01UIKitTapReachesOriginalPicker() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        game.terminate()
        game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]
        game.launchEnvironment = ["REFROZEN_TRACE_TOUCH_QUEUE": "1",
                                  "REFROZEN_TRACE_TOUCH_TARGET": "1"]
        game.launch()
        let settings = game.buttons["rf.touch.settings"].firstMatch
        expectation(for: NSPredicate(format: "hittable == true"), evaluatedWith: settings)
        waitForExpectations(timeout: 60)
        func observe(_ seconds: TimeInterval) {
            let done = expectation(description: "observe real map")
            DispatchQueue.main.asyncAfter(deadline: .now() + seconds) { done.fulfill() }
            wait(for: [done], timeout: seconds + 5)
        }
        func capture(_ name: String) {
            let shot = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
            shot.name = "native-routing-" + name; shot.lifetime = .keepAlways; add(shot)
        }
        observe(10)
        capture("map-before-input")
        let select = game.buttons["rf.touch.select"].firstMatch
        XCTAssertTrue(select.isHittable); select.tap()
        // Distinct points observed in the ordinary starting world viewport.
        // Do not infer object identities from coordinates; inspect picker traces.
        for point in [CGVector(dx: 0.49, dy: 0.40), CGVector(dx: 0.60, dy: 0.28)] {
            game.coordinate(withNormalizedOffset: point).tap()
            observe(1)
        }
        capture("after-native-taps")
        XCTAssertEqual(game.state, .runningForeground)
        let menu = game.buttons["rf.touch.menu"].firstMatch
        XCTAssertTrue(menu.isHittable); menu.tap()
        capture("paused-checkpoint")
    }

    /// Normal explicit right-command control, without altering game state.
    /// Gold totals and worker motion require review of the attached frames.
    func test02ExplicitWorkerGather() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        game.terminate()
        game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]
        game.launchEnvironment = ["REFROZEN_TRACE_TOUCH_QUEUE": "1", "REFROZEN_TRACE_TOUCH_TARGET": "1"]
        game.launch()
        let settings = game.buttons["rf.touch.settings"].firstMatch
        expectation(for: NSPredicate(format: "hittable == true"), evaluatedWith: settings)
        waitForExpectations(timeout: 60)
        func observe(_ seconds: TimeInterval) {
            let done = expectation(description: "observe gather")
            DispatchQueue.main.asyncAfter(deadline: .now() + seconds) { done.fulfill() }
            wait(for: [done], timeout: seconds + 5)
        }
        func capture(_ name: String) {
            let shot = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
            shot.name = "explicit-gather-" + name; shot.lifetime = .keepAlways; add(shot)
        }
        observe(8)
        game.buttons["rf.touch.select"].tap()
        game.coordinate(withNormalizedOffset: CGVector(dx: 0.49, dy: 0.40)).tap()
        observe(1); capture("selected-worker")
        game.buttons["rf.touch.command"].tap()
        game.coordinate(withNormalizedOffset: CGVector(dx: 0.60, dy: 0.28)).tap()
        observe(5); capture("after-command")
        observe(15); capture("after-return-cycle")
        XCTAssertEqual(game.state, .runningForeground)
        game.buttons["rf.touch.menu"].tap()
        capture("paused")
    }


    /// Full-screen coordinates observed on Air. Ordinary HUD actions only.
    /// Queue, resource cost and finished units/building need screenshot review.
    func test03TrainAndBuildFromNativeHUD() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        game.terminate(); game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]
        game.launchEnvironment = [:]; game.launch()
        let settings = game.buttons["rf.touch.settings"].firstMatch
        expectation(for: NSPredicate(format: "hittable == true"), evaluatedWith: settings)
        waitForExpectations(timeout: 60)
        func observe(_ seconds: TimeInterval) {
            let done = expectation(description: "observe economy")
            DispatchQueue.main.asyncAfter(deadline: .now() + seconds) { done.fulfill() }
            wait(for: [done], timeout: seconds + 5)
        }
        func tap(_ x: Double, _ y: Double) {
            game.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y)).tap()
        }
        func capture(_ name: String) {
            let shot = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
            shot.name = "native-economy-" + name; shot.lifetime = .keepAlways; add(shot)
        }
        observe(8)
        // Keep command HUD reachable regardless of a previously open cluster.
        for (group, item) in [(2, "group1"), (3, "skillQ"), (4, "item7")] {
            if game.buttons["rf.touch." + item].firstMatch.isHittable {
                game.buttons["rf.touch.group.\(group)"].tap()
            }
        }
        game.buttons["rf.touch.select"].tap()
        tap(0.32, 0.59); capture("townhall")
        let initial = try observeHUD("economy-before-training")
        tap(0.80, 0.81); capture("training-request")
        observe(20); capture("trained-worker")
        let trained = try observeHUD("economy-trained")
        XCTAssertEqual(trained.gold, initial.gold - 75)
        XCTAssertEqual(trained.foodUsed, initial.foodUsed + 1)
        tap(0.49, 0.40); capture("builder")
        tap(0.80, 0.94); capture("build-grid")
        tap(0.80, 0.87); capture("farm-ghost")
        // The old point overlapped the town hall: preview never spent resources.
        // Air observation at this open point spent80gold/20wood and started construction.
        tap(0.74, 0.53); capture("placement")
        observe(40); capture("construction-result")
        let built = try observeHUD("economy-after-construction")
        XCTAssertEqual(built.gold, trained.gold - 80)
        XCTAssertEqual(built.lumber, trained.lumber - 20)
        // Cost alone is insufficient: a completed Human Farm adds6 supply.
        // Screenshots still establish building identity and working builder.
        XCTAssertEqual(built.foodCap, trained.foodCap + 6)
        XCTAssertEqual(game.state, .runningForeground)
        game.buttons["rf.touch.menu"].tap(); capture("paused")
    }

    func test04ContextualGatherWithoutOrderButton() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        game.terminate();game.launchArguments=["-loadfile","Maps/(2)BootyBay.w3m"]
        game.launchEnvironment=["REFROZEN_TRACE_TOUCH_TARGET":"1"]
        game.launch()
        XCTAssertTrue(game.buttons["rf.touch.settings"].waitForExistence(timeout:65))
        func capture(_ name:String){let a=XCTAttachment(screenshot:XCUIScreen.main.screenshot());a.name=name;a.lifetime = .keepAlways;add(a)}
        func tap(_ x:Double,_ y:Double){game.coordinate(withNormalizedOffset:CGVector(dx:x,dy:y)).tap()}
        func observe(_ seconds:TimeInterval){let done=expectation(description:"observe resource cycle");DispatchQueue.main.asyncAfter(deadline:.now()+seconds){done.fulfill()};wait(for:[done],timeout:seconds+5)}
        observe(8)
        let initial = try observeHUD("context-before-gather")
        game.buttons["rf.touch.select"].tap()
        tap(0.49,0.40);capture("context-worker-selected")
        tap(0.60,0.28);observe(24);capture("context-gold-after-return")
        let mined = try observeHUD("context-mined")
        XCTAssertGreaterThan(mined.gold, initial.gold)
        // Select another friendly worker: it must select rather than command.
        tap(0.455,0.40);capture("context-friendly-worker")
        // Air original picker confirmed LTlt here;(.27,.20) only hit ground.
        tap(0.1375,0.175);observe(45);capture("context-wood-after-return")
        let harvested = try observeHUD("context-harvested")
        XCTAssertGreaterThan(harvested.lumber, initial.lumber)
        XCTAssertEqual(game.state,.runningForeground)
        game.buttons["rf.touch.menu"].tap();capture("context-paused")
    }

    func test05ContextualTreeTrunkTargets() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier:"org.refrozen.local.kevin.game")
        game.terminate(); game.launchArguments=["-loadfile","Maps/(2)BootyBay.w3m"]
        game.launchEnvironment=["REFROZEN_TRACE_TOUCH_TARGET":"1"]; game.launch()
        XCTAssertTrue(game.buttons["rf.touch.settings"].waitForExistence(timeout:65))
        func waitWorld(_ seconds:TimeInterval){let e=expectation(description:"ordinary harvesting");DispatchQueue.main.asyncAfter(deadline:.now()+seconds){e.fulfill()};wait(for:[e],timeout:seconds+5)}
        func tap(_ x:Double,_ y:Double){game.coordinate(withNormalizedOffset:CGVector(dx:x,dy:y)).tap()}
        func shot(_ name:String){let a=XCTAttachment(screenshot:XCUIScreen.main.screenshot());a.name=name;a.lifetime = .keepAlways;add(a)}
        waitWorld(8);game.buttons["rf.touch.select"].tap();tap(0.49,0.40)
        // UIKit delivery precedes the guest queue and the accessibility refresh.
        // The real failure trace showed selected-count=1 after the immediate read.
        let selected = expectation(for: NSPredicate { _, _ in
            let value = game.buttons["rf.touch.settings"].value as? String ?? ""
            return value.range(of: "selected=[1-9][0-9]*", options: .regularExpression) != nil
        }, evaluatedWith: nil)
        wait(for: [selected], timeout: 5)
        shot("tree-worker-before-command")
        let initial = try observeHUD("tree-before-command")
        // This canopy point hit LTlt in the full Mac game. Air must independently
        // confirm the picker and increased lumber in trace/screenshots. Send one
        // command so subsequent ground taps cannot obscure the resource cycle.
        tap(0.1375,0.175);waitWorld(3);shot("tree-target-0")
        for i in 0..<5 {waitWorld(9);shot("tree-resource-cycle-\(i)")}
        let harvested = try observeHUD("tree-after-return")
        XCTAssertGreaterThan(harvested.lumber, initial.lumber)
        XCTAssertEqual(game.state,.runningForeground)
        game.buttons["rf.touch.menu"].tap()
    }

}
