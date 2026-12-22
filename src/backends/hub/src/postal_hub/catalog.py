from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Perspective(StrEnum):
    operations = "operations"
    service = "service"


class Demo(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^uc-[0-9]{3}$")
    titleKey: str = Field(min_length=1)
    route: str = Field(pattern=r"^/[a-z0-9-]+(?:/[a-z0-9-]+)*$")
    perspectives: list[Perspective] = Field(min_length=1)


class Catalog(BaseModel):
    model_config = ConfigDict(extra="forbid")

    demos: list[Demo]

    @model_validator(mode="after")
    def unique_entries(self) -> Self:
        if len({demo.id for demo in self.demos}) != len(self.demos):
            raise ValueError("Duplicate demo ID")
        if len({demo.route for demo in self.demos}) != len(self.demos):
            raise ValueError("Duplicate demo route")
        return self
