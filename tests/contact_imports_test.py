import i10
from tests.conftest import I10BaseTest

# flake8: noqa


class TestContactImports(I10BaseTest):
    def test_create_contact_import(self) -> None:
        self.set_mock_json(
            {"object": "contact_import", "id": "479e3145-dd38-476b-932c-529ceb705947"}
        )

        params: i10.Contacts.Imports.CreateParams = {
            "file": b"email,first_name\nsteve@example.com,Steve",
        }
        resp: i10.Contacts.Imports.CreateContactImportResponse = (
            i10.Contacts.Imports.create(params)
        )
        assert resp["id"] == "479e3145-dd38-476b-932c-529ceb705947"
        assert resp["object"] == "contact_import"

    def test_create_contact_import_with_options(self) -> None:
        self.set_mock_json(
            {"object": "contact_import", "id": "479e3145-dd38-476b-932c-529ceb705947"}
        )

        params: i10.Contacts.Imports.CreateParams = {
            "file": b"email,first_name\nsteve@example.com,Steve",
            "filename": "contacts.csv",
            "on_conflict": "upsert",
            "column_map": {"email": "email", "first_name": "first_name"},
            "segments": [{"id": "seg-123"}],
        }
        resp = i10.Contacts.Imports.create(params)
        assert resp["id"] == "479e3145-dd38-476b-932c-529ceb705947"

    def test_create_contact_import_missing_file(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            i10.Contacts.Imports.create({"file": b""})
        assert str(ctx.exception) == "file is required"

    def test_get_contact_import(self) -> None:
        self.set_mock_json(
            {
                "object": "contact_import",
                "id": "479e3145-dd38-476b-932c-529ceb705947",
                "status": "completed",
                "created_at": "2023-10-06 23:47:56.678+00",
                "counts": {
                    "total": 100,
                    "created": 80,
                    "updated": 10,
                    "skipped": 5,
                    "failed": 5,
                },
            }
        )

        result: i10.ContactImport = i10.Contacts.Imports.get(
            "479e3145-dd38-476b-932c-529ceb705947"
        )
        assert result["id"] == "479e3145-dd38-476b-932c-529ceb705947"
        assert result["status"] == "completed"
        counts = result["counts"]
        assert counts is not None
        assert counts["total"] == 100

    def test_get_contact_import_missing_id(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            i10.Contacts.Imports.get("")
        assert str(ctx.exception) == "id is required"

    def test_list_contact_imports(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": False,
                "data": [
                    {
                        "object": "contact_import",
                        "id": "479e3145-dd38-476b-932c-529ceb705947",
                        "status": "completed",
                        "created_at": "2023-10-06 23:47:56.678+00",
                    }
                ],
            }
        )

        result: i10.Contacts.Imports.ListContactImportsResponse = (
            i10.Contacts.Imports.list()
        )
        assert result["object"] == "list"
        assert result["has_more"] is False
        assert len(result["data"]) == 1
        assert result["data"][0]["id"] == "479e3145-dd38-476b-932c-529ceb705947"

    def test_list_contact_imports_with_filters(self) -> None:
        self.set_mock_json(
            {
                "object": "list",
                "has_more": False,
                "data": [],
            }
        )

        result = i10.Contacts.Imports.list({"status": "completed", "limit": 10})
        assert result["object"] == "list"
