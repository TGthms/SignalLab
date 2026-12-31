# Signal Lab 1.4

A compact browser app for sending data through sound and learning how audio modems work. Includes EAS / SAME studies and International Morse code.

**Live app:** https://tgthms.github.io/SignalLab/

**Repository:** https://github.com/TGthms/SignalLab

## Use it

Choose **Encoder** to compose text, emoji, JSON, or a small file and turn it into audio. Choose **Decoder** on another device, start the microphone, then transmit. Both devices can use the same live app. No pairing or account is required. Start with a short message in a quiet room.

For a one-device experiment, use **Run a demo** or the encoder's **Test in decoder** button (↻). These feed the actual generated audio waveform into the receiver, without microphone permission.

## Languages

Choose the interface language in the top bar: English, Español, Français, Deutsch, Italiano, Português (Brasil), Português (Portugal), Nederlands, Dansk, Svenska, Norsk bokmål, Suomi, Polski, Čeština, Magyar, Română, Ελληνικά, Türkçe, Русский, Українська, العربية, עברית, हिन्दी, ไทย, Tiếng Việt, Bahasa Indonesia, 日本語, 한국어, 简体中文, or 繁體中文. The selection is saved in your browser and applies to the app, learning content, and privacy and safety pages. Messages, files, recordings, and received content stay on the device and are never submitted to an external translation service.

- **Light, dark, and system themes** with a saved preference.
- **Custom data modulation:** BFSK, DBPSK, DQPSK, OOK, or 4-FSK. Choose Automatic in Decoder or match the method manually; BFSK remains the default and is compatible with older versions. Phase modes are experimental and offer 1.8 kHz or a 20.5 kHz carrier. The high carrier needs a sample rate of at least 44.1 kHz; real speaker and microphone support varies and the signal is not guaranteed inaudible. A successful Safari transmission from a 2022 MacBook Air M2 to an iPhone 16 Pro Max has been user-reported; manufacturer specifications alone do not establish compatibility with other devices.
- **Settings links:** share the selected signal settings without message contents; the receiver chooses when to start its microphone.
- **Three modem profiles:** Resilient (100 bit/s), Balanced (300 bit/s), Fast (600 bit/s). The decoder detects these rates automatically by default; a manual rate is optional.
- **Declared repetition:** 1×, 2×, or 3×. The checksummed opening header declares a transfer ID, total copies, and copy index before the payload arrives. Each full copy must pass CRC-32. The receiver compares metadata and original payload bytes, counting only distinct indices. Missing copies remain incomplete; differing copies produce a conflict.
- **WAV export for custom data and Morse, recording import**, plus original-byte payload downloads. Files are limited to 8 KiB; uncompressed PCM WAV recordings are processed in chunks, while other formats are limited to five minutes / 50 MB.
- **Morse:** text at 5–35 WPM and a 700 Hz keyed tone, dots/dashes preview, WAV export and streaming microphone/file decoding at a matching receive speed. Learn includes complete supported-character tables with tap-to-hear examples, timing explanations and ITU/ARRL resources. Morse has no checksum or copy plan; results are labelled decoded, never CRC-verified.
- **SAME studies:** editable header fields, a silent internal decoder test using the generated waveform, and optional playback of actual SAME modulation, attention signal, attached announcement audio, or browser speech. EAS/SAME WAV export is unavailable.
- **Local educational lookup:** a bundled NOAA SAME directory names geographic areas and explains PSSCCC, FIPS state/county identifiers, and locally defined county partitions.
- **Learn:** interactive bit tones, waveform and spectrum comparison, a UTF-8 byte inspector, annotated SAME headers, verification explanations, and reception tips.
- **Input diagnostics:** high-frequency band-energy indication, real dBFS level, tone-energy detection, auto-scaled waveform, paused-capture recovery, and a local WAV export of the last 30 seconds. The capture history is bounded and is never uploaded.
- **Receive log:** up to 50 in-memory results from the current tab. Earlier messages in a listening session are also shown below the latest decoder result.

## Tools in 1.4

- [Analyzer](https://tgthms.github.io/SignalLab/#tools/analyzer) shows generated samples, live input or imported recordings (16 MiB and 120 s maximum, first channel, decoded at 48 kHz). Drag A/B cursors, pinch or use +/−, and pan after zooming. Select 512, 2048 or 4096 FFT samples. Save a reference trace for a same-sample-rate comparison. Up to four sources remain in tab memory. Peaks use windowed FFT bins in dBFS, not calibrated sound pressure. The compatibility report includes browser details and recent decodes, including simulations. Its results cannot establish physical speaker performance.
- [Chat](https://tgthms.github.io/SignalLab/#tools/chat) uses BFSK at 300 bit/s. Start the microphone on each device. Take turns transmitting short messages. Local decoding pauses during chat output and resumes if the microphone was already enabled. Tap **Confirm receipt** to send a reply. A check indicates receipt of a matching packet, not authentication. Nearby listeners can read the messages. Chat and receive log have separate clear controls.
- [Morse practice](https://tgthms.github.io/SignalLab/#tools/practice) accepts a touch, mouse press or Space on the focused key. Shorter than two dot units counts as a dot. The gap slider sets the wait before grading. Choose Playback → Character for listening questions. Score persistence is optional.
- An optional local draft remembers the last text or JSON editor. Presets store signal settings. Remove offline copy clears the app asset cache independently of these settings.

Decoder → Automatic tries all five data methods, including both phase frequencies when capture is at least 44.1 kHz. SAME and Morse run alongside them. Match the Morse speed manually. BFSK remains the default to avoid extra processing on mobile. OOK and 4-FSK use fixed timing and are experimental on actual devices. Learn → Compare the signals also offers silent 8-FSK, Manchester, chirp and 16-QAM illustrations.

In Advanced transmission settings, select Reed–Solomon protection to correct up to 4 or 16 byte errors per block. A valid header is still required. Try Damaged bytes in the simulator. The EAS county map uses simplified 2017 US Census boundaries from us-atlas 3 matched by FIPS to the local directory. Areas missing from either dataset are omitted. This is a historical learning aid, not an authoritative alert coverage map.

## Workbench tools

Open **Share receiver settings** below the encoder actions. **Set up the receiver** applies the current signal to the local decoder with automatic speed detection. The ordinary Decoder tab keeps independent settings. Scan the QR with a second device, start its microphone, then select **Send test** on the sender. Check for a verified `SL` on the receiving device. The probe sends one copy using the current signal and speed. The QR contains a settings URL only. A localhost URL works only on its own device, so use the HTTPS site for two-device experiments.

On phones, expand Signal monitor above the workbench. Use the signal monitor selector to switch between the waveform, spectrum and spectrogram. Dashed lines indicate target frequencies. The spectrogram shows frequency horizontally and successive snapshots downward, with brighter bands indicating stronger components. Freeze holds the display while capture continues. Preview plots use generated samples. The live display uses analyser snapshots and is not a recording.

Learn → Try the simulator opens a dedicated silent experiment at `#learn/channel`. Search Learn by topic, event name, description or code, or jump to a section in the current lesson. It sends the short text with the selected modulation through a gain stage, optional 12 ms echo, two low-pass stages and repeatable noise. The receiver checks the resulting packet. The plots compare the same 20 ms of the opening tones. This model cannot predict device compatibility. EAS / SAME → Read a header shows the selected fields, stage durations and conventional partition positions. The grid is a schematic, not an official coverage map.

## Offline use

Choose **Save offline** in the footer on HTTPS or localhost and wait for **Available offline**. Choose Install app when offered or use the browser’s Add to Home Screen command where supported. The cache includes the app, local references and every language pack. It excludes personal messages, recordings and external links. Browser speech voices may still require a connection. Close all tabs and standalone windows for this site to apply a downloaded update. Clear site data to remove the cache.

After changing static assets run `npm run build:offline` and commit the regenerated asset list. The QR encoder in `dist/qr.js` is qrcode-generator 1.4.4 by Kazuhiko Arase, adapted for ES modules under the MIT license.

## Run locally

Python 3 is required:

```sh
python3 serve.py
```

The browser opens at http://127.0.0.1:5194/. On macOS, you can also double-click **Start Signal Lab.command**. Keep the terminal running while using the local app. Press Control-C to stop it. If the port is busy, run `python3 serve.py --port 5195`.

Opening `dist/index.html` directly from disk is unsupported: ES modules and workers need an HTTP origin. Microphone access requires HTTPS or localhost and browser permission.

## Microphone capture

The decoder accepts quiet microphone-level tones; acquisition is not gated at generated-WAV amplitude. The scope automatically scales quiet input for visibility, while the level meter reports the original RMS amplitude.

AudioWorklet capture is loaded from bundled code through a Blob URL, avoiding a separate worklet-script download. If the host blocks AudioWorklet, the app uses a ScriptProcessor compatibility path when available. Diagnostics show the secure-origin status, microphone API, capture engine, sample rate, and selected input. Microphone input is not monitored through speakers.

Embedded browsers can impose additional permission or audio restrictions. Open the live HTTPS app in a current Safari, Chrome, Firefox, or Edge browser if necessary. Hardware, noise, speaker distortion, and room echoes still affect physical reception; automated waveform tests cannot certify every device or room.

## Development and checks

The checked-in `dist/` runs without a build step. `npm start` launches the local Python server; `npm test` runs the signal checks below. The navigation and protocol selector use HeroUI React buttons, and icons use locally bundled Material Symbols. To change those components, run `npm ci` followed by `npm run build:ui` and commit the regenerated files in `dist/`. Node.js 24 is used in CI:

```sh
node tests/codec.test.mjs
node tests/transfers.test.mjs
node tests/locations.test.mjs
node tests/capture.test.mjs
node tests/acoustic.test.mjs
```

Tests cover differential phase modulation, streaming, repeated copies and long transfers with clock drift, plus noisy unaligned transfers at 44.1/48 kHz; UTF-8 and binary round trips; checksum failure; 8 KiB transfers at ±0.1% clock drift; header-first repeat plans; independent copy counts; missing, corrupt, and conflicting copies; live timeout; SAME physical-burst counting; geographic lookup; actual worklet processor batching; capture fallback; and cleanup.

GitHub Actions also runs browser workflow checks with Playwright, including mobile layout, demo preservation, accessibility state, and large-transfer behavior. GitHub Actions runs these checks before deploying `dist/` to GitHub Pages. Pushes to `main` publish the HTTPS app. No secrets or server services are required.

## Limits

Custom data uses Signal Lab protocol v2; v1 packets can still be decoded, with a legacy indicator because they do not declare a repetition plan. There is no encryption, sender authentication, forward error correction, automatic acknowledgement, or retransmission. CRC-32 checks accidental corruption; it is not an authenticity check.

SAME is a study implementation, not certified emergency alert equipment. In the U.S., [47 CFR § 11.45](https://www.ecfr.gov/current/title-47/section-11.45) restricts transmitting EAS codes and attention signals, including recordings or simulations, except for specified authorized uses. A disclaimer or test label is not authorization. Do not broadcast, stream, publish, or feed these signals into alert systems unless your use is authorized. Local playback, recording and sharing may also raise legal or safety questions. Rules may differ outside the U.S.; consult qualified counsel for your use. The [FCC has enforced this rule](https://docs.fcc.gov/public/attachments/DA-24-1285A1_Rcd.pdf). It compares distinct complete parsed headers and counts repeated end markers. It does not reconstruct partially corrupt SAME headers by bitwise majority or transcribe speech. SAME's fixed three-burst format is preserved; custom repetition fields are never inserted into SAME audio.

In EAS/SAME mode, browser speech and attached recordings (up to 90 seconds) are for live playback; EAS/SAME WAV export is unavailable. The internal decoder test processes the generated signal silently, without speaker playback. Custom-data playback and internal tests generate audio in bounded chunks, with no five-minute transmission cap. WAV export streams to disk where the browser supports the File System Access API; other browsers assemble the WAV in memory and may struggle with large exports. Uncompressed PCM WAV recordings are imported in bounded chunks, including recordings over five minutes or 50 MB. Other formats and unsupported WAV encodings still have a five-minute / 50 MB limit. Large payloads can take tens of minutes. Imported recordings and microphone audio stay on the device. Received data is displayed as text or offered for download; it is not automatically executed. Receptions are cleared on reload.

The NOAA location directory is a dated snapshot and includes legacy entries. Names are presented as NOAA lists them, with state names expanded; current coverage and partition definitions should be checked against NOAA's live tables. A six-digit format alone does not establish that a code is currently assigned.

## Layout

- `dist/app.mjs`: application state, playback, reception UI, themes, and education.
- `dist/signal-plan.mjs`: transfer duration estimation.
- `dist/custom-stream.mjs`, `dist/custom-worklet.mjs`: incremental modulation, WAV encoding, and streamed playback.
- `dist/demo.mjs`: independent example waveform generation.
- `dist/style.css`, `dist/design.css`: component styles and the visual design layer.
- `ui/`: HeroUI component source and reproducible build for the checked-in browser bundle and Material Symbols sprite.
- `dist/codec.mjs`: modulation, streaming demodulation, CRC, and framing.
- `dist/transfers.mjs`: custom repetition verification and SAME burst grouping.
- `dist/wav-reader.mjs`: bounded uncompressed WAV import.
- `dist/lesson-signal.mjs`, `dist/share-settings.mjs`: interactive signal illustrations and settings-only links.
- `dist/receive-worker.mjs`: decoding outside the main thread.
- `dist/capture.mjs`: bundled worklet and compatibility capture.
- `dist/locations.mjs`, `dist/data/`: local NOAA place lookup.
- `tests/`: signal, transfer, geographic, and capture tests.
- `.github/workflows/pages.yml`: check and deployment workflow.
- `PROTOCOL.md`: custom wire format.

## References

- [NOAA: SAME location-code directory](https://www.weather.gov/source/nwr/SameCode.txt)
- [NOAA: using SAME codes](https://www.weather.gov/nwr/usingsame)
- [NOAA: county partitions](https://www.weather.gov/dsb/nwr_sameenz)
- [NOAA NWSI 10-1712 (archived, 2005)](https://www.weather.gov/media/directives/010_pdfs_archived/pd01017012a.pdf)
- [MDN: microphone capture](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia)

The preserved `.openai/hosting.json` records an earlier, unavailable Sites registration. Active hosting is GitHub Pages; that Sites identity is not used by the deployment workflow.

## Receiver tuning

Wait for **Microphone ready** before transmitting. Normal sensitivity balances the two custom tone levels automatically; Higher lowers the acquisition floor and permits two damaged sync bits after a recognizable preamble. All payloads still require the full checksum. Copy slots distinguish a missed header, header-only reception, a checksum failure, and a verified copy. The first custom copy provides about 1.8 seconds of training tones; later copies use 0.32–0.64 seconds. The initial lead remains useful for settling a phone input path.

On browsers with the Audio Session API, playback declares `playback` intent and microphone capture declares `play-and-record`. This is intended to give iPhone playback media-volume behavior under Ring/Silent; older/embedded browsers may still control routing differently. The page returns the session to `auto` after use. Microphone capture has its own context, which Stop fully closes after stopping tracks and disconnecting the graph; it is not reused as an idle playback context. Before any media is playing, iOS may normally show ringtone volume. Use the side buttons during playback, or Control Center to set media volume beforehand. See [WebKit’s explanation](https://bugs.webkit.org/show_bug.cgi?id=252746) and the [Audio Session specification](https://w3c.github.io/audio-session/).

Automated checks cover channel coloration, echoes, startup truncation, sensitivity and copy diagnostics. Specific speaker/phone combinations and silent-switch behavior require physical testing.

The microphone stays enabled between results and across in-app pages. Custom transfers have independent IDs and log entries, including header-only failures; late status changes cannot replace a newer message on screen. Multiple SAME messages are counted in independent three-header sets. Imports and demos require stopping the live microphone first, so they never silently replace its decoder. A screen wake lock is requested while listening and released on Stop. Context interruptions are retried while visible; hardware disconnection or revoked permission still requires attention, and iOS may suspend capture in the background or after a manual screen lock.

## Waveform and playback display

The idle view is a 25 ms sample of the generated signal. During playback an AnalyserNode reads actual output samples; a separate labelled timeline shows elapsed/total buffer time from the audio clock. Browser speech has an elapsed timer and an explicit unavailable-waveform label because it does not pass through that audio graph. Mic input takes priority in the waveform when listening and transmitting simultaneously. Playback level is controlled with system media volume; there is no app volume slider. Stop clears the input meter and live guidance while keeping saved reception results.

## Morse learning

Choose Encoder → Morse, set a speed and transmit supported uppercase text. On the receiving device, match **Morse receive speed** (15 WPM by default). Tone detection targets 700 Hz; this is not a general arbitrary-pitch or automatic-speed CW reader. A long quiet gap ends a Morse message and the live session stays open. The supported alphabet, digits, É and punctuation appear in Learn → Morse code; tap any entry to hear it at 15 WPM.

References: [ITU-R M.1677-1](https://www.itu.int/rec/R-REC-M.1677-1-200910-I/en), [ARRL learning Morse](https://www.arrl.org/learning-morse-code/), [W1AW practice audio and text](https://www.arrl.org/code-practice-files).
