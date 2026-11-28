import pytest
import db


@pytest.fixture
def temp_db(monkeypatch, tmp_path):
    """每个测试用一个独立的临时数据库"""
    path = str(tmp_path / "test.db")
    monkeypatch.setattr(db, "DB", path)
    db.init_db()
    return path


def test_empty_db_returns_empty_list(temp_db):
    assert db.load_messages(10) == []


def test_save_and_load(temp_db):
    db.save_message("user", "你好")
    db.save_message("assistant", "你好呀")

    rows = db.load_messages(10)

    assert len(rows) == 2
    assert rows[0] == ("user", "你好")
    assert rows[1] == ("assistant", "你好呀")


def test_load_respects_limit(temp_db):
    for i in range(5):
        db.save_message("user", f"消息{i}")

    rows = db.load_messages(3)

    assert len(rows) == 3
    # 取最近 3 条，并且是正序（最早的在前）
    assert rows[0] == ("user", "消息2")
    assert rows[2] == ("user", "消息4")


def test_clear_messages(temp_db):
    db.save_message("user", "会被删掉")
    db.clear_messages()

    assert db.load_messages(10) == []