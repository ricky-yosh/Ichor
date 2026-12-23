# Dictating a Point & Tell instruction

Typing works without microphone access. For speech, use the packaged
macOS editor. Build from the workspace root with the pinned Blood
toolchain, macOS 15 or later and Xcode Command Line Tools.

```sh
sh tools/build.sh desktop
open build/Ichor.app
```

Connect to your session. Select a visible object in **Scene** or a
verified event in **Recorded events**. Choose **Dictate on this Mac**
and decide whether to grant speech and microphone access. Wait for
**Microphone on**, then speak. Choose **Stop and review** or let the
20-second limit end the take. **Cancel dictation** or Escape drops it.

Review the private transcript. Choose **Use text** or **Append to
instruction** to copy it into the editable field. **Discard transcript**
keeps the original field unchanged. Check the target, reach, text and
recipient in **Review task**. Only **Submit point.grant** shares the
instruction with the local service and designated writer. It makes no
project edit. Correcting a shared target keeps that task's instruction.

## Privacy and limits

The helper uses the default macOS speech locale and current audio input.
It checks [local recognition support](https://developer.apple.com/documentation/speech/sfspeechrecognizer/supportsondevicerecognition)
and [requires on-device recognition](https://developer.apple.com/documentation/speech/sfspeechrecognitionrequest/requiresondevicerecognition).
Unsupported languages, missing models, unavailable devices, denied access
and failed recognition return to typing. Ichor makes no network fallback
and never changes your permissions. The separate macOS keyboard
[Dictation shortcut](https://support.apple.com/guide/mac-help/use-dictation-mh40584/mac)
uses your system settings.

Ichor starts one bundled helper only after a click. It passes no project,
selection or recipient to the helper. Audio stays in memory. A private
pipe carries a ready signal and the final text. Ichor saves no audio or
transcript files, copies nothing to the clipboard and omits speech from
layout and diagnostic data. Changing the selected object or event,
switching away from the panel, losing access or closing the editor
cancels a pending take. After you use the text you can correct the
selection without repeating the instruction. The editor supports one take at
a time. The total instruction limit is 4,096 UTF-8 bytes.

The bare `build/ichor-editor` supports typing. Use the app bundle for
speech. This is a local development build without distribution signing
or notarization. A system privacy prompt may appear again after rebuilding.

## Verification

`blood test editor/speech_tests.blood --engine native` exercises synthetic
transcripts, denial, cancellation, stale access, typed fallback and review.
After packaging, run `python3 tests/speech/package.py` and the
[native bundle case](../../PROGRESS/native-parity.md#pairs-still-required)
to check minimum macOS versions and embedded privacy descriptions. These
tests do not open a microphone or interact with system prompts.

For manual QA on a consenting test Mac, try both scene and replay
instructions. Check the system microphone indicator, stop, cancel, panel
switch and window close. Confirm a denial leaves the typed workflow
usable. In an offline session with a supported language, verify the
transcript and correction with a second authorized client. Check that
no instruction reaches it before submission. Keep only the selected
identity, consent outcome and pass or fail result. Exclude audio,
transcripts and screenshots containing private text from evidence.
