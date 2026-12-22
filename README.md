# ComfyUI-Speech-Bubble

[English](README.md) | [日本語 (README_JP.md)](README_JP.md)

---

A custom node for **[ComfyUI](https://github.com/comfyanonymous/ComfyUI)** that overlays comic/manga speech bubbles and text onto generated images.

---

### Preview

| Horizontal Dialogue (横書き) | Vertical Dialogue (縦書き) |
| :---: | :---: |
| ![Horizontal Speech Bubble Example](horizontal.png) | ![Vertical Speech Bubble Example](vertical.png) |

---

> **Upgrading to v2.0.0:** Parameter order in `INPUT_TYPES` has been regrouped by purpose and new parameters (`char_spacing`, `tail_width`, `tail_target_x`, `tail_target_y`) have been added. Because ComfyUI stores widget values as an ordered list, workflows saved with v1.x will load values into mismatched fields. Re-create the node (or right-click → *Fix node*), re-enter your settings, and save the workflow once.

---

- **Vertical & Horizontal Layout**:
  - Supports Japanese vertical text (right-to-left columns) and horizontal text.
  - Top-aligned (vertical) and left-aligned (horizontal) positioning. Indentation can be adjusted with full-width spaces (`　`) or spaces.
  - Character spacing adjustment (`char_spacing`) for both vertical and horizontal layouts.
  - Punctuation adjustment: Positions commas (`、`) and periods (`。`) to the lower-right of the preceding character for horizontal fonts in vertical mode.
  - Automatic rotation for brackets (`（）`, `「」`), dashes, prolonged sound marks (`ー`), and ellipses (`…`, `‥`) with horizontal ink-center alignment for rotated symbols.
- **4 Bubble Styles**:
  - `ellipse`: Elliptical speech balloon.
  - `rounded_rect`: Rounded rectangle (narration box).
  - `thought`: Cloud shape with thought dots.
  - `shout`: Spiked burst bubble.
  - `seed`: Parameter to vary cloud and spike shapes (supports ComfyUI's `control_after_generate`).
- **Tail Direction, Target Aiming, Length, and Base Width**:
  - Direction: `bottom_left`, `bottom_right`, `top_left`, `top_right`, `target`, or `none`.
  - `target` mode aims the tail tip toward normalized image coordinates (`tail_target_x`, `tail_target_y`).
  - `tail_length`: Adjusts the tail length multiplier (`1.0` reaches the target coordinates directly in `target` mode).
  - `tail_width`: Adjusts the tail base width multiplier (`0.2` to `3.0`) for `ellipse` and `rounded_rect` bubbles.
- **Bubble Border Performance**:
  - Border dilation runs only inside the bubble's bounding box using repeated 3×3 `MaxFilter` passes rather than scanning the entire 2× supersampled canvas.
- **Bubble Background Opacity**:
  - `bubble_opacity`: Adjusts background transparency while keeping text and border outlines opaque.
- **Font Name Detection & Custom Fonts**:
  - Parses font metadata (Name Table) to display localized font family names.
  - Automatically detects system fonts on Windows, macOS, and Linux.
  - Supports custom fonts placed in the `fonts/` directory (`.ttf`, `.otf`, etc.).
- **Text Stroke / Outline (袋文字)**:
  - `text_border_width` and `text_border_color` add an outline around characters.
  - Supports both vertical and horizontal text layouts.
- **Color Preview Swatches**:
  - Displays color preview swatches next to `text_color`, `text_border_color`, `bubble_color`, and `bubble_border_color` input widgets.
- **Anti-Aliasing**:
  - 2x supersampling with Lanczos downsampling.
- **Grouped Inputs & Tooltips**:
  - Parameters are grouped by function (text layout, font/text style, bubble shape/position, tail, bubble colors/border, opacity) with hover tooltips.

---

### Installation

#### Via Git Clone
Navigate to your ComfyUI `custom_nodes` directory:
```bash
cd ComfyUI/custom_nodes/
git clone https://github.com/miya805843/ComfyUI-Speech-Bubble.git
```
Then restart ComfyUI.

#### Requirements
- `Pillow >= 9.5.0`
- `numpy`
- `torch` (already included in ComfyUI)

---

### Node Parameters

<p align="center">
  <img src="node.png" alt="ComfyUI Speech Bubble Node" width="400">
</p>

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `image` | `IMAGE` | - | Input image tensor from a generator node (e.g. KSampler). |
| `text` | `STRING` | Multiline | Dialogue or caption text. Full-width spaces (`　`) can be used for indenting. |
| `direction` | `ENUM` | `vertical` | Text direction: `vertical` (Japanese manga style) or `horizontal`. |
| `max_chars_per_line` | `INT` | `10` | Automatic wrapping character limit per column/line. |
| `line_spacing` | `INT` | `6` | Spacing between lines or vertical columns. |
| `char_spacing` | `INT` | `0` | Extra spacing in pixels between characters (`-20` to `50`). Negative values tighten spacing. |
| `font_name` | `ENUM` | System Default | Selected font from system fonts or local `fonts/` folder. |
| `font_size` | `INT` | `36` | Font size in pixels. |
| `text_color` | `STRING` | `#000000` | Hex code or color name for dialogue text. |
| `text_border_width` | `INT` | `0` | Outline/stroke thickness in pixels. Set to `0` for no outline. |
| `text_border_color` | `STRING` | `#FFFFFF` | Color of the text outline/stroke. |
| `bubble_type` | `ENUM` | `ellipse` | Bubble shape: `ellipse`, `rounded_rect`, `thought`, or `shout`. |
| `pos_x` / `pos_y` | `FLOAT` | `0.5`, `0.35`| Normalized bubble center position on the image (`0.0` to `1.0`). |
| `padding` | `INT` | `24` | Padding between text and bubble boundary. |
| `thought_bump_size` | `FLOAT` | `1.0` | Size multiplier for thought (cloud) bumps and shout (spike) heights (`0.2` to `3.0`). |
| `seed` | `INT` | `0` | Random seed for procedural shapes (supports `control_after_generate`). |
| `tail_direction` | `ENUM` | `bottom_left`| Tail direction preset (`bottom_left`, `bottom_right`, `top_left`, `top_right`), `target` (aim at `tail_target_x`/`y`), or `none`. |
| `tail_length` | `FLOAT` | `0.7` | Tail length multiplier (`0.0` to `3.0`). In `target` mode, `1.0` reaches the target coordinates directly. |
| `tail_width` | `FLOAT` | `1.0` | Tail base width multiplier (`0.2` to `3.0`, `1.0` = narrow base, `3.0` = wide base). Used for `ellipse` and `rounded_rect`. |
| `tail_target_x` / `tail_target_y` | `FLOAT` | `0.5`, `0.5` | Normalized target coordinates for the tail tip (`0.0` to `1.0`). Used when `tail_direction` is `target`. |
| `bubble_color` | `STRING` | `#FFFFFF` | Hex code or color name for the bubble background. |
| `bubble_border_width` | `INT` | `3` | Border thickness for the bubble in pixels. |
| `bubble_border_color` | `STRING` | `#000000` | Outline border color for the bubble. |
| `bubble_opacity`| `FLOAT` | `1.0` | (Optional) Background opacity (`0.0` to `1.0`) to reveal background content through the bubble. |
| `opacity` | `FLOAT` | `1.0` | (Optional) Overall opacity of the entire speech bubble and text (`0.0` to `1.0`). |

---

### Acknowledgments

- [INuBq8/ComfyUI-Speech-Bubble](https://github.com/INuBq8/ComfyUI-Speech-Bubble): Referenced for the bubble border dilation optimization (bounding-box cropping with repeated 3×3 `MaxFilter`) and input parameter grouping / tooltips.

---

### License

This project is licensed under the [MIT License](LICENSE).
