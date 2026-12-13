import XCTest
import CoreGraphics

/// Real UIKit touch diagnostic. Screenshots establish what the game actually
/// built/gathered; completing this test does not prove altar construction or AI.
final class TouchHeroAcceptanceTests: XCTestCase {
    // A runner restart invalidates the live predecessor; never continue against
    // a leftover menu/map and report its synthetic input as a valid chain.
    private static var altarCheckpoint = false
    private static var heroCheckpoint = false
    private static var altarPoint: CGPoint = CGPoint(x: 510, y: 330)
    /// Bounded normal-player input sequences supplied by the local host runner.
    /// This never launches, replaces, or mutates the guest match directly.
    func test21NativePlayerSequence() throws {
        continueAfterFailure = false
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        XCTAssertEqual(game.state, .runningForeground,
                       "Open Nuke War on the device before running player input")
        let raw = try XCTUnwrap(ProcessInfo.processInfo.environment["RF_GAME_TOUCH_STEPS"])
        let data = try XCTUnwrap(raw.data(using: .utf8))
        let steps = try XCTUnwrap(JSONSerialization.jsonObject(with: data) as? [[String: Any]])
        XCTAssertTrue(!steps.isEmpty && steps.count <= 128)
        var waited: Double = 0
        for step in steps {
            XCTAssertEqual(game.state, .runningForeground, "Nuke War lost foreground")
            let kind = try XCTUnwrap(step["kind"] as? String)
            switch kind {
            case "button":
                let id = try XCTUnwrap(step["id"] as? String)
                let b = game.buttons["rf.touch." + id].firstMatch
                XCTAssertTrue(b.isHittable, "Required visible control: \(id)"); b.tap()
            case "tap":
                let x = try XCTUnwrap(step["x"] as? Double)
                let y = try XCTUnwrap(step["y"] as? Double)
                XCTAssertTrue(x.isFinite && y.isFinite && (0...1).contains(x) && (0...1).contains(y))
                game.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y)).tap()
            case "hold", "drag":
                let x = try XCTUnwrap(step["x"] as? Double)
                let y = try XCTUnwrap(step["y"] as? Double)
                let duration = try XCTUnwrap(step["seconds"] as? Double)
                XCTAssertTrue(x.isFinite && y.isFinite && (0...1).contains(x) && (0...1).contains(y))
                XCTAssertTrue(duration.isFinite && (0.1...3).contains(duration))
                waited += duration; XCTAssertLessThanOrEqual(waited, 240)
                let start = game.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y))
                if kind == "hold" { start.press(forDuration: duration) }
                else {
                    let toX = try XCTUnwrap(step["toX"] as? Double)
                    let toY = try XCTUnwrap(step["toY"] as? Double)
                    XCTAssertTrue(toX.isFinite && toY.isFinite && (0...1).contains(toX) && (0...1).contains(toY))
                    let hold = step["holdSeconds"] as? Double ?? 0
                    XCTAssertTrue(hold.isFinite && (0...3).contains(hold))
                    waited += hold; XCTAssertLessThanOrEqual(waited, 240)
                    start.press(forDuration: duration, thenDragTo: game.coordinate(withNormalizedOffset: CGVector(dx: toX, dy: toY)), withVelocity: .slow, thenHoldForDuration: hold)
                }
            case "input":
                let text = try XCTUnwrap(step["text"] as? String)
                XCTAssertTrue(!text.isEmpty && text.count <= 100 && !text.unicodeScalars.contains { $0.value < 32 })
                let field = game.textFields["rf.game.text.field"]
                XCTAssertTrue(field.waitForExistence(timeout: 5) && field.isHittable)
                XCTAssertTrue(game.keyboards.firstMatch.exists, "Native game text keyboard required")
                field.typeText(text)
                let done = game.alerts.buttons.matching(NSPredicate(format: "label IN %@", ["确定", "Done"])).firstMatch
                XCTAssertTrue(done.isHittable); done.tap()
            case "wait":
                let seconds = try XCTUnwrap(step["seconds"] as? Double)
                waited += seconds
                XCTAssertTrue(seconds.isFinite && seconds >= 0 && seconds <= 20 && waited <= 240)
                let done = expectation(description: "normal game observation")
                DispatchQueue.main.asyncAfter(deadline: .now() + seconds) { done.fulfill() }
                wait(for: [done], timeout: seconds + 5)
            case "capture":
                let name = try XCTUnwrap(step["name"] as? String)
                let a = XCTAttachment(screenshot: game.screenshot())
                a.name = "player-sequence-" + name; a.lifetime = .keepAlways; add(a)
                let tree = XCTAttachment(string: game.debugDescription)
                tree.name = "player-tree-" + name; tree.lifetime = .keepAlways; add(tree)
            default: XCTFail("Unknown player operation: \(kind)")
            }
            XCTAssertEqual(game.state, .runningForeground)
        }
    }

    /// Requires test19's paused, visually verified build palette and builder.
    func test20NativeFarmConstruction() throws {
        continueAfterFailure = false
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        XCTAssertNotEqual(game.state, .notRunning, "Never relaunch a lost match")
        if game.state != .runningForeground { game.activate() }
        XCTAssertTrue(game.wait(for: .runningForeground, timeout: 15))
        game.buttons["rf.touch.escape"].tap()
        game.coordinate(withNormalizedOffset: CGVector(dx: 0.7975, dy: 0.8817)).tap()
        game.coordinate(withNormalizedOffset: CGVector(dx: 0.74, dy: 0.53)).tap()
        sleep(2)
        func record(_ name: String) {
            let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
            a.name = "native-farm-" + name; a.lifetime = .keepAlways; add(a)
        }
        record("placement-review")
        // Leave normal simulation running; observe completed construction separately.
    }

    func test19NativeBuilderOpenBuildGrid() throws {
        continueAfterFailure = false
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        XCTAssertEqual(game.state, .runningForeground)
        game.buttons["rf.touch.escape"].tap()
        game.coordinate(withNormalizedOffset: CGVector(dx: 0.7975, dy: 0.95)).tap()
        let shot = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        shot.name = "native-builder-build-grid-review"; shot.lifetime = .keepAlways; add(shot)
        game.buttons["rf.touch.menu"].tap()
    }

    /// Normal native Human match: separate a builder, mine and place a Farm.
    /// Screenshot review is required; UI automation success is not build success.
    func test18NativeHumanEconomyAndFarm() throws {
        continueAfterFailure = false
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        XCTAssertEqual(game.state, .runningForeground)
        func button(_ id: String) {
            let b = game.buttons["rf.touch." + id]; XCTAssertTrue(b.isHittable); b.tap()
        }
        func point(_ x: CGFloat, _ y: CGFloat) -> XCUICoordinate {
            game.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y))
        }
        func record(_ name: String) {
            let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
            a.name = "native-economy-" + name; a.lifetime = .keepAlways; add(a)
        }
        button("menu"); button("select")
        point(0.492, 0.378).tap()
        button("group.2"); button("ctrl"); button("group1"); button("group.2")
        button("command"); point(0.67, 0.55).tap(); sleep(4)
        record("builder-separated")
        button("select")
        point(0.433, 0.378).press(forDuration: 0.15, thenDragTo: point(0.55, 0.48))
        button("command"); point(0.60, 0.27).tap()
        record("miners-command")
        button("group.2"); button("group1"); button("group.2"); button("select")
        point(0.955, 0.88).tap()
        record("build-grid-review")
        point(0.7975, 0.8817).tap()
        point(0.69, 0.55).tap(); sleep(3)
        record("farm-foundation-review")
        // Leave normal simulation running; subsequent observation must not relaunch.
    }

    /// Continue the visually reviewed Booty Bay lobby; do not restart the App.
    func test17StartNativeHumanMatchFromLiveLobby() throws {
        continueAfterFailure = false
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        XCTAssertEqual(game.state, .runningForeground)
        XCTAssertFalse(game.buttons["rf.touch.settings"].isHittable)
        func tap(_ x: CGFloat, _ y: CGFloat) {
            game.coordinate(withNormalizedOffset: CGVector(dx: x / 800, dy: y / 600)).tap()
        }
        func record(_ name: String) {
            let shot = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
            shot.name = "native-human-" + name; shot.lifetime = .keepAlways; add(shot)
        }
        tap(285, 202); tap(245, 244)
        record("lobby-opponent-review")
        tap(680, 494)
        XCTAssertTrue(game.buttons["rf.touch.settings"].waitForExistence(timeout: 60))
        sleep(10)
        record("normal-map")
        game.buttons["rf.touch.menu"].tap()
        record("paused-checkpoint")
    }

    /// Observe an existing foreground game without restarting its match or menu.
    func test16ObserveLiveNativeGame() throws {
        continueAfterFailure = false
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        XCTAssertEqual(game.state, .runningForeground)
        let shot = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        shot.name = "native-live-game-review"; shot.lifetime = .keepAlways; add(shot)
    }

    func test15NativeFullscreenTouchTarget() throws {
        continueAfterFailure = false
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        XCTAssertEqual(game.state, .runningForeground)
        let select = game.buttons["rf.touch.select"]
        XCTAssertTrue(select.isHittable); select.tap()
        func tap(_ x: CGFloat, _ y: CGFloat) {
            game.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y)).tap()
        }
        tap(0.492, 0.403)
        sleep(2)
        var shot = XCTAttachment(screenshot: XCUIScreen.main.screenshot()); shot.name = "native-touch-worker-selected-review"; shot.lifetime = .keepAlways; add(shot)
        game.buttons["rf.touch.command"].tap()
        tap(0.60, 0.53)
        sleep(5)
        shot = XCTAttachment(screenshot: XCUIScreen.main.screenshot()); shot.name = "native-touch-worker-order-review"; shot.lifetime = .keepAlways; add(shot)
        game.buttons["rf.touch.menu"].tap()
    }

    func test14MenuHiddenThenMapControls() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        game.terminate(); game.launchArguments = []; game.launchEnvironment = [:]; game.launch()
        sleep(12)
        XCTAssertFalse(game.buttons["rf.touch.settings"].isHittable, "Menu must not show floating controls")
        var shot = XCTAttachment(screenshot: XCUIScreen.main.screenshot()); shot.name = "native-menu-no-controls"; shot.lifetime = .keepAlways; add(shot)
        game.terminate(); game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]; game.launch()
        let settings = game.buttons["rf.touch.settings"]
        let ready = NSPredicate(format: "hittable == true")
        expectation(for: ready, evaluatedWith: settings); waitForExpectations(timeout: 60)
        XCTAssertTrue(game.buttons["rf.touch.select"].isHittable)
        sleep(12) // Inspect real terrain after loading, not merely the first HUD allocation.
        shot = XCTAttachment(screenshot: XCUIScreen.main.screenshot()); shot.name = "native-map-with-controls"; shot.lifetime = .keepAlways; add(shot)
        game.buttons["rf.touch.menu"].tap()
    }

    func test13RaceThemesAndLanguages() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]; game.launchEnvironment = [:]; game.launch()
        let settings = game.buttons["rf.touch.settings"]
        XCTAssertTrue(settings.waitForExistence(timeout: 60)); settings.tap()
        let panel = game.otherElements["rf.touch.settings.panel"].firstMatch
        XCTAssertTrue(panel.waitForExistence(timeout: 5))
        XCTAssertGreaterThan(panel.frame.width, game.frame.width * 0.65)
        XCTAssertLessThan(abs(panel.frame.midX - game.frame.midX), 24)
        for race in 0..<4 {
            game.buttons["rf.touch.race.\(race)"].tap()
            for language in ["zh", "en"] {
                let languageButton = game.buttons["rf.touch.language.\(language)"]
                if !languageButton.isHittable { game.swipeUp() }
                languageButton.tap()
                XCTAssertEqual(game.buttons["rf.touch.settings.close"].label, language == "zh" ? "完成 · 返回游戏" : "Done · Return to Game")
                let shot = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
                shot.name = "race-\(race)-\(language)-settings"; shot.lifetime = .keepAlways; add(shot)
            }
        }
        game.buttons["rf.touch.settings.tab.1"].tap()
        XCTAssertTrue(game.buttons["rf.touch.settings.group.0"].isHittable)
        game.buttons["rf.touch.settings.tab.2"].tap()
        XCTAssertTrue(game.buttons["rf.touch.binding.attack"].isHittable)
        game.buttons["rf.touch.binding.attack"].tap()
        XCTAssertTrue(game.buttons["rf.touch.key.A"].isHittable)
        XCTAssertTrue(game.buttons["rf.touch.key.C"].isHittable)
        game.buttons["rf.touch.key.A"].tap()
        game.buttons["rf.touch.settings.close"].tap()
        XCTAssertEqual(game.buttons["rf.touch.settings"].label, "Settings")
        let shot = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        shot.name = "race-nightelf-all-floating-controls"; shot.lifetime = .keepAlways; add(shot)
    }

    func test06TouchBuildAltarAndGather() throws {
        try runAltarAndGather(freshMap: true)
    }

    private func runAltarAndGather(freshMap: Bool) throws {
        Self.altarCheckpoint = false
        Self.heroCheckpoint = false
        Self.altarPoint = freshMap ? CGPoint(x: 510, y: 330) : CGPoint(x: 425, y: 400)
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let bundleID = "org.refrozen.local.kevin.game"
        let game = XCUIApplication(bundleIdentifier: bundleID)
        if freshMap {
            game.terminate()
            XCTAssertTrue(game.wait(for: .notRunning, timeout: 15))
            game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]
            game.launchEnvironment = [:]
            game.launch()
        } else {
            // Continue the normal UI-created match, never inject a loadfile.
            XCTAssertEqual(game.state, .runningForeground)
            let menu = game.buttons["rf.touch.menu"].firstMatch
            XCTAssertTrue(menu.waitForExistence(timeout: 5)); menu.tap()
        }
        XCTAssertTrue(game.wait(for: .runningForeground, timeout: 30))
        func observe(_ seconds: TimeInterval) {
            let done = expectation(description: "bounded altar/gather observation \(seconds)s")
            DispatchQueue.main.asyncAfter(deadline: .now() + seconds) { done.fulfill() }
            wait(for: [done], timeout: seconds + 5)
        }
        observe(30)
        let bounds = game.frame
        XCTAssertTrue(bounds.width.isFinite && bounds.height.isFinite && bounds.width > bounds.height && bounds.height > 0)
        let width = min(bounds.width, bounds.height * 4.0 / 3.0)
        let viewport = CGRect(x: bounds.midX - width / 2, y: bounds.midY - width * 3.0 / 8.0,
                              width: width, height: width * 3.0 / 4.0)
        func rect(_ r: CGRect) -> [CGFloat] { [r.minX, r.minY, r.width, r.height] }
        func button(_ id: String) -> XCUIElement { game.buttons[id].firstMatch }
        func nativeTap(_ id: String) {
            let control = button(id)
            XCTAssertTrue(control.waitForExistence(timeout: 5), "Missing native touch control: \(id)")
            XCTAssertTrue(control.isHittable, "Native touch control must be visible: \(id)")
            control.tap()
        }
        func canvas(_ x: CGFloat, _ y: CGFloat) -> XCUICoordinate {
            let p = CGPoint(x: viewport.minX + x / 800 * viewport.width,
                            y: viewport.minY + y / 600 * viewport.height)
            XCTAssertTrue(viewport.contains(p) && bounds.contains(p))
            return game.coordinate(withNormalizedOffset: CGVector(dx: 0, dy: 0))
                .withOffset(CGVector(dx: p.x - bounds.minX, dy: p.y - bounds.minY))
        }
        func record(_ stage: String, _ extra: [String: Any] = [:]) throws {
            let shot = XCUIScreen.main.screenshot()
            let image = XCTAttachment(screenshot: shot)
            image.name = "touch06-" + stage; image.lifetime = .keepAlways; add(image)
            var values: [String: Any] = [
                "stage": stage, "bundle_id": bundleID, "launch_arguments": game.launchArguments, "fresh_loadfile_probe": freshMap,
                "foreground": game.state == .runningForeground,
                "screen_bounds_points": rect(bounds), "aspect_fit_viewport_points": rect(viewport),
                "source_canvas_pixels": [800, 600],
                "screenshot_width_pixels": shot.image.cgImage?.width ?? 0,
                "screenshot_height_pixels": shot.image.cgImage?.height ?? 0,
                "uptime_seconds": ProcessInfo.processInfo.systemUptime,
                "input_method": "XCTest real UIKit coordinate/button touches",
                "game_result_automatically_verified": false, "requires_visual_review": true,
                "ai_opponent_verified": false,
                "altar_grid_candidate_pixels": [680, 529],
                "building_identity_note": "680,529 is an unverified altar candidate; 724,486 was a Lumber Mill, not Farm; Farm test uses 638,529",
                "coordinate_contract": "fresh Human Booty Bay default camera; compare actual pixels"
            ]
            for (key, value) in extra { values[key] = value }
            let data = try JSONSerialization.data(withJSONObject: values, options: [.prettyPrinted, .sortedKeys])
            let meta = XCTAttachment(data: data, uniformTypeIdentifier: "public.json")
            meta.name = "touch06-" + stage + "-metadata"; meta.lifetime = .keepAlways; add(meta)
            XCTAssertEqual(game.state, .runningForeground)
        }
        XCTAssertTrue(button("rf.touch.settings").waitForExistence(timeout: 5))
        // Preserve existing preferences, but hide an auxiliary cluster left open
        // by a previous test before tapping the game's original command grid.
        for (group, representative) in [(2, "rf.touch.group1"), (3, "rf.touch.skillQ"), (4, "rf.touch.item7")] {
            if button(representative).exists && button(representative).isHittable {
                nativeTap("rf.touch.group.\(group)")
            }
        }
        nativeTap("rf.touch.select")
        canvas(392, 220).tap()
        try record("01-worker-selected", ["canvas_tap": [392, 220]])
        nativeTap("rf.touch.group.2")
        nativeTap("rf.touch.ctrl")
        nativeTap("rf.touch.group1")
        nativeTap("rf.touch.group.2")
        try record("02-builder-assigned-group1")
        nativeTap("rf.touch.command")
        canvas(490, 330).tap()
        observe(4)
        try record("03-builder-move-observation", ["canvas_tap": [490, 330], "observation_seconds": 4])
        nativeTap("rf.touch.select")
        canvas(355, 235).press(forDuration: 0.12, thenDragTo: canvas(435, 280))
        try record("04-other-workers-box-selection", ["canvas_drag_from": [355, 235], "canvas_drag_to": [435, 280],
            "review": "verify selected worker count; four workers is requested, not asserted"])
        nativeTap("rf.touch.command")
        let mine: [CGFloat] = freshMap ? [465, 155] : [540, 240]
        canvas(mine[0], mine[1]).tap()
        observe(3)
        try record("05-mining-command-observation", ["canvas_tap": mine, "observation_seconds": 3,
            "review": "verify workers approach/enter mine; later resource growth must be observed"])
        nativeTap("rf.touch.group.2")
        nativeTap("rf.touch.group1")
        nativeTap("rf.touch.group.2")
        nativeTap("rf.touch.select")
        try record("06-builder-recall", ["review": "verify builder portrait/selection before build command"])
        canvas(638, 570).tap()
        try record("07-build-grid", ["canvas_tap": [638, 570],
            "review": "inspect actual build grid; altar candidate is row2 col2, not a proven building identity"])
        canvas(680, 529).tap()
        try record("08-altar-candidate-placement-ghost", ["canvas_tap": [680, 529],
            "review": "verify ghost/tooltip is Altar of Kings; do not infer identity from roof/icon color"])
        canvas(Self.altarPoint.x, Self.altarPoint.y).tap()
        observe(3)
        try record("09-placement-start-observation", ["canvas_tap": [Self.altarPoint.x, Self.altarPoint.y], "observation_seconds": 3,
            "review": "inspect foundation, actual building identity, resources and builder activity"])
        observe(85)
        try record("10-construction-and-gather-observation", ["additional_observation_seconds": 85,
            "review": "verify completed building identity, resource growth and live worker activity; no game success assertion"])
        Self.altarCheckpoint = true
    }
    /// Continues test06's live match. Does not restart or manufacture resources.
    func test07ContinueAltarTrainHero() throws {
        guard Self.altarCheckpoint else { throw XCTSkip("Requires successful test06 in this runner process; inspect its failure first") }
        Self.heroCheckpoint = false
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        XCTAssertTrue(game.state == .runningForeground || game.state == .runningBackground,
                      "Requires test06 live altar/gather checkpoint")
        game.activate()
        XCTAssertTrue(game.wait(for: .runningForeground, timeout: 15))
        let bounds = game.frame
        let width = min(bounds.width, bounds.height * 4 / 3)
        let viewport = CGRect(x: bounds.midX - width / 2, y: bounds.midY - width * 3 / 8,
                              width: width, height: width * 3 / 4)
        func tap(_ x: CGFloat, _ y: CGFloat) {
            game.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(
                dx: viewport.minX + x / 800 * width - bounds.minX,
                dy: viewport.minY + y / 600 * viewport.height - bounds.minY)).tap()
        }
        func button(_ id: String) {
            let b = game.buttons[id].firstMatch
            XCTAssertTrue(b.waitForExistence(timeout: 5)); XCTAssertTrue(b.isHittable); b.tap()
        }
        func record(_ name: String) {
            let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
            a.name = "touch07-" + name; a.lifetime = .keepAlways; add(a)
            XCTAssertEqual(game.state, .runningForeground)
        }
        record("01-live-checkpoint")
        button("rf.touch.select")
        tap(Self.altarPoint.x, Self.altarPoint.y)
        record("02-altar-selected-review-training-grid")
        tap(638, 570)
        record("03-archmage-candidate-request-review-queue")
        let done = expectation(description: "bounded normal hero training")
        DispatchQueue.main.asyncAfter(deadline: .now() + 65) { done.fulfill() }
        wait(for: [done], timeout: 70)
        record("04-training-observation")
        button("rf.touch.hero")
        record("05-F1-review-actual-hero")
        let data = try JSONSerialization.data(withJSONObject: [
            "input_method": "XCTest real UIKit coordinate/button touches",
            "source_canvas_pixels": [800, 600], "altar_tap": [510, 330],
            "archmage_training_candidate": [638, 570], "observation_seconds": 65,
            "requires_visual_review": true, "game_result_automatically_verified": false,
            "precondition": "live test06 completed altar and mining match",
            "no_restart": true
        ], options: [.prettyPrinted, .sortedKeys])
        let meta = XCTAttachment(data: data, uniformTypeIdentifier: "public.json")
        meta.name = "touch07-metadata"; meta.lifetime = .keepAlways; add(meta)
        Self.heroCheckpoint = true
    }

    func test08ContinueHeroLearnAndCast() throws {
        guard Self.heroCheckpoint else { throw XCTSkip("Requires successful test06 and test07 in this runner process") }
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        XCTAssertTrue(game.state == .runningForeground || game.state == .runningBackground,
                      "Requires test07 live Archmage checkpoint")
        game.activate()
        XCTAssertTrue(game.wait(for: .runningForeground, timeout: 15))
        let bounds = game.frame
        let width = min(bounds.width, bounds.height * 4 / 3)
        let viewport = CGRect(x: bounds.midX - width / 2, y: bounds.midY - width * 3 / 8,
                              width: width, height: width * 3 / 4)
        func tap(_ x: CGFloat, _ y: CGFloat) {
            game.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(
                dx: viewport.minX + x / 800 * width - bounds.minX,
                dy: viewport.minY + y / 600 * viewport.height - bounds.minY)).tap()
        }
        func button(_ id: String) {
            let b = game.buttons[id].firstMatch
            XCTAssertTrue(b.waitForExistence(timeout: 5)); XCTAssertTrue(b.isHittable); b.tap()
        }
        func record(_ name: String) {
            let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
            a.name = "touch08-" + name; a.lifetime = .keepAlways; add(a)
            XCTAssertEqual(game.state, .runningForeground)
        }
        record("01-live-hero")
        button("rf.touch.hero")
        tap(764, 529)
        record("02-learn-grid-review")
        tap(680, 486)
        record("03-water-elemental-learning-candidate")
        button("rf.touch.group.3")
        record("04-native-skill-keys")
        button("rf.touch.skillW")
        let done = expectation(description: "bounded summon observation")
        DispatchQueue.main.asyncAfter(deadline: .now() + 3) { done.fulfill() }
        wait(for: [done], timeout: 8)
        record("05-W-cast-review-mana-summon")
        button("rf.touch.group.3")
        button("rf.touch.select")
        button("rf.touch.collapse")
        tap(260, 380)
        record("06-collapsed-townhall-selection-regression")
        button("rf.touch.collapse")
    }

    func test09CollapsedSurfaceSelection() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        game.terminate()
        XCTAssertTrue(game.wait(for: .notRunning, timeout: 15))
        game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]
        game.launchEnvironment = [:]
        game.launch()
        XCTAssertTrue(game.wait(for: .runningForeground, timeout: 30))
        let ready = expectation(description: "bounded fresh map observation")
        DispatchQueue.main.asyncAfter(deadline: .now() + 30) { ready.fulfill() }
        wait(for: [ready], timeout: 35)
        let bounds = game.frame
        let width = min(bounds.width, bounds.height * 4 / 3)
        let viewport = CGRect(x: bounds.midX - width / 2, y: bounds.midY - width * 3 / 8,
                              width: width, height: width * 3 / 4)
        func tap(_ x: CGFloat, _ y: CGFloat) {
            game.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(
                dx: viewport.minX + x / 800 * width - bounds.minX,
                dy: viewport.minY + y / 600 * viewport.height - bounds.minY)).tap()
        }
        func button(_ id: String) {
            let b = game.buttons[id].firstMatch
            XCTAssertTrue(b.waitForExistence(timeout: 5)); XCTAssertTrue(b.isHittable); b.tap()
        }
        func record(_ name: String) {
            let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
            a.name = "touch09-" + name; a.lifetime = .keepAlways; add(a)
            XCTAssertEqual(game.state, .runningForeground)
        }
        button("rf.touch.select")
        tap(392, 220)
        record("01-worker-before-collapse")
        button("rf.touch.collapse")
        tap(260, 380)
        record("02-collapsed-townhall-after-first-tap")
        button("rf.touch.collapse")
        record("03-expanded-touch-ui")
        button("rf.touch.menu")
        record("04-normal-menu-after-test")
    }

    /// Navigate the real menu using UIKit touches, without injected game keys.
    /// Attachments require visual review before starting a normal AI match.
    func test10TouchNormalGameMenuNavigation() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        game.terminate()
        XCTAssertTrue(game.wait(for: .notRunning, timeout: 15))
        game.launchArguments = []
        game.launchEnvironment = [:]
        game.launch()
        XCTAssertTrue(game.wait(for: .runningForeground, timeout: 30))
        func observe(_ seconds: TimeInterval) {
            let done = expectation(description: "bounded real menu observation")
            DispatchQueue.main.asyncAfter(deadline: .now() + seconds) { done.fulfill() }
            wait(for: [done], timeout: seconds + 5)
        }
        func record(_ name: String) {
            let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
            a.name = "touch10-" + name; a.lifetime = .keepAlways; add(a)
            XCTAssertEqual(game.state, .runningForeground)
        }
        observe(10)
        XCTAssertFalse(game.buttons["rf.touch.settings"].firstMatch.isHittable)
        record("01-main-menu")
        let bounds = game.frame
        let width = bounds.width
        game.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(
            dx: 680 / 800 * width,
            dy: 140 / 600 * bounds.height)).tap()
        observe(2)
        record("02-single-player-menu-review")
        // Combat controls remain hidden while navigating native full-screen menus.
        XCTAssertFalse(game.buttons["rf.touch.settings"].firstMatch.isHittable)
        game.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(
            dx: 680 / 800 * width,
            dy: 380 / 600 * bounds.height)).tap()
        observe(2)
        record("03-custom-game-lobby-review-opponent-map")
        // Map discovery can still be running when the folder rows first appear.
        observe(20)
        record("04-custom-game-after-map-discovery")
        func tapCanvas(_ x: CGFloat, _ y: CGFloat) {
            game.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(
                dx: x / 800 * width,
                dy: y / 600 * bounds.height)).tap()
        }
        tapCanvas(285, 202)
        record("05-race-dropdown")
        tapCanvas(245, 244)
        record("06-human-vs-medium-lobby-review")
        tapCanvas(680, 494)
        observe(30)
        record("07-normal-match-initial-map")
        XCTAssertTrue(game.buttons["rf.touch.settings"].firstMatch.isHittable)
        let menu = game.buttons["rf.touch.menu"].firstMatch
        XCTAssertTrue(menu.waitForExistence(timeout: 5)); menu.tap()
        record("08-normal-match-paused-checkpoint")

    }

    /// Requires the visually reviewed north-start Human match paused by test10.
    /// Coordinates differ from the diagnostic loadfile start; inspect attachments.
    func test11NorthStartNormalMatchTouchEconomyAndHero() throws {
        try runAltarAndGather(freshMap: false)
        try test07ContinueAltarTrainHero()
        try test08ContinueHeroLearnAndCast()
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        let menu = game.buttons["rf.touch.menu"].firstMatch
        XCTAssertTrue(menu.waitForExistence(timeout: 5)); menu.tap()
        let shot = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        shot.name = "touch11-normal-match-paused-after-economy-hero"
        shot.lifetime = .keepAlways; add(shot)
    }


    /// Recover the reviewed live north-start match after an invalid placement.
    func test12NorthStartRecoverAltarPlacement() throws {
        continueAfterFailure = false
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        XCTAssertEqual(game.state, .runningForeground)
        let bounds = game.frame
        let width = min(bounds.width, bounds.height * 4 / 3)
        func tap(_ x: CGFloat, _ y: CGFloat) {
            game.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(
                dx: bounds.width / 2 - width / 2 + x / 800 * width,
                dy: bounds.height / 2 - width * 3 / 8 + y / 600 * width * 3 / 4)).tap()
        }
        func button(_ id: String) {
            let b = game.buttons[id].firstMatch
            XCTAssertTrue(b.waitForExistence(timeout: 5)); XCTAssertTrue(b.isHittable); b.tap()
        }
        func observe(_ seconds: TimeInterval) {
            let done = expectation(description: "bounded ordinary construction/training")
            DispatchQueue.main.asyncAfter(deadline: .now() + seconds) { done.fulfill() }
            wait(for: [done], timeout: seconds + 5)
        }
        func record(_ name: String) {
            let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
            a.name = "touch12-" + name; a.lifetime = .keepAlways; add(a)
            XCTAssertEqual(game.state, .runningForeground)
        }
        record("01-paused-precondition-review")
        button("rf.touch.menu"); button("rf.touch.escape")
        button("rf.touch.group.2"); button("rf.touch.group1"); button("rf.touch.group.2")
        button("rf.touch.select")
        record("02-builder-recalled")
        // The red tile in the last capture coincides with the builder itself.
        // Move it clear through an ordinary right-command before placement.
        button("rf.touch.command"); tap(300, 330); observe(5)
        button("rf.touch.select"); record("02b-builder-moved-clear")
        tap(638, 570); tap(680, 529); tap(425, 400)
        observe(3); record("03-altar-placement-review")
        button("rf.touch.menu")
        record("04-paused-placement-checkpoint")
    }

}
