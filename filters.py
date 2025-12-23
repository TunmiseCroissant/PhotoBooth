from flask import Flask, render_template, Response, request, jsonify
import cv2, time, os
import numpy as np

def to_float(img):
    return img.astype(np.float32) / 255.0

def to_uint8(img):
    return (img * 255).clip(0, 255).astype(np.uint8)

def make_blend(frame, color):
    return np.full_like(frame, color, dtype=np.uint8)

def apply_opacity(base, blended, opacity):
    return base + opacity * (blended - base)


def tint(frame, color, opacity):
    base = to_float(frame)
    blend = to_float(make_blend(frame, color))

    blended = blend  # normal mode

    final = apply_opacity(base, blended, opacity)
    return to_uint8(final)

def multiply(frame, color, opacity):
    base = to_float(frame)
    blend = to_float(make_blend(frame, color))

    blended = base * blend

    final = apply_opacity(base, blended, opacity)
    return to_uint8(final)

def screen(frame, color, opacity):
    base = to_float(frame)
    blend = to_float(make_blend(frame, color))

    blended = 1 - (1 - base) * (1 - blend)

    final = apply_opacity(base, blended, opacity)
    return to_uint8(final)

def overlay(frame, color, opacity):
    base = to_float(frame)
    blend = to_float(make_blend(frame, color))

    blended = np.where(
        base < 0.5,
        2 * base * blend,
        1 - 2 * (1 - base) * (1 - blend)
    )

    final = apply_opacity(base, blended, opacity)
    return to_uint8(final)

def soft_light(frame, color, opacity):
    base = to_float(frame)
    blend = to_float(make_blend(frame, color))

    blended = (1 - 2 * blend) * base**2 + 2 * blend * base

    final = apply_opacity(base, blended, opacity)
    return to_uint8(final)

def hard_light(frame, color, opacity):
    base = to_float(frame)
    blend = to_float(make_blend(frame, color))

    blended = np.where(
        blend < 0.5,
        2 * base * blend,
        1 - 2 * (1 - base) * (1 - blend)
    )

    final = apply_opacity(base, blended, opacity)
    return to_uint8(final)

def color_burn(frame, color, opacity):
    base = to_float(frame)
    blend = to_float(make_blend(frame, color))

    blended = 1 - np.minimum(1, (1 - base) / (blend + 1e-6))

    final = apply_opacity(base, blended, opacity)
    return to_uint8(final)

def color_dodge(frame, color, opacity):
    base = to_float(frame)
    blend = to_float(make_blend(frame, color))

    blended = np.minimum(1, base / (1 - blend + 1e-6))

    final = apply_opacity(base, blended, opacity)
    return to_uint8(final)

def color_dodge(frame, color, opacity):
    base = to_float(frame)
    blend = to_float(make_blend(frame, color))

    blended = np.minimum(1, base / (1 - blend + 1e-6))

    final = apply_opacity(base, blended, opacity)
    return to_uint8(final)

def difference(frame, color, opacity):
    base = to_float(frame)
    blend = to_float(make_blend(frame, color))

    blended = np.abs(base - blend)

    final = apply_opacity(base, blended, opacity)
    return to_uint8(final)


def saturation(frame, color, opacity):
    base = to_float(frame)
    blend = to_float(make_blend(frame, color))

    base_hsv = cv2.cvtColor(to_uint8(base), cv2.COLOR_BGR2HSV)
    blend_hsv = cv2.cvtColor(to_uint8(blend), cv2.COLOR_BGR2HSV)

    base_hsv[..., 1] = blend_hsv[..., 1]

    blended = to_float(cv2.cvtColor(base_hsv, cv2.COLOR_HSV2BGR))
    final = apply_opacity(base, blended, opacity)

    return to_uint8(final)


def hue(frame, color, opacity):
    base = to_float(frame)
    blend = to_float(make_blend(frame, color))

    base_hsv = cv2.cvtColor(to_uint8(base), cv2.COLOR_BGR2HSV)
    blend_hsv = cv2.cvtColor(to_uint8(blend), cv2.COLOR_BGR2HSV)

    base_hsv[..., 0] = blend_hsv[..., 0]

    blended = to_float(cv2.cvtColor(base_hsv, cv2.COLOR_HSV2BGR))
    final = apply_opacity(base, blended, opacity)

    return to_uint8(final)

def luminosity(frame, color, opacity):
    base = to_float(frame)
    blend = to_float(make_blend(frame, color))

    base_hsv = cv2.cvtColor(to_uint8(base), cv2.COLOR_BGR2HSV)
    blend_hsv = cv2.cvtColor(to_uint8(blend), cv2.COLOR_BGR2HSV)

    base_hsv[..., 2] = blend_hsv[..., 2]

    blended = to_float(cv2.cvtColor(base_hsv, cv2.COLOR_HSV2BGR))
    final = apply_opacity(base, blended, opacity)

    return to_uint8(final)


def color(frame, color, opacity):
    base = to_float(frame)
    blend = to_float(make_blend(frame, color))

    base_hsv = cv2.cvtColor(to_uint8(base), cv2.COLOR_BGR2HSV)
    blend_hsv = cv2.cvtColor(to_uint8(blend), cv2.COLOR_BGR2HSV)

    base_hsv[..., 0:2] = blend_hsv[..., 0:2]

    blended = to_float(cv2.cvtColor(base_hsv, cv2.COLOR_HSV2BGR))
    final = apply_opacity(base, blended, opacity)

    return to_uint8(final)

def clear(frame, color, opacity):
    return frame

BLEND_MODES = {
    "clear": clear,
    "tint": tint,
    "multiply": multiply,
    "screen": screen,
    "overlay": overlay,
    "soft_light": soft_light,
    "hard_light": hard_light,
    "color_burn": color_burn,
    "color_dodge": color_dodge,
    "difference": difference,
    "hue": hue,
    "saturation": saturation,
    "color": color,
    "luminosity": luminosity,
}

