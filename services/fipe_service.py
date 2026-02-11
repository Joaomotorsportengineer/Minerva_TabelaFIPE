"""
Cliente da API FIPE (Parallelum).
- v1: https://parallelum.com.br/fipe/api/v1 (sem mês de referência)
- v2: https://fipe.parallelum.com.br/api/v2 (com parâmetro reference = mês/ano)
Documentação: https://deividfortuna.github.io/fipe/v2/
"""
import requests
from typing import Optional

BASE_URL_V1 = "https://parallelum.com.br/fipe/api/v1"
BASE_URL_V2 = "https://fipe.parallelum.com.br/api/v2"

TIPOS = ("carros", "motos", "caminhoes")
# Mapeamento para a API v2 (vehicleType)
TIPOS_V2 = {"carros": "cars", "motos": "motorcycles", "caminhoes": "trucks"}


class FipeServiceError(Exception):
    """Erro na comunicação com a API FIPE."""
    pass


def _get(url: str, params: Optional[dict] = None) -> dict | list:
    """Faz GET e retorna JSON. Levanta FipeServiceError em falha."""
    try:
        r = requests.get(url, params=params, timeout=15)
        r.raise_for_status()
        return r.json()
    except requests.RequestException as e:
        raise FipeServiceError(f"Erro ao consultar API FIPE: {e}") from e


# ---------- API v2 (com mês/ano de referência) ----------

def get_referencias() -> list[dict]:
    """
    Lista as referências (meses) disponíveis na Tabela FIPE (API v2).
    Retorna lista de {"code": "308", "month": "abril de 2024"}.
    """
    data = _get(f"{BASE_URL_V2}/references")
    return data if isinstance(data, list) else []


def get_marcas(tipo: str = "carros", reference: Optional[str] = None) -> list[dict]:
    """
    Lista marcas. tipo: carros, motos ou caminhoes.
    Se reference (código da referência v2) for informado, usa API v2 e o valor varia por mês/ano.
    """
    if tipo not in TIPOS:
        raise ValueError(f"tipo deve ser um de: {TIPOS}")
    if reference is not None:
        vehicle_type = TIPOS_V2[tipo]
        ref_int = int(reference) if isinstance(reference, str) else reference
        data = _get(f"{BASE_URL_V2}/{vehicle_type}/brands", params={"reference": ref_int})
        if isinstance(data, list):
            return [{"codigo": str(item["code"]), "nome": item["name"]} for item in data]
        return []
    data = _get(f"{BASE_URL_V1}/{tipo}/marcas")
    return data if isinstance(data, list) else []


def get_modelos(
    tipo: str, id_marca: int | str, reference: Optional[str] = None
) -> list[dict]:
    """Lista modelos de uma marca. Retorna lista de {codigo, nome}."""
    if reference is not None:
        vehicle_type = TIPOS_V2[tipo]
        ref_int = int(reference) if isinstance(reference, str) else reference
        data = _get(
            f"{BASE_URL_V2}/{vehicle_type}/brands/{id_marca}/models",
            params={"reference": ref_int},
        )
        if isinstance(data, list):
            return [{"codigo": str(item["code"]), "nome": item["name"]} for item in data]
        return []
    data = _get(f"{BASE_URL_V1}/{tipo}/marcas/{id_marca}/modelos")
    if isinstance(data, dict) and "modelos" in data:
        return data["modelos"]
    return data if isinstance(data, list) else []


def get_anos(
    tipo: str,
    id_marca: int | str,
    id_modelo: int | str,
    reference: Optional[str] = None,
) -> list[dict]:
    """Lista anos disponíveis para um modelo. Retorna lista de {codigo, nome}."""
    if reference is not None:
        vehicle_type = TIPOS_V2[tipo]
        ref_int = int(reference) if isinstance(reference, str) else reference
        data = _get(
            f"{BASE_URL_V2}/{vehicle_type}/brands/{id_marca}/models/{id_modelo}/years",
            params={"reference": ref_int},
        )
        if isinstance(data, list):
            return [{"codigo": str(item["code"]), "nome": item["name"]} for item in data]
        return []
    data = _get(f"{BASE_URL_V1}/{tipo}/marcas/{id_marca}/modelos/{id_modelo}/anos")
    return data if isinstance(data, list) else []


def get_preco(
    tipo: str,
    id_marca: int | str,
    id_modelo: int | str,
    id_ano: str,
    reference: Optional[str] = None,
) -> dict:
    """
    Retorna dados e preço do veículo na Tabela FIPE.
    id_ano no formato retornado pela API (ex: '2014-3', '2020-1').
    Se reference for informado, usa API v2 e o valor corresponde ao mês/ano da referência.
    """
    if reference is not None:
        vehicle_type = TIPOS_V2[tipo]
        ref_int = int(reference) if isinstance(reference, str) else reference
        data = _get(
            f"{BASE_URL_V2}/{vehicle_type}/brands/{id_marca}/models/{id_modelo}/years/{id_ano}",
            params={"reference": ref_int},
        )
        if not isinstance(data, dict):
            raise FipeServiceError("Resposta inesperada da API FIPE")
        # Normalizar para o formato esperado pelo app (Valor, Marca, Modelo, etc.)
        return {
            "Valor": data.get("price", "—"),
            "Marca": data.get("brand", ""),
            "Modelo": data.get("model", ""),
            "AnoModelo": data.get("modelYear", ""),
            "Combustivel": data.get("fuel", ""),
            "CodigoFipe": data.get("codeFipe", ""),
            "MesReferencia": data.get("referenceMonth", ""),
            "priceHistory": data.get("priceHistory", []),
            **data,
        }
    data = _get(
        f"{BASE_URL_V1}/{tipo}/marcas/{id_marca}/modelos/{id_modelo}/anos/{id_ano}"
    )
    if not isinstance(data, dict):
        raise FipeServiceError("Resposta inesperada da API FIPE")
    return data
