import XCTest

final class AudioAcceptanceTests: XCTestCase {
    func test22AudioMapDiagnostics() throws {
        continueAfterFailure = false
        XCUIDevice.shared.orientation = .landscapeLeft
        let game = XCUIApplication(bundleIdentifier: "org.refrozen.local.kevin.game")
        game.terminate()
        game.launchArguments = ["-loadfile", "Maps/(2)BootyBay.w3m"]
        game.launchEnvironment = ["REFROZEN_AUDIO_DIAGNOSTICS":"1", "REFROZEN_AUDIO_CAPTURE":"1"]
        game.launch()
        let ready = NSPredicate(format: "hittable == true")
        expectation(for: ready, evaluatedWith: game.buttons["rf.touch.settings"])
        waitForExpectations(timeout: 60)
        let observed = expectation(description: "Observe real map audio for 45 seconds")
        DispatchQueue.main.asyncAfter(deadline: .now() + 45) { observed.fulfill() }
        wait(for: [observed], timeout: 50)
        let shot = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        shot.name = "audio-map-observation"; shot.lifetime = .keepAlways; add(shot)
    }

}
