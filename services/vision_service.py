# visions/vision_service.py

from app.dependencies.engines import pipeline  # VisionPipeline instance


def analyze_image(img, debug: bool = False, returnRaw: bool = False):
    """
    Legacy wrapper for the old /ocr endpoint.
    Uses the new VisionPipeline under the hood.
    """

    # Run the modern pipeline
    result = pipeline.process(img)

    # # Add raw OCR if requested
    # if returnRaw and "raw" not in result:
    #     try:
    #         raw = pipeline.ocr_engine.run(img)
    #         result["raw"] = raw
    #     except Exception as e:
    #         result["raw"] = {
    #             "error": f"raw_ocr_failed: {e}"
    #         }

    # Add debug flag
    if debug:
        result.setdefault("debug", {})["flag"] = True


    return result
