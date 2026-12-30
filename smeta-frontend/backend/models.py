from typing import Literal

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    login: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=1, max_length=200)


class RegisterRequest(BaseModel):
    login: str = Field(min_length=2, max_length=80)
    password: str = Field(min_length=6, max_length=200)
    display_name: str = Field(default="", max_length=200)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict
    quota: dict
    dashboard: dict


class UserContext(BaseModel):
    user_id: int
    company_id: int
    company: str
    login: str
    display_name: str
    daily_limit_override: int | None = None
    is_admin: bool = False


class QuotaResponse(BaseModel):
    daily_limit: int
    used_today: int
    remaining_today: int
    reset_at: str


class AnalyzeResponse(BaseModel):
    result_id: str
    filename: str
    status: str
    message: str
    quota: QuotaResponse
    result: dict


class ErpImportScope(BaseModel):
    nomenclature: bool = True
    stock: bool = False
    orders: bool = False

    class Config:
        extra = "ignore"


class ErpSettingsPayload(BaseModel):
    """Сохраняемые настройки (секреты внутри — только в зашифрованном виде)."""

    integration_type: Literal["rest_api", "odata"] = "rest_api"
    base_url: str = Field(default="", max_length=2048)
    tenant: str = Field(default="", max_length=512)
    service_login: str = Field(default="", max_length=512)
    api_key: str = Field(default="", max_length=4096)
    import_scope: ErpImportScope = Field(default_factory=ErpImportScope)
    period_from: str = Field(default="", max_length=32)
    period_to: str = Field(default="", max_length=32)
    last_test_ok: bool | None = None
    last_test_at: str | None = None
    last_test_message: str = ""
    last_import_job_id: str | None = None
    last_import_status: str | None = None
    last_import_finished_at: str | None = None
    last_import_rows: int | None = None

    class Config:
        extra = "ignore"


class ErpSettingsPut(BaseModel):
    integration_type: Literal["rest_api", "odata"] = "rest_api"
    base_url: str = Field(..., min_length=8, max_length=2048)
    tenant: str = Field(default="", max_length=512)
    service_login: str = Field(default="", max_length=512)
    api_key: str = Field(default="", max_length=4096)
    import_scope: ErpImportScope = Field(default_factory=ErpImportScope)
    period_from: str = Field(default="", max_length=32)
    period_to: str = Field(default="", max_length=32)


class ErpTestBody(BaseModel):
    integration_type: Literal["rest_api", "odata"] | None = None
    base_url: str | None = Field(default=None, max_length=2048)
    tenant: str | None = Field(default=None, max_length=512)
    service_login: str | None = Field(default=None, max_length=512)
    api_key: str | None = Field(default=None, max_length=4096)


class ErpImportBody(BaseModel):
    idempotency_key: str = Field(default="", max_length=128)
