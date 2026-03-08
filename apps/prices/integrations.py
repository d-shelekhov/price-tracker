import httpx

from urllib.parse import urljoin
from abc import ABC, abstractmethod
from django.conf import settings

from apps.products.constants import StoreNameChoices


class AbstractStoreInterface(ABC):
    store_name: str

    @abstractmethod
    async def get_price(self, external_id: str) -> float:
        pass

    @abstractmethod
    async def get_products(self) -> list[dict]:
        pass


class DummyJSONStore(AbstractStoreInterface):
    def __init__(self):
        self.api_key = settings.FAKE_STORE_API_KEY
        self.base_url = "https://dummy-store.com/"
        self.headers = {"API-KEY": self.api_key}
        self.store_name = StoreNameChoices.DUMMY_JSON

    async def get_price(self, external_id: str) -> float:
        resource = "products/prices"
        resource_url = urljoin(self.base_url, resource)
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{resource_url}/{external_id}", headers=self.headers)
            resp.raise_for_status()
            data = resp.json()
            return float(data["price"])

    async def get_products(self) -> list[dict]:
        resource = "products/list"
        resource_url = urljoin(self.base_url, resource)
        async with httpx.AsyncClient() as client:
            resp = await client.get(resource_url, headers=self.headers)
            resp.raise_for_status()
            return resp.json()["products"]


class FakeStore(AbstractStoreInterface):
    def __init__(self):
        self.api_key = settings.FAKE_STORE_API_KEY
        self.base_url = "https://fake-store.com/"
        self.headers = {"Authorization": f"Bearer {self.api_key}"}
        self.store_name = StoreNameChoices.FAKE_STORE

    async def get_price(self, external_id: str) -> float:
        resource = "items/prices"
        resource_url = urljoin(self.base_url, resource)
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{resource_url}/{external_id}", headers=self.headers)
            resp.raise_for_status()
            data = resp.json()
            return float(data["price"])

    async def get_products(self) -> list[dict]:
        resource = "items/list"
        resource_url = urljoin(self.base_url, resource)
        async with httpx.AsyncClient() as client:
            resp = await client.get(resource_url, headers=self.headers)
            resp.raise_for_status()
            return resp.json()["products"]


class StoreFactory:

    @staticmethod
    def get_stores() -> list[AbstractStoreInterface]:
        return [
            DummyJSONStore(),
            FakeStore(),
        ]
