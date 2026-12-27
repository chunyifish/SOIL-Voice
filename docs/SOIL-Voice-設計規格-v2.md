# Design System: SOIL Voice

**Stitch project:** 18428945820238161989
**Status:** approved by user and uploaded to Stitch

## 1. Visual Theme & Atmosphere

Calm, minimal classroom tools inspired by the SOIL Voice logo. The interface should feel clear and dependable during a live class, with a restrained visual hierarchy and generous but practical spacing. Use the existing logo without altering its proportions, wordmark, or colors. Traditional Chinese is the primary interface language.

## 2. Color Palette & Roles

- **Forest Green (#0E6135):** primary actions, selected states, key emphasis; directly sampled from the existing logo.
- **Leaf Green (#7CB33B):** restrained secondary accent and positive status details; directly sampled from the existing logo.
- **Earth Brown (#4A3F35):** logo wordmark and selected text accents; directly sampled from the existing logo.
- **Warm White (#FAF9F5):** quiet page background for documentation and supporting areas.
- **Paper White (#FFFFFF):** forms, reading areas, and primary content surfaces.
- **Ink (#1B2923):** primary text, with sufficient contrast for classroom use.
- **Muted Slate (#53645B):** secondary explanations and inactive information.
- **Soft Border (#D5E0D7):** understated dividers and control boundaries.
- **Error Red (#A22F29):** clear errors and disconnected states, paired with text rather than color alone.

## 3. Typography Rules

Use the locally available Microsoft JhengHei and Segoe UI system font stack, with sans-serif fallbacks; do not depend on externally hosted fonts. Traditional Chinese headings are clear and medium-bold, while body and form labels remain legible at normal Windows scale. Student captions are large, comfortably spaced, and easy to read on a phone.

## 4. Component Stylings

- **Buttons:** modestly rounded rectangles, one unmistakable primary action, clearly differentiated disabled and focus states, and large mobile touch targets.
- **Cards and containers:** gently rounded corners, paper-white surfaces, subtle borders, and minimal shadow; avoid decorative clutter.
- **Inputs and forms:** explicit labels, visible focus outline, readable borders, and password fields that never expose saved secrets. Keep all existing controls and error/status text.
- **Status:** a short textual connection state with a small indicator; retain distinct waiting, ready, translating, error, and disconnected states.
- **Captions:** a distraction-free reading surface and a highly legible bottom overlay; preserve existing behavior for timing, language switching, and microphone continuity.
- **Documentation:** generous line height, numbered steps, plain language, and accurate screenshots. Clearly label simulated examples and distinguish local from cloud setup.

## 5. Layout Principles

- Windows settings: a practical teacher workspace with translation controls and phone-sharing controls, adapting to small windows without hiding essential actions.
- Mobile: language selection and connection status above the scrollable captions; listening control within comfortable reach and safe-area insets.
- Floating subtitles: unobtrusive at the screen bottom, preserving click-through behavior and at most two lines.
- Documentation: orient readers around setup, start, student joining, stopping, and troubleshooting; preserve existing versions as archival material.
- Accessibility: visible keyboard focus, adequate contrast, no reliance on color alone, readable text, and responsive layouts.

## 6. Functional Boundaries

The redesign changes presentation and documentation only. Preserve Gemini key handling, optional encrypted storage, translation and playback behavior, five supported languages, existing cloud classroom identity, and existing accessibility semantics. Do not use actual API keys, private recordings, or real classroom conversations in design assets or tests.
