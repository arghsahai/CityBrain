"""Nested audit/retention writes must not commit an enclosing mission decision."""
import pytest
from citybrain.live.store import Store


@pytest.mark.parametrize('operation',['put','delete','prune'])
def test_store_write_preserves_outer_rollback(tmp_path,operation):
    store=Store(str(tmp_path/'state.sqlite'))
    try:
        store.put('audit','original',dict(id='original'),0)
        store.db.execute('BEGIN IMMEDIATE')
        if operation=='put':store.put('audit','nested',dict(id='nested'),1)
        elif operation=='delete':store.delete('audit','original')
        else:store.prune(100000)
        assert store.db.in_transaction, 'Nested write committed the enclosing decision'
        store.db.rollback()
        assert store.get('audit','original')==dict(id='original')
        assert store.get('audit','nested') is None
    finally:store.close()


def test_standalone_store_writes_commit_for_other_connections(tmp_path):
    path=str(tmp_path/'state.sqlite');first=Store(path);second=Store(path)
    try:
        first.put('audit','item',dict(id='item'),0)
        assert second.get('audit','item')==dict(id='item')
        first.delete('audit','item');assert second.get('audit','item') is None
        first.put('audit','item',dict(id='item'),0)
        first.prune(100000);assert second.rows('audit')==[]
        assert not first.db.in_transaction
    finally:second.close();first.close()
