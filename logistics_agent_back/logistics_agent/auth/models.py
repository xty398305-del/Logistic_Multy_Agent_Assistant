"""Authenticated user contracts."""

from pydantic import BaseModel, Field


class CurrentUser(BaseModel):
    user_id: str
    tenant_id: str
    roles: list[str] = Field(default_factory=list)
    permissions: list[str] = Field(default_factory=list)

    def has_permissions(self, required: set[str]) -> bool:
        return "*" in self.permissions or required.issubset(set(self.permissions))
