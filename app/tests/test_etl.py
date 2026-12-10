from app import etl


# проверяем, что resolve_source правильно находит файл
def test_resolve_source_uses_upload_or_sample(tmp_path, monkeypatch):
    uploads = tmp_path / "uploads" # создаем путь к папке uploads внутри временной папки tmp_path
    uploads.mkdir() # физически создает эту папку на диске

    uploaded_file = uploads / "sources.txt"
    # создаем этот файл на диске и записываем туда тестовую строку
    uploaded_file.write_text("ticker,name,price,volume\n", encoding="utf-8")

    sample_file = tmp_path / "sample.txt" # файл по умолчанию
    sample_file.write_text("ticker,name,price,volume\n", encoding="utf-8")

    monkeypatch.setattr(etl, "UPLOAD_DIR", uploads)
    monkeypatch.setattr(etl, "SAMPLE_DIR", sample_file)

    assert etl.resolve_source("sources.txt") == uploaded_file
    assert etl.resolve_source("some_wrong.txt") == sample_file