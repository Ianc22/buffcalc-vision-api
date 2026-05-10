# visions_geom/classifier/comparison_subtype_utils.py

from PIL import Image
import cv2
import numpy as np


def sample_img_brightness(seg: Image.Image):
    arr = np.array(seg.convert("L"))
    return arr.mean()

def suppress_white_pixels(seg: Image.Image):
    arr = np.array(seg.convert("RGB"))
    hsv = cv2.cvtColor(arr, cv2.COLOR_RGB2HSV)

    # White-ish = low saturation + high value
    white_mask = (hsv[...,1] < 40) & (hsv[...,2] > 180)

    if white_mask.any():
        from scipy.ndimage import median_filter
        med = median_filter(arr, size=(3,3,1))
        arr[white_mask] = med[white_mask]

    return Image.fromarray(arr)


def boost_yellow_pixels(seg: Image.Image):
    arr = np.array(seg.convert("RGB"))
    hsv = cv2.cvtColor(arr, cv2.COLOR_RGB2HSV)

    # Yellow-ish hue range (20–60 degrees)
    yellow_mask = (
        (hsv[...,0] >= 20) &
        (hsv[...,0] <= 60) &
        (hsv[...,1] > 80)
    )

    if yellow_mask.any():
        arr[yellow_mask] = np.clip(arr[yellow_mask] + 40, 0, 255)

    return Image.fromarray(arr)

# def boost_yellow_pixels(seg):
#     arr = np.array(seg.convert("RGB"))

#     # Mask yellow-ish pixels (selected tab text)
#     yellow_mask = (
#         (arr[...,0] > 200) &
#         (arr[...,1] > 200) &
#         (arr[...,2] < 150)
#     )

#     # Boost brightness of yellow pixels
#     if yellow_mask.any():
#         # Increase R and G channels, clamp to 255
#         arr[yellow_mask, 0] = np.minimum(arr[yellow_mask, 0] + 40, 255)
#         arr[yellow_mask, 1] = np.minimum(arr[yellow_mask, 1] + 40, 255)

#     return Image.fromarray(arr)


# def suppress_white_pixels(seg):
#     arr = np.array(seg.convert("RGB"))

#     # Mask white-ish pixels (unselected tab text + background bleed)
#     white_mask = (
#         (arr[...,0] > 240) &
#         (arr[...,1] > 240) &
#         (arr[...,2] > 240)
#     )

#     if white_mask.any():
#         # Replace white pixels with local median color
#         from scipy.ndimage import median_filter
#         med = median_filter(arr, size=(3,3,1))
#         arr[white_mask] = med[white_mask]

#     return Image.fromarray(arr)

def save_brightness_heatmap(brightness, save_path, width=400, height=40):
    if not brightness:
        return

    arr = np.array(brightness, dtype=float)
    arr = arr / arr.max()

    heat = np.zeros((height, width, 3), dtype=np.uint8)

    seg_w = width // len(arr)

    for i, v in enumerate(arr):
        r = int(v * 255)
        b = int((1 - v) * 255)
        color = (r, 0, b)

        x0 = i * seg_w
        x1 = (i + 1) * seg_w
        heat[:, x0:x1] = color

    Image.fromarray(heat).save(save_path)
