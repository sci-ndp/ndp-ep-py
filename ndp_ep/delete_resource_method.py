"""Dataset deletion functionality.

The Endpoint API deletes a whole dataset through two routes whose paths say
"resource": ``DELETE /resource?resource_id=<id>`` and
``DELETE /resource/{name}``. Both remove the dataset (the catalog package)
and every resource in it. :meth:`APIClientResourceDelete.delete_dataset` is
the method to use; ``delete_resource_by_id`` and ``delete_resource_by_name``
call the same routes and are kept only so existing code keeps working.

To remove a single resource and leave its dataset in place, use
``delete_dataset_resource(dataset_id, resource_id)`` or
``delete_resource(resource_id)``.
"""

import warnings
from typing import Any, Dict

from requests.exceptions import HTTPError

from .client_base import APIClientBase


class APIClientResourceDelete(APIClientBase):
    """Extension of APIClientBase with dataset deletion methods."""

    def _delete_dataset_request(
        self, url: str, params: Dict[str, Any]
    ) -> Dict[str, Any]:
        response = self.session.delete(url, params=params)
        try:
            response.raise_for_status()
        except HTTPError as e:
            try:
                error_detail = response.json().get("detail", str(e))
            except Exception:
                error_detail = str(e)

            # The server answers a missing dataset with "Resource not found"
            if "not found" in str(error_detail).lower():
                raise ValueError("Error deleting dataset: Not found")
            raise ValueError(f"Error deleting dataset: {error_detail}")
        return response.json()

    def delete_dataset(
        self, dataset: str, server: str = "local"
    ) -> Dict[str, Any]:
        """
        Delete a dataset and all of its resources.

        To remove only one resource and keep the dataset, use
        ``delete_dataset_resource()`` or ``delete_resource()`` instead.

        Args:
            dataset: Name or ID of the dataset to delete.
            server: Catalog to delete from: 'local' (default) or 'pre_ckan'.

        Returns:
            Response JSON data indicating success.

        Raises:
            ValueError: If the dataset does not exist ("Not found") or the
                deletion fails.

        Example:
            >>> client.delete_dataset("my-dataset")
            {'message': 'my-dataset deleted successfully'}
        """
        url = f"{self.base_url}/resource/{dataset}"
        return self._delete_dataset_request(url, {"server": server})

    def delete_resource_by_id(
        self, resource_id: str, server: str = "local"
    ) -> Dict[str, Any]:
        """
        Delete a whole dataset by its ID.

        Deprecated: use ``delete_dataset()``. Despite its name, this method
        deletes the dataset whose ID is given, with all of its resources,
        not a single resource. To delete one resource, use
        ``delete_dataset_resource()`` or ``delete_resource()``.

        Args:
            resource_id: ID of the dataset to delete.
            server: Catalog to delete from: 'local' (default) or 'pre_ckan'.

        Returns:
            Response JSON data indicating success.

        Raises:
            ValueError: If the dataset does not exist or the deletion fails.
        """
        warnings.warn(
            "delete_resource_by_id() deletes a whole dataset, not a resource; "
            "use delete_dataset() instead",
            DeprecationWarning,
            stacklevel=2,
        )
        url = f"{self.base_url}/resource"
        return self._delete_dataset_request(
            url, {"resource_id": resource_id, "server": server}
        )

    def delete_resource_by_name(
        self, resource_name: str, server: str = "local"
    ) -> Dict[str, Any]:
        """
        Delete a whole dataset by its name.

        Deprecated: use ``delete_dataset()``. Despite its name, this method
        deletes the dataset with the given name, with all of its resources,
        not a single resource. To delete one resource, use
        ``delete_dataset_resource()`` or ``delete_resource()``.

        Args:
            resource_name: Name of the dataset to delete.
            server: Catalog to delete from: 'local' (default) or 'pre_ckan'.

        Returns:
            Response JSON data indicating success.

        Raises:
            ValueError: If the dataset does not exist or the deletion fails.
        """
        warnings.warn(
            "delete_resource_by_name() deletes a whole dataset, not a resource; "
            "use delete_dataset() instead",
            DeprecationWarning,
            stacklevel=2,
        )
        url = f"{self.base_url}/resource/{resource_name}"
        return self._delete_dataset_request(url, {"server": server})
