"""Hands-free voice interaction loop for PRIME V2."""
from __future__ import annotations

import threading

from prime import GenerationCancelled
from voice import VoiceError


def run_voice_mode(session, adapter, voice, display_factory, tool_callback) -> None:
    """Listen, generate, and speak; speech during generation cancels the stream."""
    voice.validate_output()
    print("\n[VOICE] Voice mode active. Speak naturally; Ctrl+C returns to text mode.")
    print("[VOICE] Headphones are recommended to prevent speaker audio triggering the microphone.")
    while True:
        worker = None
        try:
            print("[VOICE] Listening...")
            audio = voice.listen_once(start_timeout=None)
            if audio is None:
                continue
            user_text = voice.transcribe(audio)
            if not user_text:
                print("[VOICE] I didn't catch that. Please try again.")
                continue
            print(f"\nYOU (voice) > {user_text}")
            if user_text.strip().lower() in {"exit voice mode", "stop voice mode", "back to text mode"}:
                print("[VOICE] Returning to text mode.")
                return

            display = display_factory()
            finished = threading.Event()
            outcome = {}

            def generate():
                try:
                    outcome["answer"] = session.send_stream(
                        user_text,
                        display.answer,
                        on_tool=tool_callback(display),
                        on_reasoning=display.reasoning,
                    )
                except BaseException as exc:
                    outcome["error"] = exc
                finally:
                    finished.set()

            worker = threading.Thread(target=generate, name="prime-voice-generation", daemon=True)
            worker.start()
            try:
                interrupt_audio = voice.listen_once(
                    stop_event=finished,
                    start_timeout=None,
                    on_speech_start=adapter.cancel_generation,
                    speech_filter=lambda: adapter.is_generating,
                )
            except VoiceError:
                adapter.cancel_generation()
                worker.join()
                display.finish()
                raise
            worker.join()
            display.finish()

            if interrupt_audio is not None:
                interrupted_text = voice.transcribe(interrupt_audio)
                if interrupted_text:
                    print(f"\nYOU (interrupt) > {interrupted_text}")
                    continue

            error = outcome.get("error")
            if error and not isinstance(error, GenerationCancelled):
                print(f"\nPRIME error: {type(error).__name__}: {error}")
                continue
            if error:
                print("\n[VOICE] Response interrupted.")
                continue

            answer = outcome.get("answer", "")
            if answer:
                try:
                    interrupted_text = voice.speak_interruptibly(answer)
                except VoiceError as exc:
                    print(f"\n[VOICE] Speech output unavailable: {exc}")
                    print("[VOICE] Returning to text mode.")
                    return
                if interrupted_text:
                    print(f"\nYOU (interrupt) > {interrupted_text}")
        except KeyboardInterrupt:
            adapter.cancel_generation()
            if worker is not None and worker.is_alive():
                worker.join(timeout=5.0)
            voice.stop_playback()
            print("\n[VOICE] Returning to text mode.")
            return
