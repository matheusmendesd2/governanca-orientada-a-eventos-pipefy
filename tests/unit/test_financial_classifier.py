from __future__ import annotations

from app.domain.financial_classifier import classify
from app.models.financial_classification import ClassificationType, ClassifiedByType


def test_opex_manutencao_suporte() -> None:
    result = classify("Manutenção/Suporte")
    assert result.classification == ClassificationType.OPEX
    assert result.classified_by == ClassifiedByType.RULE


def test_opex_suporte_tecnico() -> None:
    result = classify("Suporte Técnico")
    assert result.classification == ClassificationType.OPEX
    assert result.classified_by == ClassifiedByType.RULE


def test_capex_instalacao_ativo() -> None:
    result = classify("Instalação de Ativo/Nova Rede")
    assert result.classification == ClassificationType.CAPEX
    assert result.classified_by == ClassifiedByType.RULE


def test_capex_implantacao_infra() -> None:
    result = classify("Implantação de Infraestrutura")
    assert result.classification == ClassificationType.CAPEX
    assert result.classified_by == ClassifiedByType.RULE


def test_case_insensitive() -> None:
    result = classify("MANUTENÇÃO/SUPORTE")
    assert result.classification == ClassificationType.OPEX


def test_unknown_category_falls_back_to_llm() -> None:
    result = classify("Consultoria Especializada")
    assert result.classified_by == ClassifiedByType.LLM
