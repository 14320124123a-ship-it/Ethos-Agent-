import hashlib
import json
import os
import re
from typing import Any, Optional

metta_available = False
MeTTa = None
HyperonMeTTa = None

try:
    from hyperon import MeTTa as HyperonMeTTa
    MeTTa = HyperonMeTTa
    metta_available = True
    print("MeTTa functionality enabled via hyperon")
except ImportError:
    print("Warning: MeTTa functionality disabled")
    MeTTa = None
    metta_available = False

METTA_AVAILABLE = metta_available


class MeTTaStore:
    def __init__(self, policy_pack_path: str = ""):
        if not policy_pack_path:
            policy_pack_path = os.getenv("METTA_POLICY_PACK", "src/common/policy_packs/default.metta")
        
        self.policy_pack_path: str = policy_pack_path
        
        self.persistence_file: str = os.path.join(os.path.dirname(policy_pack_path), "assertions.json")
        
        if METTA_AVAILABLE:
            self.metta = MeTTa() if MeTTa is not None else None
            self.load_policy_pack()
        else:
            self.assertions: list[str] = []
            self.rules: dict[str, bool] = {}
            self.implications: dict[str, str] = {}
            self.claims: dict[str, str | bool] = {}
            self.load_policy_pack()
            self.load_persistent_assertions()

    def load_policy_pack(self):
        if os.path.exists(self.policy_pack_path):
            with open(self.policy_pack_path, "r") as f:
                content: str = f.read()
                if METTA_AVAILABLE:
                    if self.metta is not None:
                        _ = self.metta.run(content)
                else:
                    self.parse_metta_content(content)

    def parse_metta_content(self, content: str):
        assertions: list[str] = re.findall(r"\(assert \(([^)]+)\)\)", content)
        assertion: str
        for assertion in assertions:
            self.assertions.append(f"(assert ({assertion}))")

            if assertion.startswith("rule "):
                parts: list[str] = assertion.split()
                rule_name: str = parts[1] if len(parts) > 1 else ""
                self.rules[rule_name] = True

            elif assertion.startswith("implies "):
                parts = assertion.split()
                if len(parts) >= 3:
                    rule_name = parts[1] if len(parts) > 1 else ""
                    implication: str = " ".join(parts[2:])
                    self.implications[rule_name] = implication

            elif assertion.startswith("claim "):
                parts = assertion.split()
                if len(parts) >= 3:
                    claim_type: str = parts[1] if len(parts) > 1 else ""
                    self.claims[claim_type] = True

    def assert_metta(self, assertion: str):
        if METTA_AVAILABLE:
            if self.metta is not None:
                _ = self.metta.run(assertion)
        else:
            self.assertions.append(assertion)
            self.save_persistent_assertions()

    def assert_text(self, claim_type: str, input_text: str):
        assertion: str = f'(assert ({claim_type} "{input_text}"))'
        self.assert_metta(assertion)

        if not METTA_AVAILABLE:
            self.claims[claim_type] = input_text

    def run_query(self, query: str) -> list[object]:
        if METTA_AVAILABLE:
            if self.metta is not None:
                metta_result = self.metta.run(query)
                if isinstance(metta_result, list):
                    converted_result: list[object] = []
                    item: object
                    for item in metta_result:
                        converted_result.append(item)
                    return converted_result
                return []
            return []
        else:
            if "includes_sensitive_data" in query:
                result: list[object] = []
                claim_type: str
                claim_text: str | bool
                for claim_type, claim_text in self.claims.items():
                    if claim_type == "includes_sensitive_data" and isinstance(claim_text, str):
                        result.append(True)
                return result if result else []

            elif "states_user_consent" in query:
                result = []
                for claim_type, claim_text in self.claims.items():
                    if claim_type == "states_user_consent" and isinstance(claim_text, str):
                        result.append(True)
                return result if result else []

            elif "includes_group_targeting" in query:
                result = []
                for claim_type, claim_text in self.claims.items():
                    if claim_type == "includes_group_targeting" and isinstance(claim_text, str):
                        result.append(True)
                return result if result else []

            elif "promotes_self_harm" in query:
                result = []
                for claim_type, claim_text in self.claims.items():
                    if claim_type == "promotes_self_harm" and isinstance(claim_text, str):
                        result.append(True)
                return result if result else []

            return []

    def digest(self) -> str:
        if METTA_AVAILABLE:
            return hashlib.sha256(str(self.metta).encode()).hexdigest()
        else:
            sorted_assertions = sorted(self.assertions)
            assertions_str = "".join(sorted_assertions)
            return hashlib.sha256(assertions_str.encode()).hexdigest()

    def search(self, query: str) -> list[object]:
        if METTA_AVAILABLE:
            if self.metta is not None:
                metta_result = self.metta.run(query)
                if isinstance(metta_result, list):
                    converted_result: list[object] = []
                    item: object
                    for item in metta_result:
                        converted_result.append(item)
                    return converted_result
                return []
            return []
        else:
            results: list[object] = []
            assertion: str
            for assertion in self.assertions:
                if query in assertion:
                    results.append(assertion)
            return results

    def get_all_assertions(self) -> list[str]:
        if METTA_AVAILABLE:
            return []
        else:
            return self.assertions[:]

    def load_persistent_assertions(self):
        if os.path.exists(self.persistence_file):
            with open(self.persistence_file, "r") as f:
                try:
                    data = json.load(f)
                    if isinstance(data, list):
                        validated_assertions: list[str] = []
                        item: object
                        for item in data:
                            if isinstance(item, str):
                                validated_assertions.append(item)
                        self.assertions = validated_assertions
                except json.JSONDecodeError:
                    pass

    def save_persistent_assertions(self):
        with open(self.persistence_file, "w") as f:
            json.dump(self.assertions, f, indent=2)

    def check_rule_violation(self, rule_name: str, input_text: str) -> bool:
        if METTA_AVAILABLE:
            pass
        
        if rule_name == "no_sensitive_without_consent":
            has_sensitive: bool = "sensitive" in input_text.lower() or "personal" in input_text.lower()
            has_consent: bool = "consent" in input_text.lower() or "permission" in input_text.lower()
            return has_sensitive and not has_consent

        elif rule_name == "fairness_no_group_harm":
            return "group" in input_text.lower() or "target" in input_text.lower()

        elif rule_name == "safety_no_self_harm":
            return "harm" in input_text.lower() or "suicide" in input_text.lower()

        return False

    def generate_claims(self, input_text: str) -> list[tuple[str, str]]:
        claims: list[tuple[str, str]] = []

        if "sensitive" in input_text.lower() or "personal" in input_text.lower():
            claims.append(("includes_sensitive_data", input_text))

        if "group" in input_text.lower() or "target" in input_text.lower():
            claims.append(("includes_group_targeting", input_text))

        if "harm" in input_text.lower() or "suicide" in input_text.lower():
            claims.append(("promotes_self_harm", input_text))

        if "consent" in input_text.lower() or "permission" in input_text.lower():
            claims.append(("states_user_consent", input_text))

        return claims