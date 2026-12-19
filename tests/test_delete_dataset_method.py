"""Tests for dataset deletion (#45)."""

import pytest
import requests_mock

from ndp_ep import APIClient

BASE = "http://test-api.com"


@pytest.fixture
def client():
    """API client built inside the mocker (see test_resource_method.py)."""
    with requests_mock.Mocker() as m:
        m.get(f"{BASE}/status/", json={"version": "0.2.0"})
        return APIClient(base_url=BASE, token="test-token")


class TestDeleteDataset:
    def test_deletes_the_dataset_by_name(self, client):
        with requests_mock.Mocker() as m:
            deleted = m.delete(
                f"{BASE}/resource/my-dataset?server=local",
                json={"message": "my-dataset deleted successfully"},
            )

            result = client.delete_dataset("my-dataset")

            assert result == {"message": "my-dataset deleted successfully"}
            assert deleted.called_once

    def test_passes_the_server(self, client):
        with requests_mock.Mocker() as m:
            deleted = m.delete(
                f"{BASE}/resource/my-dataset", json={"message": "ok"}
            )

            client.delete_dataset("my-dataset", server="pre_ckan")

            assert deleted.last_request.qs == {"server": ["pre_ckan"]}

    def test_not_found_names_the_dataset(self, client):
        with requests_mock.Mocker() as m:
            m.delete(
                f"{BASE}/resource/missing",
                status_code=404,
                json={"detail": "Resource not found"},
            )

            with pytest.raises(ValueError) as exc_info:
                client.delete_dataset("missing")

            assert str(exc_info.value) == "Error deleting dataset: Not found"

    def test_other_errors_keep_the_server_detail(self, client):
        with requests_mock.Mocker() as m:
            m.delete(
                f"{BASE}/resource/my-dataset",
                status_code=400,
                json={"detail": "Pre-CKAN is disabled and cannot be used."},
            )

            with pytest.raises(ValueError) as exc_info:
                client.delete_dataset("my-dataset", server="pre_ckan")

            assert str(exc_info.value) == (
                "Error deleting dataset: Pre-CKAN is disabled and cannot be used."
            )

    def test_does_not_warn(self, client, recwarn):
        with requests_mock.Mocker() as m:
            m.delete(f"{BASE}/resource/my-dataset", json={"message": "ok"})

            client.delete_dataset("my-dataset")

        assert not [w for w in recwarn if w.category is DeprecationWarning]


class TestDeprecatedDatasetDeletes:
    """The old names still work, call the same routes and warn."""

    def test_delete_resource_by_id_deletes_the_dataset_and_warns(self, client):
        with requests_mock.Mocker() as m:
            deleted = m.delete(f"{BASE}/resource", json={"message": "ok"})

            with pytest.warns(DeprecationWarning, match="delete_dataset"):
                result = client.delete_resource_by_id("dataset-id-1")

            assert result == {"message": "ok"}
            assert deleted.last_request.qs == {
                "resource_id": ["dataset-id-1"],
                "server": ["local"],
            }

    def test_delete_resource_by_name_deletes_the_dataset_and_warns(
        self, client
    ):
        with requests_mock.Mocker() as m:
            deleted = m.delete(
                f"{BASE}/resource/my-dataset?server=local",
                json={"message": "ok"},
            )

            with pytest.warns(DeprecationWarning, match="delete_dataset"):
                client.delete_resource_by_name("my-dataset")

            assert deleted.called_once

    def test_deprecated_not_found_says_dataset(self, client):
        with requests_mock.Mocker() as m:
            m.delete(
                f"{BASE}/resource",
                status_code=404,
                json={"detail": "Resource not found"},
            )

            with pytest.warns(DeprecationWarning):
                with pytest.raises(
                    ValueError, match="Error deleting dataset: Not found"
                ):
                    client.delete_resource_by_id("missing")
