"""Hands-free voice interaction loop for PRIME V2.

Voice mode is deliberately push-to-talk-by-turn: PRIME listens for a request,
then responds without monitoring the microphone for barge-in. Ctrl+C is the
single interruption mechanism and returns to the normal terminal prompt.
"""
from __future__ import annotations

from prime import GenerationCancelled
from voice import VoiceError


def run_voice_mode(session, adapter, voice, display_factory, tool_callback) -> None:
    """Listen, process, and speak. Ctrl+C interrupts any stage and exits voice mode."""
    voice.validate_output()
    print("\\n[VOICE] Voice mode active. Ctrl+C interrupts and returns to text mode.")
    print("[VOICE] Say 'exit voice mode' to leave normally.")
    while True:
        display = None
        try:
            print("[VOICE] Listening...")
            audio = voice.listen_once(start_timeout=None)
            if audio is None:
                continue
            user_text = voice.transcribe(audio)
            if not user_text:
                print("[VOICE] I didn't catch that. Please try again.")
                continue
            print(f"\\nYOU (voice) > {user_text}")
            if user_text.strip().lower() in {
                "exit voice mode", "stop voice mode", "back to text mode"
            }:
                print("[VOICE] Returning to text mode.")
                return

            display = display_factory()
            try:
                answer = session.send_stream(
                    user_text,
                    display.answer,
                    on_tool=tool_callback(display),
                    on_reasoning=display.reasoning,
                )
            except GenerationCancelled:
                print("\\n[VOICE] Response interrupted.")
                continue
            finally:
                display.finish()

            if answer:
                voice.speak(answer)

        except KeyboardInterrupt:
            adapter.cancel_generation()
            voice.stop_playback()
            if display is not None:
                display.finish()
            print("\\n[VOICE] Interrupted. Returning to text mode.")
            return
        except VoiceError:
            raise
