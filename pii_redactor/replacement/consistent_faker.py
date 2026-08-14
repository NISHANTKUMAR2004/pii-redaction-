"""
Deterministic Faker-based replacement generator maintaining 1:1 mapping table.
"""

from typing import Dict, Optional, Tuple
from faker import Faker

from pii_redactor.models.entity import PIIType
from pii_redactor.replacement.base import BaseReplacer


class ConsistentFakerReplacer(BaseReplacer):
    """
    Generates realistic synthetic replacements using Faker while enforcing
    strict 1:1 consistent mapping across repeated entity occurrences.
    """

    def __init__(self, seed: Optional[int] = 42, locale: str = "en_US") -> None:
        self.fake = Faker(locale)
        if seed is not None:
            Faker.seed(seed)
            self.fake.seed_instance(seed)

        # Mapping table key: (PIIType, original_text_case_insensitive) -> synthetic_replacement
        self._mapping_table: Dict[Tuple[PIIType, str], str] = {}

    def get_replacement(self, entity_type: PIIType, original_text: str) -> str:
        """
        Retrieves existing mapping or generates a new realistic replacement.

        Args:
            entity_type: Category of entity.
            original_text: Original raw string.

        Returns:
            Consistent synthetic replacement string.
        """
        key = (entity_type, original_text.strip())
        if key in self._mapping_table:
            return self._mapping_table[key]

        replacement = self._generate_synthetic_value(entity_type, original_text)
        self._mapping_table[key] = replacement
        return replacement

    def _generate_synthetic_value(self, entity_type: PIIType, original_text: str) -> str:
        """Helper to call appropriate Faker generator based on PIIType."""
        if entity_type == PIIType.FULL_NAME:
            return self.fake.name()
        elif entity_type == PIIType.EMAIL:
            return self.fake.email()
        elif entity_type == PIIType.PHONE_NUMBER:
            return self.fake.phone_number()
        elif entity_type == PIIType.COMPANY_NAME:
            return self.fake.company()
        elif entity_type == PIIType.ADDRESS:
            return self.fake.address().replace("\n", ", ")
        elif entity_type == PIIType.SSN:
            return self.fake.ssn()
        elif entity_type == PIIType.CREDIT_CARD:
            return self.fake.credit_card_number()
        elif entity_type == PIIType.DATE_OF_BIRTH:
            return self.fake.date_of_birth().strftime("%Y-%m-%d")
        elif entity_type == PIIType.IPV4:
            return self.fake.ipv4()
        elif entity_type == PIIType.IPV6:
            return self.fake.ipv6()
        elif entity_type == PIIType.URL:
            return self.fake.url()
        elif entity_type == PIIType.USERNAME:
            return f"@{self.fake.user_name()}"
        elif entity_type == PIIType.AADHAAR:
            return f"{self.fake.random_int(2000, 9999)} {self.fake.random_int(1000, 9999)} {self.fake.random_int(1000, 9999)}"
        elif entity_type == PIIType.PAN:
            letters = self.fake.lexify("?????", letters="ABCDEFGHIJKLMNOPQRSTUVWXYZ")
            digits = self.fake.numerify("####")
            last = self.fake.lexify("?", letters="ABCDEFGHIJKLMNOPQRSTUVWXYZ")
            return f"{letters}{digits}{last}"
        elif entity_type == PIIType.IFSC:
            bank = self.fake.lexify("????", letters="ABCDEFGHIJKLMNOPQRSTUVWXYZ")
            code = self.fake.lexify("######", letters="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")
            return f"{bank}0{code}"
        elif entity_type == PIIType.GST:
            state = self.fake.numerify("##")
            pan = self.fake.lexify("?????####?", letters="ABCDEFGHIJKLMNOPQRSTUVWXYZ")
            return f"{state}{pan}1Z5"
        elif entity_type == PIIType.PASSPORT:
            return self.fake.lexify("?#######", letters="ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        elif entity_type == PIIType.DRIVING_LICENSE:
            return self.fake.lexify("DL##2011#######")
        elif entity_type == PIIType.BANK_ACCOUNT:
            return self.fake.numerify("###########")
        elif entity_type == PIIType.VEHICLE_NUMBER:
            return self.fake.lexify("MH12??####", letters="ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        else:
            return f"[REDACTED_{entity_type.value}]"

    def get_all_mappings(self) -> Dict[Tuple[PIIType, str], str]:
        """Returns snapshot of current mapping table."""
        return self._mapping_table.copy()
