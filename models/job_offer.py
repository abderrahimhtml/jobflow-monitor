from pydantic import BaseModel, field_validator, model_validator
from datetime import datetime
from typing import Optional


class JobOffer(BaseModel):
    id: str
    title: str
    company: Optional[str] = "Unknown"
    location: str
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    description: Optional[str] = ""
    created: datetime
    redirect_url: str

    @field_validator("title")
    @classmethod
    def title_no_vacio(cls, v):
        if not v or not v.strip():
            raise ValueError("El título no puede estar vacío")
        return v.strip()

    @field_validator("salary_min", "salary_max", mode="before")
    @classmethod
    def salario_no_negativo(cls, v):
        if v is not None and float(v) < 0:
            raise ValueError("El salario no puede ser negativo")
        return v

    @field_validator("created", mode="before")
    @classmethod
    def fecha_valida(cls, v):
        if isinstance(v, str):
            v = datetime.fromisoformat(v.replace("Z", "+00:00"))
        if v.year < 2010:
            raise ValueError(f"Fecha sospechosa: {v.year}")
        return v

    @model_validator(mode="after")
    def salario_coherente(self):
        if self.salary_min and self.salary_max:
            if self.salary_min > self.salary_max:
                raise ValueError("salary_min no puede ser mayor que salary_max")
        return self