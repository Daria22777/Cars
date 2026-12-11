from app import etl


def test_resolve_source_uses_upload_or_sample(tmp_path, monkeypatch):
    uploads = tmp_path / "uploads"
    uploads.mkdir()
    uploaded_file = uploads / "cars_upload.csv"
    uploaded_file.write_text("name,count,price,country", encoding="utf-8")

    sample_file = tmp_path / "price_upload.csv"
    sample_file.write_text("name,count,price,country", encoding="utf-8")

    monkeypatch.setattr(etl, "UPLOAD_DIR", uploads)
    monkeypatch.setattr(etl, "SAMPLE_CSV", sample_file)

    assert etl.resolve_source("cars_upload.csv") == uploaded_file
    assert etl.resolve_source("non_existent.csv") == sample_file
