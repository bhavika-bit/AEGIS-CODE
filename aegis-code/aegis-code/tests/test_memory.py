from app.memory import terms

def test_terms_extract_identifiers():
    words = terms("SQLAlchemy database migration")
    assert "sqlalchemy" in words
    assert "migration" in words
