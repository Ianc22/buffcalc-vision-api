def test_imports():
    from visions.pipeline import VisionPipeline
    vp = VisionPipeline()
    assert vp is not None
