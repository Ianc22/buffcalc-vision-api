from paddleocr import PaddleOCR

# Trigger model download
PaddleOCR(
    use_angle_cls=True,
    lang='ch',
    det='ch',
    rec='ch',
    ocr_version='PP-OCRv2',
    use_gpu=False
)

# Run a dummy OCR call to force all models to load
# ocr.ocr('dummy.jpg', cls=True)
