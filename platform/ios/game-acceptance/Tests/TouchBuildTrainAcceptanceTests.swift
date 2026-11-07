import XCTest
import CoreGraphics

/// Normal UIKit touch experiment on a fresh Human Booty Bay match.
/// Assertions cover UI availability/foreground only. Attachments require manual
/// review of actual build ghost, construction, training, group and camera results.
final class TouchBuildTrainAcceptanceTests: XCTestCase {
    func test04TouchBuildTrainGroupAndMinimap() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let bundleID = "org.refrozen.local.kevin.game"
        let game = XCUIApplication(bundleIdentifier: bundleID)
        game.terminate()
        XCTAssertTrue(game.wait(for: .notRunning, timeout: 15))
        game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]
        game.launchEnvironment = [:]
        game.launch()
        XCTAssertTrue(game.wait(for: .runningForeground, timeout: 30))
        func observe(_ seconds: TimeInterval) {
            let done = expectation(description: "bounded observation \(seconds)s")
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
            XCTAssertTrue(control.waitForExistence(timeout: 5), "Missing native control: \(id)")
            XCTAssertTrue(control.isHittable, "Native control is covered: \(id)")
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
            image.name = "touch04-" + stage; image.lifetime = .keepAlways; add(image)
            var values: [String: Any] = [
                "stage": stage, "bundle_id": bundleID, "launch_arguments": game.launchArguments,
                "foreground": game.state == .runningForeground,
                "screen_bounds_points": rect(bounds), "aspect_fit_viewport_points": rect(viewport),
                "source_canvas_pixels": [800, 600],
                "screenshot_width_pixels": shot.image.cgImage?.width ?? 0,
                "screenshot_height_pixels": shot.image.cgImage?.height ?? 0,
                "input_method": "XCTest real UIKit coordinate/button taps",
                "game_result_automatically_verified": false, "requires_visual_review": true,
                "coordinate_contract": "fresh Human Booty Bay default camera; stop/recalibrate if screenshot differs"
            ]
            for (key, value) in extra { values[key] = value }
            let data = try JSONSerialization.data(withJSONObject: values, options: [.prettyPrinted, .sortedKeys])
            let meta = XCTAttachment(data: data, uniformTypeIdentifier: "public.json")
            meta.name = "touch04-" + stage + "-metadata"; meta.lifetime = .keepAlways; add(meta)
            XCTAssertEqual(game.state, .runningForeground)
        }
        XCTAssertTrue(button("rf.touch.settings").waitForExistence(timeout: 5))
        // Leave persistent layout/bindings alone. Hide auxiliary clusters if a
        // prior experiment left one open, so ordinary HUD taps remain reachable.
        for (group, representative) in [(2, "rf.touch.group1"), (3, "rf.touch.skillQ"), (4, "rf.touch.item7")] {
            if button(representative).exists && button(representative).isHittable {
                nativeTap("rf.touch.group.\(group)")
            }
        }
        nativeTap("rf.touch.select")
        try record("01-fresh-start")

        // Town Hall is visible southwest of the initial workers. Train first;
        // its queue can run while the selected worker constructs the farm.
        canvas(260, 380).tap()
        try record("02-town-hall-selected", ["canvas_tap": [260, 380]])
        canvas(638, 486).tap() // Human Town Hall command grid: train Peasant.
        try record("03-peasant-training-requested", ["canvas_tap": [638, 486],
            "review": "verify Peasant queue/progress and resource cost; tap completion is not proof of training"])

        canvas(392, 220).tap()
        observe(1)
        try record("03b-worker-selected-before-group")
        nativeTap("rf.touch.group.2")
        nativeTap("rf.touch.ctrl")
        nativeTap("rf.touch.group1")
        try record("04-worker-assigned-group1", ["worker_canvas_tap": [392, 220],
            "review": "verify worker portrait/selection; assignment inferred only after later recall review"])
        nativeTap("rf.touch.group.2")

        // Original game HUD is tapped directly: Build then Human Farm, without
        // changing virtual key bindings or bypassing the game's command panel.
        canvas(638, 570).tap()
        try record("05-human-build-grid", ["canvas_tap": [638, 570],
            "review": "verify build grid before relying on Farm row2/col1 coordinate"])
        canvas(638, 529).tap()
        try record("06-farm-placement-cursor", ["canvas_tap": [638, 529],
            "review": "verify Farm placement ghost, not another building"])
        canvas(490, 330).tap()
        observe(2)
        try record("07-farm-placement-requested", ["canvas_tap": [490, 330],
            "review": "verify valid foundation and builder movement; red/blocked ghost means failed placement"])
        observe(56)
        try record("08-build-and-train-observation", ["post_placement_observation_seconds": 58,
            "review": "inspect completed Farm, supply cap, gold/lumber, and additional Peasant; no OCR assertions"])

        // Deselect onto the Town Hall, then recall group 1 through the actual
        // native virtual-number button. This makes recall visibly distinguishable.
        canvas(260, 380).tap()
        try record("09-deselected-to-town-hall")
        nativeTap("rf.touch.group.2")
        nativeTap("rf.touch.group1")
        try record("10-group1-recalled", ["review": "compare worker portrait/selection with stage09; group recall must be judged visually"])
        nativeTap("rf.touch.group.2")
        nativeTap("rf.touch.select")

        // Minimap click in its interior, away from native menu/escape controls.
        canvas(125, 548).tap()
        observe(1)
        try record("11-minimap-camera-requested", ["canvas_tap": [125, 548],
            "review": "compare main view and minimap camera box; unexplored terrain is valid camera evidence"])
        nativeTap("rf.touch.base")
        observe(1)
        try record("12-base-camera-return", ["native_action_id": "rf.touch.base",
            "review": "verify camera returns to own base; no game-result success claim follows from test completion"])
        nativeTap("rf.touch.command")
        nativeTap("rf.touch.menu")
        observe(1)
        try record("13-menu-after-command-mode")
        canvas(400, 385).tap() // Actual Return to Game button on the observed menu.
        observe(1)
        try record("14-menu-return-via-canvas", ["canvas_tap": [400, 385],
            "review": "menu must close from a normal surface tap after F10 resets command mode"])

    }

    /// Diagnostic only: distinguish a stale selection from delayed hover/input.
    func test05WorkerSelectionTimingAfterTraining() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        game.terminate()
        XCTAssertTrue(game.wait(for: .notRunning, timeout: 15))
        game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]
        game.launchEnvironment = [:]
        game.launch()
        XCTAssertTrue(game.wait(for: .runningForeground, timeout: 30))
        func observe(_ seconds: TimeInterval) {
            let done = expectation(description: "selection diagnostic observation \(seconds)s")
            DispatchQueue.main.asyncAfter(deadline: .now() + seconds) { done.fulfill() }
            wait(for: [done], timeout: seconds + 5)
        }
        observe(30)
        let bounds = game.frame
        XCTAssertTrue(bounds.width.isFinite && bounds.height.isFinite && bounds.width > bounds.height && bounds.height > 0)
        let width = min(bounds.width, bounds.height * 4.0 / 3.0)
        let viewport = CGRect(x: bounds.midX - width / 2, y: bounds.midY - width * 3.0 / 8.0,
                              width: width, height: width * 3.0 / 4.0)
        func canvas(_ x: CGFloat, _ y: CGFloat) -> XCUICoordinate {
            let p = CGPoint(x: viewport.minX + x / 800 * viewport.width,
                            y: viewport.minY + y / 600 * viewport.height)
            XCTAssertTrue(viewport.contains(p) && bounds.contains(p))
            return game.coordinate(withNormalizedOffset: CGVector(dx: 0, dy: 0))
                .withOffset(CGVector(dx: p.x - bounds.minX, dy: p.y - bounds.minY))
        }
        func record(_ stage: String, _ x: CGFloat, _ y: CGFloat, _ delay: Double) throws {
            let shot = XCUIScreen.main.screenshot()
            let image = XCTAttachment(screenshot: shot)
            image.name = "touch05-" + stage; image.lifetime = .keepAlways; add(image)
            let values: [String: Any] = [
                "stage": stage, "launch_arguments": game.launchArguments,
                "screen_bounds_points": [bounds.minX, bounds.minY, bounds.width, bounds.height],
                "aspect_fit_viewport_points": [viewport.minX, viewport.minY, viewport.width, viewport.height],
                "canvas_tap_pixels": [x, y], "requested_observation_seconds_after_tap": delay,
                "capture_semantics": delay == 0 ? "first system capture after XCTest tap returns; no explicit wait" : "capture after explicit observation",
                "uptime_seconds": ProcessInfo.processInfo.systemUptime,
                "foreground": game.state == .runningForeground,
                "selection_automatically_recognized": false, "requires_visual_review": true,
                "screenshot_width_pixels": shot.image.cgImage?.width ?? 0,
                "screenshot_height_pixels": shot.image.cgImage?.height ?? 0
            ]
            let data = try JSONSerialization.data(withJSONObject: values, options: [.prettyPrinted, .sortedKeys])
            let meta = XCTAttachment(data: data, uniformTypeIdentifier: "public.json")
            meta.name = "touch05-" + stage + "-metadata"; meta.lifetime = .keepAlways; add(meta)
            XCTAssertEqual(game.state, .runningForeground)
        }
        let select = game.buttons["rf.touch.select"].firstMatch
        XCTAssertTrue(select.waitForExistence(timeout: 5) && select.isHittable)
        select.tap()
        canvas(260, 380).tap()
        try record("01-town-hall-tap", 260, 380, 0)
        canvas(638, 486).tap()
        try record("02-train-request", 638, 486, 0)
        canvas(392, 220).tap()
        try record("03-worker-first-immediate", 392, 220, 0)
        observe(1)
        try record("04-worker-first-after-1s", 392, 220, 1)
        // Deliberately a second ordinary tap, not doubleTap() and no injected
        // mouse event: the first tap may have changed the game's hover target.
        canvas(392, 220).tap()
        try record("05-worker-second-immediate", 392, 220, 0)
        observe(1)
        try record("06-worker-second-after-1s", 392, 220, 1)
        canvas(365, 240).tap()
        try record("07-other-worker-immediate", 365, 240, 0)
        observe(1)
        try record("08-other-worker-after-1s", 365, 240, 1)
    }
}
