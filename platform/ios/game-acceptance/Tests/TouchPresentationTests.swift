import XCTest

/// Live-map presentation verification. Never creates a match or changes guest state.
final class TouchPresentationTests: XCTestCase {
    func test01RaceAndLanguageLabels() throws {
        continueAfterFailure = false
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        XCTAssertEqual(game.state, .runningForeground)
        func tap(_ id: String) {
            let b = game.buttons["rf.touch." + id].firstMatch
            XCTAssertTrue(b.waitForExistence(timeout: 10) && b.isHittable, id)
            b.tap()
        }
        func capture(_ name: String) {
            let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
            a.name = name; a.lifetime = .keepAlways; add(a)
        }
        XCTAssertTrue(game.buttons["rf.touch.settings"].waitForExistence(timeout: 40))
        for language in ["zh", "en"] {
            for race in 0..<4 {
                tap("settings")
                tap("language." + language)
                tap("race.\(race)")
                capture("touch-redesign-\(language)-race\(race)-settings")
                tap("settings.close")
                let cancel = game.buttons["rf.touch.escape"].firstMatch
                XCTAssertEqual(cancel.label, language == "zh" ? "取消" : "Cancel")
                for id in ["escape", "attack", "hero", "base", "menu"] {
                    let b = game.buttons["rf.touch." + id].firstMatch
                    XCTAssertFalse(b.label.contains("\n"), id)
                    XCTAssertGreaterThanOrEqual(b.frame.width, 44)
                    XCTAssertGreaterThanOrEqual(b.frame.height, 44)
                }
                capture("touch-redesign-\(language)-race\(race)-map")
            }
        }
        tap("settings"); tap("race.auto"); tap("language.zh"); tap("settings.close")
        capture("touch-redesign-restored-auto-zh")
    }
}
