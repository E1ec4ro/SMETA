# prod/api_backend_source/services/smeta_service.py
from __future__ import annotations
import json
import os
from typing import Any, Dict, List, Optional
from fastapi import HTTPException
from dto.smeta_dto import SmetaAnalyzeCommand, SmetaAnalyzeResponse
from ai.ai_engine import get_ai_provider

class SmetaApplicationService:
    """Сервисный слой, куда вынесена бизнес-логика анализа чертежей и расчетов"""

    def __init__(self):
        self.ai_provider = get_ai_provider()

    async def process_and_calculate_smeta(self, command: SmetaAnalyzeCommand) -> SmetaAnalyzeResponse:
        if not command.main_file or not command.main_file.filename:
            raise HTTPException(status_code=400, detail="Имя основного файла чертежа не указано")

        os.makedirs("storage", exist_ok=True)
        file_bytes = await command.main_file.read()
        storage_path = os.path.join("storage", command.main_file.filename)
        with open(storage_path, "wb") as f:
            f.write(file_bytes)

        assembly_data = []
        for part_file in command.assembly_parts:
            part_bytes = await part_file.read()
            assembly_data.append({"filename": part_file.filename, "size": len(part_bytes)})

        ai_result = self.ai_provider.analyze_drawing(prompt="Анализ чертежа и сметы")

        return SmetaAnalyzeResponse(
            ok=True,
            filename=command.main_file.filename,
            result=ai_result,
            assembly_parts_count=len(assembly_data)
        )

def get_smeta_service() -> SmetaApplicationService:
    return SmetaApplicationService()
