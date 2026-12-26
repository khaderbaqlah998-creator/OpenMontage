import zipfile

import pytest

from lib import survival_references as refs


def test_private_gallery(tmp_path, monkeypatch):
    names = {refs.STYLE, "cast.png", "expressions.png", "hotel.png", "index.html"}
    for views in refs.VIEWS.values():
        names.update(views)
    assert names == set(refs.read(refs.HOME / "references.json"))
    archive = tmp_path / "test.zip"
    folder = tmp_path / "private" / "references"
    manifest = {}
    with zipfile.ZipFile(archive, "w") as z:
        for name in names:
            path = tmp_path / name
            path.write_bytes(name.encode())
            manifest[name] = refs.digest(path)
            z.write(path, name)
        z.writestr("../ignored.txt", "unexpected")
    monkeypatch.setattr(refs, "read", lambda _: manifest)
    for key in refs.VIEWS:
        data = refs.references(key, folder=folder, archive=archive)
        if key == "character":
            assert set(data) == {"review_only"}
        else:
            assert data["generation_mode"] == "edit"
            assert data["image_paths"][0] == str(folder / refs.STYLE)
            assert not any(
                p.endswith(("hotel.png", "cast.png", "expressions.png"))
                for p in data["image_paths"]
            )
    assert not (folder.parent / "ignored.txt").exists()
    (folder / "city.png").write_bytes(b"changed")
    with pytest.raises(ValueError, match="city.png"):
        refs.references("city", folder=folder, archive=archive)
