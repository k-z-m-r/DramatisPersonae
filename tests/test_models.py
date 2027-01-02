"""Tests for the models for series, books and characters."""

import pytest
from sqlmodel import Session, select

from dramatispersonae.models import (
    Book,
    BookNew,
    Character,
    CharacterBook,
    CharacterNew,
    Series,
    SeriesNew,
)
from tests.constants import DUNE, HERBERT


@pytest.mark.usefixtures("series")
def test_create_and_load(session: Session) -> None:
    """Items are saved, and come back from the oldest to the newest."""
    SeriesNew(name="Arrakis").create(session)

    assert [each.name for each in Series.load(session)] == [DUNE, "Arrakis"]


def test_create_book(session: Session, series: Series) -> None:
    """A book is saved with its series, and can change or leave it."""
    new = BookNew(name=DUNE, author=HERBERT, series=series.id, placement=1)
    book = new.create(session)
    session.commit()
    assert book.label == "Dune (Dune #1)"

    # With the same id, this changes the book instead of adding one.
    BookNew(id=book.id, name="Dune Messiah", author=HERBERT).create(session)
    session.commit()

    assert Book.load(session) == [book]
    assert book.label == "Dune Messiah"
    assert book.series is None


def test_create_character(session: Session, book: Book) -> None:
    """A character is saved with links to their books, which can go again."""
    character = CharacterNew(name="Paul", books=[book.id]).create(session)
    session.commit()
    assert character.books == [book]

    # With the same id, this changes the character instead of adding one.
    CharacterNew(id=character.id, name="Paul").create(session)
    session.commit()

    assert Character.load(session) == [character]
    assert character.books == []
    assert Book.load(session) == [book]


def test_delete(session: Session, series: Series) -> None:
    """A deleted item is gone."""
    series.delete(session)

    assert Series.load(session) == []


def test_describe(session: Session) -> None:
    """Other items are replaced by labels, in the order of the labels."""
    dune = Book(name=DUNE, author=HERBERT, series=Series(name=DUNE), placement=1)
    other = Book(name="Sandworms", author=HERBERT)
    character = Character(name="Paul", books=[dune, other])
    session.add(character)

    labels = Character.load_labels(session)
    assert character.describe(labels)["books"] == "Sandworms, Dune (Dune #1)"

    labels = Book.load_labels(session)
    assert [each.describe(labels)["series"] for each in (dune, other)] == [DUNE, ""]


def test_delete_series(session: Session, series: Series, book: Book) -> None:
    """Books outlive their series, but not their place in it."""
    series.delete(session)
    session.commit()

    assert Book.load(session) == [book]
    assert book.series is None
    assert book.placement is None


@pytest.mark.parametrize(
    ("series", "placement", "label"),
    [
        (None, None, "Dune"),
        (Series(name="Saga"), None, "Dune (Saga)"),
        (Series(name="Saga"), 1.5, "Dune (Saga #1.5)"),
    ],
)
def test_label(series: Series | None, placement: float | None, label: str) -> None:
    """A book's label has as much of its series as there is."""
    book = Book(name=DUNE, author=HERBERT, series=series, placement=placement)
    assert book.label == label


def test_load_labels(session: Session, series: Series) -> None:
    """Series go by name, and books by series and placement, with loose ones first."""
    other = Series(name="Arrakis")
    for name, its_series, placement in (
        ("Children of Dune", series, 3),
        ("Dune", series, 1),
        ("Sandworms", other, 3),
        ("Soul Catcher", None, None),
    ):
        book = Book(name=name, author=HERBERT, series=its_series, placement=placement)
        session.add(book)

    all_series = Book.load_labels(session)["series"]
    books = Character.load_labels(session)["books"]

    assert [*all_series.values()] == ["Arrakis", DUNE]
    assert [*books.values()] == [
        "Soul Catcher",
        "Sandworms (Arrakis #3)",
        "Dune (Dune #1)",
        "Children of Dune (Dune #3)",
    ]


def test_load_labels_none(session: Session) -> None:
    """A series doesn't refer to other items, so it has no labels to load."""
    assert Series.load_labels(session) == {}


def test_relationships(series: Series, book: Book, character: Character) -> None:
    """A character can be reached from the series, through its books."""
    assert series.books == [book]
    assert book.characters == [character]


@pytest.mark.usefixtures("character")
@pytest.mark.parametrize(("model", "other"), [(Book, Character), (Character, Book)])
def test_delete_linked(
    session: Session,
    model: type[Book | Character],
    other: type[Book | Character],
) -> None:
    """Books and characters outlive each other, and the links between them go."""
    (item,) = model.load(session)
    item.delete(session)
    session.commit()

    assert len(other.load(session)) == 1
    assert session.exec(select(CharacterBook)).all() == []
