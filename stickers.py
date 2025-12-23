import cv2
import numpy as np

import numpy as np


def backUp(frame, sticker, x, y):
    if sticker is None:
        return frame

    sh, sw = sticker.shape[:2]
    h, w = frame.shape[:2]

    if x + sw > w or y + sh > h:
        return frame

    roi = frame[y:y+sh, x:x+sw].astype(float)

    sticker_bgr = sticker[:, :, :3].astype(float)
    alpha = sticker[:, :, 3].astype(float) / 255.0
    alpha = alpha[:, :, None]  # make it (H, W, 1)

    blended = roi * (1 - alpha) + sticker_bgr * alpha

    frame[y:y+sh, x:x+sw] = blended.astype(np.uint8)
    return frame

def overlay_sticker(frame, sticker, x, y):
    fh, fw = frame.shape[:2]
    sh, sw = sticker.shape[:2]

    if x >= fw or y >= fh or x + sw <= 0 or y + sh <= 0:
        return frame

    x1 = max(x, 0)
    y1 = max(y, 0)
    x2 = min(x + sw, fw)
    y2 = min(y + sh, fh)

    sx1 = x1 - x
    sy1 = y1 - y
    sx2 = sx1 + (x2 - x1)
    sy2 = sy1 + (y2 - y1)

    sticker_crop = sticker[sy1:sy2, sx1:sx2]

    if sticker_crop.shape[2] == 4:
        alpha = sticker_crop[:, :, 3:4] / 255.0
        sticker_rgb = sticker_crop[:, :, :3]
    else:
        alpha = np.ones((*sticker_crop.shape[:2], 1))
        sticker_rgb = sticker_crop

    roi = frame[y1:y2, x1:x2]

    frame[y1:y2, x1:x2] = (
        roi * (1 - alpha) + sticker_rgb * alpha
    ).astype(np.uint8)

    return frame

