# Mobile Capture UX Scripts & Overlay Descriptions

## Purpose
This document provides exact text strings, step-by-step instructions, and overlay graphics descriptions for the mobile capture screens. Designed for elderly users with large buttons, high-contrast text, and one action per screen.

---

## Screen 1: Face Capture

### Initial State (Before Camera Opens)

**Title:** "Face Photo"  
**Subtitle:** "Step 1 of 2"

**Main Instruction Text:**
```
Place phone facing you.
Keep your face centered and look straight.
Hold for 3 seconds.
```

**Visual Elements:**
- Large icon: Face silhouette (outline)
- Centered oval guide frame (640x800px equivalent)
- Text overlay: "Center your face here" (appears above guide)

**Button:**
- Primary button: "Open Camera" (large, 56px height minimum)
- Icon: Camera icon on left

**Tips Card (Below Camera Area):**
```
Tips for best results:
• Face the camera directly
• Keep neutral expression
• Ensure good, even lighting
• Remove glasses if possible
```

---

### Camera Active State

**Overlay Guide:**
- **Shape:** Rounded oval (640x800px, border-radius: 50%)
- **Border:** 4px solid primary color, 70% opacity
- **Position:** Centered vertically and horizontally
- **Text Banner:** "Center your face here" (appears above oval, primary background)

**Real-time Feedback:**
- If face detected: Green border pulse animation
- If face too close: "Move back slightly" (amber text)
- If face too far: "Move closer" (amber text)
- If face off-center: Arrow pointing to center direction
- If lighting poor: "Improve lighting" icon + text

**Capture Button:**
- Large circular button (80px diameter) at bottom center
- Icon: Camera icon
- Text: "Capture Photo"
- Pulsing animation when ready

---

### After Capture (Preview State)

**Preview Image:**
- Full-screen preview of captured image
- Overlay: Semi-transparent dark layer with controls

**Action Buttons (Bottom):**
- **Retake:** Outline button, left side (50% width)
  - Icon: Refresh/Retry icon
  - Text: "Retake"
  
- **Use Photo:** Primary button, right side (50% width)
  - Icon: Checkmark
  - Text: "Use Photo"

**Quality Check Messages:**
If image fails QC:
- **Too Dark:** "Image too dark. Try again with better lighting or use flash."
- **Too Blurry:** "Image is blurry. Hold phone steady and try again."
- **Face Not Detected:** "Face not detected. Make sure your full face is visible."
- **Glare/Glasses:** "Remove glasses or reduce glare and try again."

---

## Screen 2: Eye Close-up Capture

### Initial State (Before Camera Opens)

**Title:** "Eye Close-up"  
**Subtitle:** "Step 2 of 2"

**Main Instruction Text:**
```
Now pull down lower eyelid gently with your finger
and look up — take a close photo of the eye.
```

**Visual Elements:**
- Large icon: Eye icon (outline)
- Centered rectangular guide frame (720x480px)
- Text overlay: "Position eye area here"

**Button:**
- Primary button: "Open Camera" (large, 56px height minimum)
- Icon: Camera icon on left

**Critical Instructions Card (Red/Amber Border):**
```
⚠️ Important: How to capture

1. Gently pull down your lower eyelid with your finger
2. Look upward to expose the inner eyelid
3. The pink/red inner eyelid (conjunctiva) must be visible
4. Ensure the white of eye (sclera) is also visible
```

---

### Camera Active State

**Overlay Guide:**
- **Shape:** Rounded rectangle (720x480px, border-radius: 24px)
- **Border:** 4px solid primary color, 70% opacity
- **Position:** Centered vertically and horizontally
- **Text Banner:** "Position eye area here" (appears above rectangle)

**Animated Scanning Line:**
- Horizontal line (2px height) moving top-to-bottom
- Color: Primary color, 50% opacity
- Animation: 2-second cycle, continuous loop
- Purpose: Guides user to position eye correctly

**Real-time Feedback:**
- If eye detected: Green border pulse
- If eyelid not pulled: "Pull down lower eyelid" (amber text)
- If looking wrong direction: "Look upward" (amber text)
- If too close: "Move back slightly" (amber text)
- If conjunctiva not visible: "Inner eyelid not visible. Pull eyelid down more."

**Capture Button:**
- Large circular button (80px diameter) at bottom center
- Icon: Camera icon
- Text: "Capture Eye Photo"
- Pulsing animation when ready

---

### After Capture (Preview State)

**Preview Image:**
- Full-screen preview of captured eye image
- Overlay: Semi-transparent dark layer with controls

**Action Buttons (Bottom):**
- **Retake:** Outline button, left side (50% width)
  - Icon: Refresh/Retry icon
  - Text: "Retake"
  
- **Analyze:** Primary button, right side (50% width)
  - Icon: Checkmark
  - Text: "Analyze"

**Quality Check Messages:**
If image fails QC:
- **Too Dark:** "Image too dark. Use flash or move to brighter area."
- **Too Blurry:** "Image is blurry. Hold phone steady and try again."
- **Eye Closed:** "Eye is closed. Pull eyelid down and look up."
- **Conjunctiva Not Visible:** "Inner eyelid not visible. Pull lower eyelid down more."
- **Glare:** "Too much glare. Adjust angle or lighting."

---

## Lighting Assistance

### Flash Prompt (Single Tap)
**Trigger:** When ambient light < threshold

**Message:**
```
💡 Low light detected
Tap to enable flash for better results
```

**Button:**
- Flash icon button (48x48px)
- Toggle: On/Off state
- Position: Top-right corner of camera view

---

### Color Calibration Prompt (Optional)

**Trigger:** When color accuracy may be affected

**Message:**
```
For best color accuracy:
Place a white paper (or plain white palm) 
next to your cheek for 2 seconds
```

**Button:**
- "Calibrate" button (optional, can skip)
- "Skip" button (always available)

---

## Fallback Instructions (When Capture Fails)

### Too Dark
**Message:**
```
❌ Image too dark

Try these:
1. Move to a brighter area
2. Turn on flash (tap flash icon)
3. Face a window or light source
4. Hold a white paper near your face

[Retry] [Skip for now]
```

---

### Motion Blur
**Message:**
```
❌ Image is blurry

Try these:
1. Hold phone steady with both hands
2. Rest elbows on a table
3. Count to 3 before capturing
4. Ensure good lighting

[Retry] [Skip for now]
```

---

### Eye Closed / Conjunctiva Not Visible
**Message:**
```
❌ Inner eyelid not visible

Try these:
1. Pull lower eyelid DOWN with your finger
2. Look UPWARD (toward ceiling)
3. Hold position for 2 seconds
4. Make sure pink/red area is visible

[Retry] [Skip for now]
```

---

### Glare / Reflection
**Message:**
```
❌ Too much glare detected

Try these:
1. Adjust phone angle slightly
2. Move away from bright light source
3. Remove glasses if wearing
4. Use flash if in dark area

[Retry] [Skip for now]
```

---

## Overlay Graphics Descriptions

### 1. Face Capture Guide
**Visual:** Rounded oval frame
- **Dimensions:** 640px width × 800px height (scaled to screen)
- **Border:** 4px solid, primary color (#3B82F6), 70% opacity
- **Background:** Transparent
- **Border Radius:** 50% (creates oval shape)
- **Position:** Centered on screen
- **Animation:** Subtle pulse when face detected (scale 1.0 → 1.02 → 1.0, 2s cycle)

**Text Banner:**
- **Text:** "Center your face here"
- **Background:** Primary color, solid
- **Text Color:** White
- **Padding:** 12px horizontal, 8px vertical
- **Border Radius:** 20px
- **Position:** 32px above oval guide
- **Font Size:** 16px, bold

---

### 2. Eye Capture Guide
**Visual:** Rounded rectangle frame
- **Dimensions:** 720px width × 480px height (scaled to screen)
- **Border:** 4px solid, primary color (#3B82F6), 70% opacity
- **Background:** Transparent
- **Border Radius:** 24px
- **Position:** Centered on screen

**Scanning Line Animation:**
- **Shape:** Horizontal line, 2px height
- **Width:** 100% of guide width
- **Color:** Primary color, 50% opacity
- **Animation:** Moves top-to-bottom in 2 seconds, loops continuously
- **Position:** Within guide rectangle

**Text Banner:**
- **Text:** "Position eye area here"
- **Background:** Primary color, solid
- **Text Color:** White
- **Padding:** 12px horizontal, 8px vertical
- **Border Radius:** 20px
- **Position:** 32px above rectangle guide
- **Font Size:** 16px, bold

---

### 3. Quality Indicators

**Face Detected (Green):**
- **Icon:** Checkmark circle
- **Color:** Green (#10B981)
- **Position:** Top-left of guide
- **Animation:** Fade in, scale up (0.8 → 1.0)

**Face Not Detected (Amber):**
- **Icon:** Alert triangle
- **Color:** Amber (#F59E0B)
- **Position:** Top-left of guide
- **Text:** "Face not detected"

**Lighting Poor (Amber):**
- **Icon:** Lightbulb outline
- **Color:** Amber (#F59E0B)
- **Position:** Top-right of guide
- **Text:** "Improve lighting"

---

## Accessibility Considerations

### Text Sizes
- **Title:** 24px minimum (28px preferred)
- **Body Text:** 18px minimum (20px preferred)
- **Button Text:** 20px minimum (24px preferred)
- **Instructions:** 16px minimum (18px preferred)

### Contrast Ratios
- **Text on Background:** WCAG AA minimum (4.5:1)
- **Text on Primary:** WCAG AA minimum (4.5:1)
- **Button Borders:** High contrast (3:1 minimum)

### Touch Targets
- **Buttons:** Minimum 44x44px (56x56px preferred)
- **Icons:** Minimum 24x24px (32x32px preferred)
- **Spacing:** 8px minimum between interactive elements

### Color Blindness
- Use icons + text (not color alone)
- Patterns/textures for status indicators
- High contrast borders for guides

---

## Animation Timing

### Guide Pulse (Face Detected)
- **Duration:** 2 seconds
- **Easing:** Ease-in-out
- **Scale:** 1.0 → 1.02 → 1.0

### Scanning Line (Eye Capture)
- **Duration:** 2 seconds (one cycle)
- **Easing:** Linear
- **Loop:** Infinite

### Button Press Feedback
- **Duration:** 150ms
- **Scale:** 1.0 → 0.95 → 1.0
- **Purpose:** Tactile feedback

---

## Localization Notes

All text strings should be:
1. **Concise:** Maximum 2 lines per instruction
2. **Action-oriented:** Use imperative verbs ("Pull", "Look", "Hold")
3. **Simple language:** Avoid medical jargon
4. **Culturally appropriate:** Consider local customs and gestures

**Example Translations:**
- English: "Pull down lower eyelid"
- Spanish: "Baje el párpado inferior"
- Hindi: "नीचे की पलक को नीचे खींचें"

---

## References

- WCAG 2.1 AA Guidelines: https://www.w3.org/WAI/WCAG21/quickref/
- Material Design Touch Targets: https://material.io/design/usability/accessibility.html
- iOS Human Interface Guidelines: https://developer.apple.com/design/human-interface-guidelines/

