from __future__ import annotations

from dataclasses import dataclass

from app.models.financial_classification import ClassificationType, ClassifiedByType

OPEX_CATEGORIES = {"manutenção/suporte", "manutencao/suporte", "suporte técnico"}
CAPEX_CATEGORIES = {
    "instalação de ativo/nova rede",
    "instalacao de ativo/nova rede",
    "ativação de rede",
    "ativacao de rede",
    "implantação de infraestrutura",
    "implantacao de infraestrutura",
}


@dataclass(frozen=True)
class ClassificationResult:
    classification: ClassificationType
    classified_by: ClassifiedByType


def classify(category: str) -> ClassificationResult:
    normalized = category.strip().lower()

    if normalized in OPEX_CATEGORIES:
        return ClassificationResult(
            classification=ClassificationType.OPEX,
            classified_by=ClassifiedByType.RULE,
        )

    if normalized in CAPEX_CATEGORIES:
        return ClassificationResult(
            classification=ClassificationType.CAPEX,
            classified_by=ClassifiedByType.RULE,
        )

    return ClassificationResult(
        classification=ClassificationType.OPEX,
        classified_by=ClassifiedByType.LLM,
    )
