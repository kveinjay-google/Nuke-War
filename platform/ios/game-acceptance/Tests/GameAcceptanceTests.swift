import XCTest
import CoreGraphics

/// External-App UI tests. Passing means the UI actions/foreground checks completed;
/// root must inspect attached system screenshots to judge menu/map/selection.
final class GameAcceptanceTests: XCTestCase {
    private let bundleID = "org.refrozen.local.kevin.game"

    override func setUpWithError() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
    }

    private func screenshot(_ name: String) -> XCUIScreenshot {
        let shot = XCUIScreen.main.screenshot()
        let attachment = XCTAttachment(screenshot: shot)
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)
        return shot
    }

    private func metadata(_ name: String, _ values: [String: Any]) throws {
        let json = try JSONSerialization.data(withJSONObject: values, options: [.prettyPrinted, .sortedKeys])
        let attachment = XCTAttachment(data: json, uniformTypeIdentifier: "public.json")
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)
    }

    private func observeFor(_ seconds: TimeInterval) {
        // Bounded observation time, not an assertion that a menu/map was recognized.
        let settled = expectation(description: "Observe foreground for \(seconds) seconds")
        DispatchQueue.main.asyncAfter(deadline: .now() + seconds) { settled.fulfill() }
        wait(for: [settled], timeout: seconds + 5)
    }

    func test01HomeIconColdLaunch() throws {
        let game = XCUIApplication(bundleIdentifier: bundleID)
        game.terminate()
        XCTAssertTrue(game.wait(for: .notRunning, timeout: 15), "Game must stop before icon launch")
        XCUIDevice.shared.press(.home)
        let springboard = XCUIApplication(bundleIdentifier: "com.apple.springboard")
        XCTAssertTrue(springboard.wait(for: .runningForeground, timeout: 15))
        screenshot("01-springboard-before-icon-tap")
        // Requires the installed reFrozen icon on the visible Home Screen page.
        // No app.launch()/activate() substitutes for this icon tap.
        let icon = springboard.icons.matching(identifier: "reFrozen").firstMatch
        XCTAssertTrue(icon.waitForExistence(timeout: 15), "Place reFrozen on the visible Home Screen page")
        XCTAssertTrue(icon.isHittable, "reFrozen icon must be tappable")
        icon.tap()
        XCTAssertTrue(game.wait(for: .runningForeground, timeout: 30), "Icon tap must foreground the game")
        observeFor(15)
        XCTAssertEqual(game.state, .runningForeground)
        let shot = screenshot("02-cold-icon-launch-foreground-review-menu-manually")
        try metadata("cold-launch-evidence", [
            "bundle_id": bundleID, "launch_method": "terminate-home-SpringBoard-icon-tap",
            "foreground": game.state == .runningForeground,
            "screenshot_width_pixels": shot.image.cgImage?.width ?? 0,
            "screenshot_height_pixels": shot.image.cgImage?.height ?? 0,
            "menu_automatically_recognized": false,
            "requires_visual_review": true
        ])
    }

    func test02BootyBayWorkerTouch() throws {
        let game = XCUIApplication(bundleIdentifier: bundleID)
        game.terminate()
        XCTAssertTrue(game.wait(for: .notRunning, timeout: 15))
        game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]
        game.launchEnvironment = [:]
        game.launch()
        XCTAssertTrue(game.wait(for: .runningForeground, timeout: 30))
        observeFor(30)
        XCTAssertEqual(game.state, .runningForeground)
        let before = screenshot("03-booty-bay-before-worker-tap-review-map-manually")
        // game.frame is the actual XCTest screen extent in the current orientation,
        // expressed in points. Fit the game's 4:3 canvas inside these real bounds.
        let bounds = game.frame
        XCTAssertTrue(bounds.width.isFinite && bounds.height.isFinite && bounds.width > bounds.height && bounds.height > 0)
        let width = min(bounds.width, bounds.height * 4.0 / 3.0)
        let height = width * 3.0 / 4.0
        let viewport = CGRect(x: bounds.midX - width / 2, y: bounds.midY - height / 2, width: width, height: height)
        // Existing BootyBay 800x600 screenshot shows a starting worker near (392,220).
        // This is an ordinary coordinate tap; selection is judged from screenshots.
        let normalized = CGPoint(x: 392.0 / 800.0, y: 220.0 / 600.0)
        let point = CGPoint(x: viewport.minX + viewport.width * normalized.x,
                            y: viewport.minY + viewport.height * normalized.y)
        XCTAssertTrue(viewport.contains(point) && bounds.contains(point))
        try metadata("worker-tap-geometry", [
            "bundle_id": bundleID, "launch_arguments": game.launchArguments,
            "screen_bounds_points": [bounds.minX, bounds.minY, bounds.width, bounds.height],
            "aspect_fit_viewport_points": [viewport.minX, viewport.minY, viewport.width, viewport.height],
            "source_canvas": [800,600], "normalized_worker_target": [normalized.x, normalized.y],
            "tap_screen_points": [point.x,point.y],
            "screenshot_width_pixels": before.image.cgImage?.width ?? 0,
            "screenshot_height_pixels": before.image.cgImage?.height ?? 0,
            "input_method": "XCTest-coordinate-tap", "selection_automatically_recognized": false,
            "requires_visual_review": true
        ])
        game.coordinate(withNormalizedOffset: CGVector(dx: 0,dy: 0))
            .withOffset(CGVector(dx: point.x - bounds.minX,dy: point.y - bounds.minY)).tap()
        observeFor(3)
        XCTAssertEqual(game.state, .runningForeground)
        screenshot("04-after-worker-touch-review-selection-manually")
    }

    func test03TouchControlsSettingsAndCommands() throws {
        let game = XCUIApplication(bundleIdentifier: bundleID)
        game.terminate()
        XCTAssertTrue(game.wait(for: .notRunning, timeout: 15))
        game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]
        game.launchEnvironment = [:]
        game.launch()
        XCTAssertTrue(game.wait(for: .runningForeground, timeout: 30))
        observeFor(30)

        func button(_ id: String) -> XCUIElement { game.buttons[id].firstMatch }
        func rect(_ r: CGRect) -> [CGFloat] { [r.minX, r.minY, r.width, r.height] }
        func record(_ stage: String, _ extra: [String: Any] = [:]) throws {
            let shot = screenshot("touch03-" + stage)
            var values: [String: Any] = [
                "stage": stage, "bundle_id": bundleID,
                "launch_arguments": game.launchArguments,
                "foreground": game.state == .runningForeground,
                "screen_bounds_points": rect(game.frame),
                "screenshot_width_pixels": shot.image.cgImage?.width ?? 0,
                "screenshot_height_pixels": shot.image.cgImage?.height ?? 0,
                "input_method": "XCTest UIKit touch synthesis",
                "selection_automatically_recognized": false,
                "game_command_success_automatically_recognized": false,
                "requires_visual_review": true
            ]
            for (key, value) in extra { values[key] = value }
            try metadata("touch03-" + stage + "-metadata", values)
            XCTAssertEqual(game.state, .runningForeground)
        }
        func tap(_ id: String) {
            let control = button(id)
            XCTAssertTrue(control.waitForExistence(timeout: 5), "Missing touch control: \(id)")
            XCTAssertTrue(control.isHittable, "Touch control must be visible: \(id)")
            control.tap()
        }
        let settings = button("rf.touch.settings")
        XCTAssertTrue(settings.waitForExistence(timeout: 5), "Native touch settings must exist")
        try record("01-booty-start", ["settings_frame_points": rect(settings.frame)])
        tap("rf.touch.settings")
        let scale = game.sliders["rf.touch.scale"].firstMatch
        XCTAssertTrue(scale.waitForExistence(timeout: 5))
        XCTAssertTrue(scale.isHittable)
        try record("02-settings-open", ["scale_before": String(describing: scale.value)])
        scale.adjust(toNormalizedSliderPosition: 0.55)
        let opacity = game.sliders["rf.touch.opacity"].firstMatch
        XCTAssertTrue(opacity.exists && opacity.isHittable)
        opacity.adjust(toNormalizedSliderPosition: 0.85)
        try record("03-settings-adjusted", [
            "scale_requested_normalized": 0.55, "opacity_requested_normalized": 0.85,
            "scale_after": String(describing: scale.value),
            "opacity_after": String(describing: opacity.value)
        ])
        tap("rf.touch.settings.close")
        XCTAssertFalse(scale.exists)
        try record("04-settings-closed")

        tap("rf.touch.settings")
        let edit = button("rf.touch.edit")
        let settingsScroll = game.scrollViews.firstMatch
        XCTAssertTrue(settingsScroll.exists)
        // The edit entry is below the sliders/group toggles. Scroll the real
        // UIKit panel, bounded so a missing ID cannot become an endless search.
        for _ in 0..<4 {
            if edit.exists && edit.isHittable { break }
            settingsScroll.swipeUp()
        }
        tap("rf.touch.edit")
        XCTAssertTrue(button("rf.touch.edit.done").waitForExistence(timeout: 5))
        let attack = button("rf.touch.attack")
        XCTAssertTrue(attack.exists && attack.isHittable)
        let attackBefore = attack.frame
        let attackStart = attack.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5))
        let attackEnd = attackStart.withOffset(CGVector(dx: -36, dy: 20))
        attackStart.press(forDuration: 0.15, thenDragTo: attackEnd)
        try record("05-edit-attack-drag", [
            "attack_before_points": rect(attackBefore), "attack_after_points": rect(attack.frame),
            "requested_drag_delta_points": [-36, 20]
        ])
        tap("rf.touch.edit.done")
        XCTAssertFalse(button("rf.touch.edit.done").isHittable)
        try record("06-edit-done")

        let groups = [(2, "rf.touch.group1"), (3, "rf.touch.skillQ"), (4, "rf.touch.item7")]
        for (index, representative) in groups {
            let wasVisible = button(representative).exists && button(representative).isHittable
            if !wasVisible { tap("rf.touch.group.\(index)") }
            XCTAssertTrue(button(representative).exists && button(representative).isHittable)
            try record("07-group-\(index)-expanded", [
                "group_index": index, "representative_id": representative,
                "already_visible": wasVisible,
                "representative_frame_points": rect(button(representative).frame)
            ])
            // Close each group before the next stage so it cannot intercept
            // the following game's ordinary canvas gestures.
            tap("rf.touch.group.\(index)")
        }

        let bounds = game.frame
        XCTAssertTrue(bounds.width.isFinite && bounds.height.isFinite && bounds.width > bounds.height && bounds.height > 0)
        let width = min(bounds.width, bounds.height * 4.0 / 3.0)
        let viewport = CGRect(x: bounds.midX - width / 2, y: bounds.midY - width * 3.0 / 8.0,
                              width: width, height: width * 3.0 / 4.0)
        func point(_ x: CGFloat, _ y: CGFloat) -> XCUICoordinate {
            let p = CGPoint(x: viewport.minX + viewport.width * x, y: viewport.minY + viewport.height * y)
            XCTAssertTrue(bounds.contains(p) && viewport.contains(p))
            return game.coordinate(withNormalizedOffset: CGVector(dx: 0, dy: 0))
                .withOffset(CGVector(dx: p.x - bounds.minX, dy: p.y - bounds.minY))
        }
        tap("rf.touch.select")
        point(392.0 / 800.0, 220.0 / 600.0).tap()
        observeFor(1)
        try record("08-game-worker-single-tap", [
            "aspect_fit_viewport_points": rect(viewport),
            "target_normalized_canvas": [392.0 / 800.0, 220.0 / 600.0]
        ])
        point(0.36, 0.28).press(forDuration: 0.12, thenDragTo: point(0.62, 0.50))
        observeFor(1)
        try record("09-game-selection-drag", [
            "drag_from_normalized_canvas": [0.36, 0.28],
            "drag_to_normalized_canvas": [0.62, 0.50]
        ])
        tap("rf.touch.command")
        try record("10-command-mode-before-destination", ["action_id": "rf.touch.command"])
        point(0.65, 0.36).tap()
        observeFor(2)
        try record("11-game-right-command-destination", [
            "destination_normalized_canvas": [0.65, 0.36],
            "requested_native_mode": "command/right mouse button",
            "two_finger_pan_exercised": false,
            "two_finger_pan_note": "Public coordinate drag API synthesizes one contact; no private event injection used"
        ])
        // Normal resource gathering: command the selected workers into the mine.
        point(0.60, 0.25).tap()
        observeFor(18)
        try record("12-game-mine-gathering")
        tap("rf.touch.stop")
        observeFor(1)
        try record("13-virtual-stop")
        tap("rf.touch.menu")
        observeFor(1)
        try record("14-virtual-game-menu")
        tap("rf.touch.escape")
        observeFor(1)
        try record("15-virtual-menu-cancel")
        tap("rf.touch.select")
        let savedAttackFrame = button("rf.touch.attack").frame
        game.terminate()
        XCTAssertTrue(game.wait(for: .notRunning, timeout: 15))
        game.launch()
        XCTAssertTrue(game.wait(for: .runningForeground, timeout: 30))
        observeFor(20)
        XCTAssertTrue(button("rf.touch.attack").waitForExistence(timeout: 5))
        let restoredAttackFrame = button("rf.touch.attack").frame
        XCTAssertEqual(savedAttackFrame.minX, restoredAttackFrame.minX, accuracy: 1)
        XCTAssertEqual(savedAttackFrame.minY, restoredAttackFrame.minY, accuracy: 1)
        XCTAssertEqual(savedAttackFrame.width, restoredAttackFrame.width, accuracy: 1)
        try record("16-layout-after-process-relaunch", [
            "saved_attack_frame_points": rect(savedAttackFrame),
            "restored_attack_frame_points": rect(restoredAttackFrame),
            "launch_method": "XCTest app.launch; not Home Screen cold-launch evidence"
        ])
    }
}
