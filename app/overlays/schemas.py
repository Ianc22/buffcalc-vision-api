from pydantic import BaseModel
from typing import Dict, Any, List, Optional

class OverlayListItem(BaseModel):
    name: str
    description: str
    required_params: List[str]
    optional_params: List[str]

class OverlayListResponse(BaseModel):
    success: bool
    overlays: List[OverlayListItem]

class OverlayPreviewResponse(BaseModel):
    success: bool
    overlay_name: str
    image_base64: str

class OverlayDocsItem(BaseModel):
    name: str
    description: str
    required_params: List[str]
    optional_params: List[str]
    python_signature: str
    example_metadata: Dict[str, Any]
    example_curl: str

class OverlayDocsResponse(BaseModel):
    success: bool
    overlays: List[OverlayDocsItem]
