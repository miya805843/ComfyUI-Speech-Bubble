import numpy as np
from PIL import Image
from typing import Tuple, Dict, Any

try:
    import torch
except ImportError:
    torch = None

from .font_manager import FontManager
from .bubble_drawer import BubbleDrawer


class SpeechBubbleNode:
    """ComfyUI用 吹き出し＆セリフ合成カスタムノード"""

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        font_names = FontManager.get_font_names()
        default_font = FontManager.get_default_font_name()

        return {
            "required": {
                # 入力・テキスト
                "image": ("IMAGE", {
                    "tooltip": "Input image tensor to composite the speech bubble onto."
                }),
                "text": ("STRING", {
                    "multiline": True,
                    "default": "こんにちは！\nComfyUIへようこそ！",
                    "tooltip": "Dialogue or caption text. Use full-width spaces for indenting."
                }),
                # テキストレイアウト
                "direction": (["vertical", "horizontal"], {
                    "default": "vertical",
                    "tooltip": "Text layout direction: vertical (right-to-left columns) or horizontal."
                }),
                "max_chars_per_line": ("INT", {
                    "default": 10,
                    "min": 1,
                    "max": 100,
                    "step": 1,
                    "tooltip": "Maximum number of characters per line or vertical column before wrapping."
                }),
                "line_spacing": ("INT", {
                    "default": 6,
                    "min": 0,
                    "max": 50,
                    "step": 1,
                    "tooltip": "Spacing in pixels between lines or vertical columns."
                }),
                "char_spacing": ("INT", {
                    "default": 0,
                    "min": -20,
                    "max": 50,
                    "step": 1,
                    "tooltip": "Extra spacing in pixels between characters (tracking). Negative values tighten spacing."
                }),
                # フォント・文字スタイル
                "font_name": (font_names, {
                    "default": default_font,
                    "tooltip": "Font selected from system fonts or the local fonts/ directory."
                }),
                "font_size": ("INT", {
                    "default": 36,
                    "min": 8,
                    "max": 256,
                    "step": 1,
                    "tooltip": "Font size in pixels."
                }),
                "text_color": ("STRING", {
                    "default": "#000000",
                    "tooltip": "Text color (hex code such as #000000 or color name)."
                }),
                "text_border_width": ("INT", {
                    "default": 0,
                    "min": 0,
                    "max": 30,
                    "step": 1,
                    "tooltip": "Text outline thickness in pixels. Set to 0 for no outline."
                }),
                "text_border_color": ("STRING", {
                    "default": "#FFFFFF",
                    "tooltip": "Text outline color (hex code or color name)."
                }),
                # 吹き出し形状・配置
                "bubble_type": (["ellipse", "rounded_rect", "thought", "shout"], {
                    "default": "ellipse",
                    "tooltip": "Speech bubble shape: ellipse, rounded_rect, thought, or shout."
                }),
                "pos_x": ("FLOAT", {
                    "default": 0.5,
                    "min": 0.0,
                    "max": 1.0,
                    "step": 0.01,
                    "display": "slider",
                    "tooltip": "Normalized horizontal center position of the bubble (0.0 to 1.0)."
                }),
                "pos_y": ("FLOAT", {
                    "default": 0.35,
                    "min": 0.0,
                    "max": 1.0,
                    "step": 0.01,
                    "display": "slider",
                    "tooltip": "Normalized vertical center position of the bubble (0.0 to 1.0)."
                }),
                "padding": ("INT", {
                    "default": 24,
                    "min": 0,
                    "max": 200,
                    "step": 1,
                    "tooltip": "Padding in pixels between text and bubble boundary."
                }),
                "thought_bump_size": ("FLOAT", {
                    "default": 1.0,
                    "min": 0.2,
                    "max": 3.0,
                    "step": 0.05,
                    "display": "slider",
                    "tooltip": "Size multiplier for thought cloud bumps and shout spike heights."
                }),
                "seed": ("INT", {
                    "default": 0,
                    "min": 0,
                    "max": 0xffffffffffffffff,
                    "control_after_generate": "randomize",
                    "tooltip": "Random seed for procedural thought and shout bubble shapes."
                }),
                # しっぽ設定
                "tail_direction": (["bottom_left", "bottom_right", "top_left", "top_right", "target", "none"], {
                    "default": "bottom_left",
                    "tooltip": "Tail direction preset, target (aim at tail_target_x/y), or none."
                }),
                "tail_length": ("FLOAT", {
                    "default": 0.7,
                    "min": 0.0,
                    "max": 3.0,
                    "step": 0.05,
                    "display": "slider",
                    "tooltip": "Tail length multiplier. In target mode, 1.0 reaches the target coordinates directly."
                }),
                "tail_width": ("FLOAT", {
                    "default": 1.0,
                    "min": 0.2,
                    "max": 3.0,
                    "step": 0.1,
                    "display": "slider",
                    "tooltip": "Tail base width multiplier (1.0 = standard narrow base, 3.0 = wide base). Used for ellipse and rounded_rect."
                }),
                "tail_target_x": ("FLOAT", {
                    "default": 0.5,
                    "min": 0.0,
                    "max": 1.0,
                    "step": 0.01,
                    "display": "slider",
                    "tooltip": "Normalized horizontal target position for the tail tip (used when tail_direction is target)."
                }),
                "tail_target_y": ("FLOAT", {
                    "default": 0.5,
                    "min": 0.0,
                    "max": 1.0,
                    "step": 0.01,
                    "display": "slider",
                    "tooltip": "Normalized vertical target position for the tail tip (used when tail_direction is target)."
                }),
                # 吹き出し色・枠線
                "bubble_color": ("STRING", {
                    "default": "#FFFFFF",
                    "tooltip": "Bubble fill color (hex code or color name)."
                }),
                "bubble_border_width": ("INT", {
                    "default": 3,
                    "min": 0,
                    "max": 30,
                    "step": 1,
                    "tooltip": "Bubble border thickness in pixels."
                }),
                "bubble_border_color": ("STRING", {
                    "default": "#000000",
                    "tooltip": "Bubble border color (hex code or color name)."
                }),
            },
            "optional": {
                "bubble_opacity": ("FLOAT", {
                    "default": 1.0,
                    "min": 0.0,
                    "max": 1.0,
                    "step": 0.05,
                    "display": "slider",
                    "tooltip": "Background opacity of the bubble fill (0.0 to 1.0). Keeps text and border opaque."
                }),
                "opacity": ("FLOAT", {
                    "default": 1.0,
                    "min": 0.0,
                    "max": 1.0,
                    "step": 0.05,
                    "display": "slider",
                    "tooltip": "Overall opacity of the entire bubble overlay including text and border (0.0 to 1.0)."
                }),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "apply_speech_bubble"
    CATEGORY = "image/postprocessing"

    def apply_speech_bubble(
        self,
        image,
        text: str,
        direction: str,
        max_chars_per_line: int,
        line_spacing: int,
        font_name: str,
        font_size: int,
        text_color: str,
        text_border_width: int,
        text_border_color: str,
        bubble_type: str,
        pos_x: float,
        pos_y: float,
        padding: int,
        thought_bump_size: float,
        seed: int,
        tail_direction: str,
        tail_length: float,
        bubble_color: str,
        bubble_border_width: int,
        bubble_border_color: str,
        tail_width: float = 1.0,
        char_spacing: int = 0,
        tail_target_x: float = 0.5,
        tail_target_y: float = 0.5,
        bubble_opacity: float = 1.0,
        opacity: float = 1.0,
    ):
        if torch is None:
            raise RuntimeError("PyTorchがインストールされていません。")

        # フォント読み込み
        font = FontManager.load_font(font_name, font_size)

        output_images = []
        batch_size = image.shape[0]

        for i in range(batch_size):
            # torch.Tensor [H, W, C] (0.0 - 1.0) -> PIL.Image RGBA
            img_np = 255.0 * image[i].cpu().numpy()
            img_np = np.clip(img_np, 0, 255).astype(np.uint8)
            base_pil = Image.fromarray(img_np).convert("RGBA")
            img_w, img_h = base_pil.size

            # 吹き出しレイヤー生成（バッチごとにシードを少しずらす）
            current_seed = (seed + i) & 0xffffffffffffffff
            bubble_layer = BubbleDrawer.render_bubble(
                image_size=(img_w, img_h),
                text=text,
                font=font,
                direction=direction,
                bubble_type=bubble_type,
                tail_direction=tail_direction,
                tail_length=tail_length,
                pos_ratio=(pos_x, pos_y),
                text_color=text_color,
                text_border_width=text_border_width,
                text_border_color=text_border_color,
                bubble_color=bubble_color,
                bubble_border_width=bubble_border_width,
                bubble_border_color=bubble_border_color,
                padding=padding,
                max_chars_per_line=max_chars_per_line,
                line_spacing=line_spacing,
                thought_bump_size=thought_bump_size,
                bubble_opacity=bubble_opacity,
                opacity=opacity,
                seed=current_seed,
                char_spacing=char_spacing,
                tail_target_ratio=(tail_target_x, tail_target_y),
                tail_width=tail_width,
            )

            # アルファ合成
            combined = Image.alpha_composite(base_pil, bubble_layer).convert("RGB")

            # PIL.Image -> torch.Tensor [H, W, C] (0.0 - 1.0)
            out_np = np.array(combined).astype(np.float32) / 255.0
            output_images.append(torch.from_numpy(out_np))

        result_tensor = torch.stack(output_images, dim=0)
        return (result_tensor,)
