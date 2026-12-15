import pytest

from model.Biome import Biome


def test_biome():
    t = Biome.T
    assert t.value == "Trees"
    assert t.name == "T"


def test_biome_names_are_single_letters():
    for biome in Biome:
        assert len(biome.name) == 1


def test_biome_lookup_by_value():
    assert Biome("Fountain") is Biome.F


def test_biome_unknown_value_raises():
    with pytest.raises(ValueError, match="Lava"):
        Biome("Lava")
