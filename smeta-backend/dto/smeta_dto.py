from __future__ import annotations
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from fastapi import UploadFile

class SmetaAnalyzeCommand(BaseModel):
    client_ip: str = Field(default="unknown")
    main_file: UploadFile
    tech_card: Optional[UploadFile] = None
    enterprise_settings: Optional[str] = None
    user_clarifications: Optional[str] = None
    cad_context: Optional[str] = None
    economics_params: Optional[str] = None
    tech_process: Optional[str] = None
    assembly_parts: List[UploadFile] = Field(default_factory=list)
    assembly_spec: Optional[UploadFile] = None

    class Config:
        arbitrary_types_allowed = True

class SmetaAnalyzeResponse(BaseModel):
    ok: bool = True
    filename: str
    result: Dict[str, Any] = Field(default_factory=dict)
    assembly_parts_count: int = 0
