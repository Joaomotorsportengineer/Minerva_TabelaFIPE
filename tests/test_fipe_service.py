"""
Testes do FipeService (API FIPE Parallelum).
Alguns testes chamam a API real (marcas v1); para CI rápido.
"""
import pytest
from services.fipe_service import (
    TIPOS,
    FipeServiceError,
    get_referencias,
    get_marcas,
    get_modelos,
    get_anos,
    get_preco,
)


class TestFipeServiceTipos:
    """Validação de tipos e parâmetros."""

    def test_tipos_conhecidos(self):
        assert "carros" in TIPOS
        assert "motos" in TIPOS
        assert "caminhoes" in TIPOS

    def test_get_marcas_tipo_invalido_levanta(self):
        with pytest.raises(ValueError, match="tipo deve ser"):
            get_marcas("invalido")


class TestFipeServiceAPI:
    """Testes que chamam a API (v1 sem reference para maior estabilidade)."""

    def test_get_referencias_retorna_lista(self):
        refs = get_referencias()
        assert isinstance(refs, list)
        assert len(refs) >= 1
        assert "code" in refs[0] and "month" in refs[0]

    def test_get_marcas_carros_sem_reference(self):
        marcas = get_marcas("carros", reference=None)
        assert isinstance(marcas, list)
        assert len(marcas) >= 1
        assert "codigo" in marcas[0] and "nome" in marcas[0]

    def test_get_modelos_retorna_lista(self):
        marcas = get_marcas("carros", reference=None)
        assert len(marcas) >= 1
        id_marca = marcas[0]["codigo"]
        modelos = get_modelos("carros", id_marca, reference=None)
        assert isinstance(modelos, list)
        if modelos:
            assert "codigo" in modelos[0] and "nome" in modelos[0]

    def test_get_anos_e_get_preco_retornam_dados_validos(self):
        marcas = get_marcas("carros", reference=None)
        assert len(marcas) >= 1
        id_marca = marcas[0]["codigo"]
        modelos = get_modelos("carros", id_marca, reference=None)
        if not modelos:
            pytest.skip("Nenhum modelo para primeira marca")
        id_modelo = modelos[0]["codigo"]
        anos = get_anos("carros", id_marca, id_modelo, reference=None)
        if not anos:
            pytest.skip("Nenhum ano para primeiro modelo")
        id_ano = anos[0]["codigo"]
        resultado = get_preco("carros", id_marca, id_modelo, id_ano, reference=None)
        assert isinstance(resultado, dict)
        assert "Valor" in resultado or "Marca" in resultado
        assert resultado.get("Valor") or resultado.get("Marca")
