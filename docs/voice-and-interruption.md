# Voice and interruption

PRIME V2 has an optional local voice mode. It does not start, stop, or configure
the llama.cpp server.

## Components

- Microphone capture: `sounddevice`
- Speech recognition: `faster-whisper`, preferring NVIDIA CUDA/FP16 and falling
  back to CPU/int8 if CUDA initialization fails.
- Speech synthesis: `piper-tts`, using the selected local ONNX voice model.
- Default recognition model: `small` (downloaded by Faster-Whisper on first use).

## Setup

Install the V2 requirements into the environment used to run PRIME:

```powershell
..\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Set `PRIME_PIPER_MODEL` to the full path of the Piper Danny voice model.
The matching `.onnx.json` configuration file must sit beside the ONNX model.

```powershell
$env:PRIME_PIPER_MODEL = "D:\path\to\en_US-danny-low.onnx"
..\venv\Scripts\python.exe .\app.py
```

The voice model is intentionally not bundled or downloaded automatically.
This keeps model files outside the source tree and avoids silently fetching
large assets. If the model path is missing, text mode remains available and
`/voice` reports the exact configuration problem.

## Use

- Type `/voice` to enter hands-free voice mode.
- Speak normally; PRIME transcribes the utterance and sends it through the
  same `ConversationSession` used by text chat.
- PRIME speaks the completed answer through Piper.
- Speak while PRIME is generating to cancel the active llama.cpp HTTP stream.
  PRIME finishes recording that utterance, transcribes it, and starts a new turn.
- Speak while PRIME is talking to stop Piper playback and start a new turn.
- Say "exit voice mode" or press Ctrl+C to return to text mode.

Headphones are recommended. The current implementation uses voice activity
detection, not acoustic echo cancellation; loudspeaker playback can be mistaken
for microphone speech.

Approval-gated tool actions continue to use PRIME's existing terminal confirmation prompt. Voice barge-in detection is paused while that prompt or a synchronous tool handler is active; confirm with the keyboard, then voice interruption resumes during the next model stream.

## Text interruption

Press Ctrl+C during text generation. PRIME closes the active streaming HTTP
response, allowing llama.cpp to stop the in-flight generation, preserves the
existing completed conversation history, discards the interrupted user turn,
and returns to the input prompt.

## Limitations

- Voice activity detection uses an RMS energy threshold and silence timeout;
  microphone gain and room noise can affect detection.
- Full live hardware barge-in testing is still required on the target PC.
- Piper's ONNX voice model must be supplied locally.
