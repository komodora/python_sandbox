from dataclasses import FrozenInstanceError

import pytest
from event import Event, EventType
from event_store import EventStore
from inventory import Inventory
from item import Item
from projections import get_item_origins, get_most_collected_items

SWORD_FROM_CASTLE = Item(name="sword", rarity="rare", origin="castle")
SWORD_FROM_DUNGEON = Item(name="sword", rarity="rare", origin="dungeon")
POTION = Item(name="potion", rarity="common", origin="village")
BOW = Item(name="bow", rarity="uncommon", origin="forest")


@pytest.fixture
def store() -> EventStore[Item]:
    return EventStore[Item]()


@pytest.fixture
def inventory(store: EventStore[Item]) -> Inventory:
    return Inventory(store)


class Testイベントストア:
    def test_イベントは記録した順に取り出せる(self, store: EventStore[Item]) -> None:
        added = Event(EventType.ITEM_ADDED, POTION)
        removed = Event(EventType.ITEM_REMOVED, POTION)

        store.append(added)
        store.append(removed)

        assert store.get_all_events() == [added, removed]

    def test_取り出したリストを変更してもストアには影響しない(
        self, store: EventStore[Item]
    ) -> None:
        store.append(Event(EventType.ITEM_ADDED, POTION))

        store.get_all_events().clear()

        assert len(store.get_all_events()) == 1

    def test_イベントは変更できない(self) -> None:
        event = Event(EventType.ITEM_ADDED, POTION)

        with pytest.raises(FrozenInstanceError):
            event.data = BOW


class Test在庫:
    def test_追加したアイテムの数を数えられる(self, inventory: Inventory) -> None:
        inventory.add_item(SWORD_FROM_CASTLE)
        inventory.add_item(SWORD_FROM_DUNGEON)

        assert inventory.get_count("sword") == 2

    def test_在庫は状態ではなく追加と削除のイベントとして記録される(
        self, store: EventStore[Item], inventory: Inventory
    ) -> None:
        inventory.add_item(POTION)
        inventory.remove_item(POTION)

        assert [event.type for event in store.get_all_events()] == [
            EventType.ITEM_ADDED,
            EventType.ITEM_REMOVED,
        ]

    def test_在庫数はイベントを再生して計算される(self, inventory: Inventory) -> None:
        inventory.add_item(POTION)
        inventory.add_item(POTION)
        inventory.remove_item(POTION)

        assert inventory.get_count("potion") == 1

    def test_すべて削除したアイテムは在庫の一覧に出ない(
        self, inventory: Inventory
    ) -> None:
        inventory.add_item(POTION)
        inventory.add_item(BOW)
        inventory.remove_item(POTION)

        assert inventory.get_items() == [("bow", 1)]

    def test_持っていないアイテムを削除するとValueErrorになる(
        self, inventory: Inventory
    ) -> None:
        with pytest.raises(ValueError, match="potion not in inventory"):
            inventory.remove_item(POTION)

    def test_追加でも削除でもないイベントは在庫数に影響しない(
        self, store: EventStore[Item], inventory: Inventory
    ) -> None:
        inventory.add_item(POTION)
        # EventType に無い種類のイベントが記録された場合を再現する
        store.append(Event("item_inspected", POTION))

        assert inventory.get_count("potion") == 1

    def test_同じイベントストアから作った在庫は同じ状態になる(
        self, store: EventStore[Item], inventory: Inventory
    ) -> None:
        inventory.add_item(POTION)
        inventory.add_item(BOW)

        rebuilt = Inventory(store)

        assert rebuilt.get_items() == inventory.get_items()


class Test集計:
    def test_多く集めた順に並ぶ(self, store: EventStore[Item]) -> None:
        for item in [BOW, SWORD_FROM_CASTLE, SWORD_FROM_DUNGEON]:
            store.append(Event(EventType.ITEM_ADDED, item))

        assert get_most_collected_items(store.get_all_events()) == [
            ("sword", 2),
            ("bow", 1),
        ]

    def test_削除しても集めた数は減らない(self, store: EventStore[Item]) -> None:
        store.append(Event(EventType.ITEM_ADDED, POTION))
        store.append(Event(EventType.ITEM_REMOVED, POTION))

        assert get_most_collected_items(store.get_all_events()) == [("potion", 1)]

    def test_上位の件数を指定できる(self, store: EventStore[Item]) -> None:
        for item in [BOW, SWORD_FROM_CASTLE, SWORD_FROM_DUNGEON, POTION]:
            store.append(Event(EventType.ITEM_ADDED, item))

        assert get_most_collected_items(store.get_all_events(), top_n=1) == [
            ("sword", 2)
        ]

    def test_アイテムごとの入手場所をまとめられる(
        self, store: EventStore[Item]
    ) -> None:
        for item in [SWORD_FROM_CASTLE, SWORD_FROM_DUNGEON, BOW]:
            store.append(Event(EventType.ITEM_ADDED, item))

        assert get_item_origins(store.get_all_events()) == {
            "sword": {"castle", "dungeon"},
            "bow": {"forest"},
        }

    def test_削除しても入手場所は残る(self, store: EventStore[Item]) -> None:
        store.append(Event(EventType.ITEM_ADDED, BOW))
        store.append(Event(EventType.ITEM_REMOVED, BOW))

        assert get_item_origins(store.get_all_events()) == {"bow": {"forest"}}
