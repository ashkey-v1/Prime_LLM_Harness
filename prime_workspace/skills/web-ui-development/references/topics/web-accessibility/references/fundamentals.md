# Web Accessibility Fundamentals

## Semantic structure and names
Use landmarks, headings in meaningful hierarchy, lists, tables and native controls for their intended purpose. Every control needs a programmatic name. Link text should describe its destination or action; images need useful alternative text when informative and empty alt text when decorative.

## Keyboard and focus
All functionality must be keyboard-operable. Maintain logical focus order and a visible focus indicator. Menus/dialogs must manage focus on open, constrain focus only when appropriate, close predictably and restore focus to the trigger. Never create keyboard traps.

## Forms and feedback
Associate labels, instructions and errors with inputs. Identify the field and explain how to fix an error. Do not communicate validity by color alone. Announce important asynchronous status changes using appropriate live-region behavior without announcing every minor update.

## Visual access
Check text and non-text contrast, zoom, reflow, text spacing and target size. Do not clip content when text enlarges. Avoid relying on hover-only disclosure. Ensure focus remains visible and is not obscured by sticky headers or overlays.

## Media and motion
Provide captions or transcripts when needed. Respect reduced-motion preferences; remove nonessential parallax, large movement and autoplay effects when requested. Never make essential information available only through animation.

## Testing
Combine automated scanning with keyboard-only use, zoom/reflow checks and representative screen-reader testing. Record browser, assistive technology and scope; an automated score alone cannot prove conformance.
