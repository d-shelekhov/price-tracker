from django.db.models import TextChoices


class StoreNameChoices(TextChoices):
    DUMMY_JSON = 'dummy_json'
    FAKE_STORE = 'fake_store'
