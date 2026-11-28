import json
import pytest

from rooms_catalog.catalog import Catalog, CatalogView
from rooms_catalog.errors import (
    BrokenFileError,
    CatalogError,
    DuplicateIDError,
    InvalidEntityError,
    NotFoundObjectError,
    NotSupportedFormatError,
)
from rooms_catalog.models import Entity
from rooms_catalog.storage import Storage


def make_room(
    room_id: str = "A-101",
    name: str = "Большая лекционная",
    cat: str = "лекционная",
    date: int = 2020,
    capacity: int = 120,
    building: str = "Главный корпус",
    has_projector: bool = True,
) -> Entity:
    return Entity(
        room_id=room_id,
        name=name,
        cat=cat,
        date=date,
        capacity=capacity,
        building=building,
        has_projector=has_projector,
    )


def test_valid_and_invalid_entity():
    room = make_room()
    assert room.room_id == "A-101"

    for bad_kwargs in [
        {"room_id": ""},
        {"name": ""},
        {"cat": ""},
        {"capacity": 0},
        {"date": -1},
        {"building": ""},
    ]:
        with pytest.raises((InvalidEntityError, CatalogError, ValueError)):
            make_room(**bad_kwargs)


def test_add_get_remove():
    catalog = Catalog()
    r1 = make_room("A-101", "Лекционная 1")
    catalog.add(r1)

    assert len(catalog) == 1
    assert "A-101" in catalog
    assert catalog.get("A-101") == r1

    catalog.remove("A-101")
    assert len(catalog) == 0
    assert "A-101" not in catalog

    with pytest.raises(NotFoundObjectError):
        catalog.remove("A-101")


def test_duplicate_id():
    catalog = Catalog()
    catalog.add(make_room("A-101", "Первая"))

    with pytest.raises(DuplicateIDError):
        catalog.add(make_room("A-101", "Вторая"))

    assert len(catalog) == 1


def test_find_by_category_and_name():
    catalog = Catalog()
    r1 = make_room("A-101", "Физическая лекционная", cat="лекционная")
    r2 = make_room("A-102", "Семинар", cat="семинарская")
    r3 = make_room("A-103", "Большая ЛЕКЦИЯ", cat="лекционная")
    for r in (r1, r2, r3):
        catalog.add(r)

    by_cat = catalog.find_by_category("лекционная")
    assert [r.room_id for r in by_cat] == ["A-101", "A-103"]
    by_cat.clear()
    assert len(catalog.find_by_category("лекционная")) == 2

    by_name = catalog.find_by_name("лекц")
    assert [r.room_id for r in by_name] == ["A-101", "A-103"]
    by_name.clear()
    assert len(catalog.find_by_name("лекц")) == 2


def test_iteration_order():
    catalog = Catalog()
    ids = ["C-303", "A-101", "B-202"]
    for room_id in ids:
        catalog.add(make_room(room_id=room_id, name=f"Room {room_id}"))

    assert [item.room_id for item in catalog] == ids


def test_catalog_view_and_migration_v1_to_v2(tmp_path):
    catalog = Catalog()
    catalog.add(make_room("A-101", "Лекционная"))

    view = catalog.as_view()
    assert isinstance(view, CatalogView)
    assert len(view) == 1
    assert view.get("A-101").name == "Лекционная"
    with pytest.raises(AttributeError):
        view.add(make_room("A-102"))  # type: ignore[attr-defined]

    v1_file = tmp_path / "v1.json"
    v1_file.write_text(
        json.dumps(
            {
                "format_version": 1,
                "rooms": [
                    {
                        "room_id": "B-101",
                        "name": "Старая",
                        "cat": "лекционная",
                        "date": 2015,
                        "capacity": 50,
                        "building": "Главный",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    loaded = Storage(v1_file, format_version=2).load()
    assert loaded.get("B-101").has_projector is False


def test_json_round_trip_and_errors(tmp_path):
    file_path = tmp_path / "rooms.json"
    storage = Storage(file_path, format_version=2)

    catalog = Catalog()
    catalog.add(make_room("A-101", "Лекционная"))
    storage.save(catalog)

    loaded = storage.load()
    assert len(loaded) == 1
    assert loaded.get("A-101") == catalog.get("A-101")

    file_path.write_text("{broken json", encoding="utf-8")
    with pytest.raises(BrokenFileError):
        storage.load()

    file_path.write_text(json.dumps({"format_version": 99, "rooms": []}), encoding="utf-8")
    with pytest.raises(NotSupportedFormatError):
        storage.load()


def test_no_partial_mutation_on_error(tmp_path):
    existing = Catalog()
    original = make_room("A-101", "Исходная")
    existing.add(original)

    bad_file = tmp_path / "bad.json"
    bad_file.write_text(
        json.dumps(
            {
                "format_version": 2,
                "rooms": [
                    {
                        "room_id": "B-202",
                        "name": "Валидная",
                        "cat": "семинарская",
                        "date": 2021,
                        "capacity": 30,
                        "building": "Корпус 2",
                        "has_projector": True,
                    },
                    {
                        "room_id": "",
                        "name": "Битая",
                        "cat": "семинарская",
                        "date": 2021,
                        "capacity": 30,
                        "building": "Корпус 2",
                        "has_projector": False,
                    },
                ],
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(Exception):
        loaded = Storage(bad_file, format_version=2).load()
        for item in loaded:
            existing.add(item)

    assert len(existing) == 1
    assert existing.get("A-101") == original