// Native boundary only. The editor owns the UI, cancellation, review and text.
import AVFoundation
import Speech
import Darwin

private func pipeEnd(_ fd: Int32) -> Bool {
    var info = stat()
    return fstat(fd, &info) == 0 && (info.st_mode & S_IFMT) == S_IFIFO
}

guard CommandLine.arguments.dropFirst() == ["--dictate"],
      pipeEnd(STDIN_FILENO), pipeEnd(STDOUT_FILENO) else { exit(1) }

private final class Take {
    private let recognizer = SFSpeechRecognizer()
    private let request = SFSpeechAudioBufferRecognitionRequest()
    private var task: SFSpeechRecognitionTask?
    private var engine: AVAudioEngine?

    func authorize() {
        guard recognizer?.supportsOnDeviceRecognition == true else { exit(1) }
        SFSpeechRecognizer.requestAuthorization { access in
            guard access == .authorized else { exit(2) }
            AVCaptureDevice.requestAccess(for: .audio) { allowed in
                guard allowed else { exit(2) }
                DispatchQueue.main.async { self.listen() }
            }
        }
        DispatchQueue.main.asyncAfter(deadline: .now() + 60) {
            if self.task == nil { exit(1) }
        }
    }

    private func listen() {
        let audio = AVAudioEngine()
        let input = audio.inputNode
        let format = input.outputFormat(forBus: 0)
        guard format.sampleRate > 0, format.channelCount > 0 else { exit(1) }

        // Both flags are required. Apple can ignore the request flag on
        // unsupported recognizers. Never retry with a network recognizer.
        request.requiresOnDeviceRecognition = true
        request.shouldReportPartialResults = false
        guard let recognizer, recognizer.isAvailable, recognizer.supportsOnDeviceRecognition,
              request.requiresOnDeviceRecognition else { exit(1) }
        task = recognizer.recognitionTask(with: request) { result, error in
            DispatchQueue.main.async {
                guard error == nil else { exit(1) }
                guard let result, result.isFinal else { return }
                self.stop()
                let text = result.bestTranscription.formattedString.utf8
                guard !text.isEmpty, text.count <= 4096 else { exit(1) }
                FileHandle.standardOutput.write(Data(text))
                exit(0)
            }
        }
        input.installTap(onBus: 0, bufferSize: 1024, format: format) { [request] buffer, _ in
            request.append(buffer)
        }
        engine = audio
        do { try audio.start() } catch { exit(1) }
        FileHandle.standardOutput.write(Data([33])) // ! = listening
        DispatchQueue.main.asyncAfter(deadline: .now() + 20) { self.stop() }
    }

    func stop() {
        guard let audio = engine else { return }
        engine = nil
        audio.inputNode.removeTap(onBus: 0)
        audio.stop()
        request.endAudio()
        DispatchQueue.main.asyncAfter(deadline: .now() + 5) { exit(1) }
    }
}

private let take = Take()
private let control = DispatchSource.makeReadSource(fileDescriptor: STDIN_FILENO, queue: .main)
control.setEventHandler {
    var byte: UInt8 = 0
    guard read(STDIN_FILENO, &byte, 1) == 1, byte == 83 else { exit(1) } // EOF cancels
    take.stop() // S = stop and finalize
}
control.resume()
take.authorize()
dispatchMain()
