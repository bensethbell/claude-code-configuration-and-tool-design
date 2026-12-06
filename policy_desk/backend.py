"""PolicyDesk's back end: a stand-in for a company's policy system.

In real life this would be a remote service you call over the network.
Here it's a JSON file, so the lab needs nothing installed and nothing
running. You don't edit this file in the lab: treat it like someone
else's system that your tools have to work with, quirks included.

All the people and policies here are made up.

    python3 policy_desk/backend.py reset     put the demo data back
    python3 policy_desk/backend.py show      print every policy and claim

To simulate the policy system being down, create a file called .offline
in this folder (touch policy_desk/.offline). Delete it to bring it back.
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STORE = os.environ.get("POLICY_DESK_STORE", os.path.join(HERE, "policy_store.json"))
OFFLINE_FLAG = os.path.join(os.path.dirname(STORE), ".offline")

STATUSES = ["active", "lapsed", "cancelled"]

SEED = {
    "policies": [
        {"policy_number": "PL-1001", "holder": "Maria Lopez", "product": "term_life",
         "status": "active", "beneficiary": "Daniel Lopez", "face_amount": 250000},
        {"policy_number": "PL-1002", "holder": "Maria Lopez", "product": "fixed_annuity",
         "status": "active", "beneficiary": "Daniel Lopez", "face_amount": 80000},
        {"policy_number": "PL-1003", "holder": "James Chen", "product": "term_life",
         "status": "lapsed", "beneficiary": "Wei Chen", "face_amount": 500000},
        {"policy_number": "PL-1004", "holder": "Aisha Patel", "product": "whole_life",
         "status": "active", "beneficiary": "Omar Patel", "face_amount": 150000},
        {"policy_number": "PL-1005", "holder": "Tom Becker", "product": "fixed_annuity",
         "status": "cancelled", "beneficiary": "Ella Becker", "face_amount": 60000},
    ],
    "claims": [
        {"claim_id": "C-501", "policy_number": "PL-1004", "status": "open",
         "description": "Hospital stay, March 2026"},
    ],
}


class Unavailable(Exception):
    """The policy system can't be reached right now."""


class NotFound(Exception):
    """No policy has that number."""


class RuleViolation(Exception):
    """The request breaks one of the policy system's business rules."""


def _check_online():
    if os.path.exists(OFFLINE_FLAG):
        raise Unavailable("Connection to the policy system timed out.")


def _load():
    _check_online()
    if not os.path.exists(STORE):
        _save(copy.deepcopy(SEED))
    with open(STORE) as f:
        return json.load(f)


def _save(data):
    with open(STORE, "w") as f:
        json.dump(data, f, indent=2)


def reset():
    _save(copy.deepcopy(SEED))


# ---------------------------------------------------------------------------
# The policy system's API
# ---------------------------------------------------------------------------

def list_policies():
    """Every policy."""
    return _load()["policies"]


def get_policy(policy_number):
    """One policy, or None if no policy has that number."""
    return next((p for p in _load()["policies"] if p["policy_number"] == policy_number), None)


def update_policy(policy_number, fields):
    """Update a policy and return it.

    Quirk: only "status" can be changed here. Any other field in `fields`
    is ignored without complaint (beneficiary changes go through a signed
    form, not this system). And the status isn't checked: whatever you
    send is saved.
    """
    data = _load()
    policy = next((p for p in data["policies"] if p["policy_number"] == policy_number), None)
    if policy is None:
        raise NotFound("No policy {}.".format(policy_number))
    if "status" in fields:
        policy["status"] = fields["status"]
    _save(data)
    return policy


def list_claims(policy_number=None):
    """Claims, optionally only those on one policy."""
    claims = _load()["claims"]
    if policy_number:
        claims = [c for c in claims if c["policy_number"] == policy_number]
    return claims


def open_claim(policy_number, description):
    """Open a claim and return it.

    Rules: the policy must be active, and it can't already have an open
    claim (add to the existing claim instead).
    """
    data = _load()
    policy = next((p for p in data["policies"] if p["policy_number"] == policy_number), None)
    if policy is None:
        raise NotFound("No policy {}.".format(policy_number))
    if policy["status"] != "active":
        raise RuleViolation(
            "Policy {} is {}. Claims can only be opened on active policies.".format(
                policy_number, policy["status"]
            )
        )
    already_open = [c for c in data["claims"]
                    if c["policy_number"] == policy_number and c["status"] == "open"]
    if already_open:
        raise RuleViolation(
            "Policy {} already has an open claim ({}). Only one claim can be open "
            "per policy.".format(policy_number, already_open[0]["claim_id"])
        )
    claim = {
        "claim_id": "C-{}".format(501 + len(data["claims"])),
        "policy_number": policy_number,
        "status": "open",
        "description": description,
    }
    data["claims"].append(claim)
    _save(data)
    return claim


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "reset":
        reset()
        print("Demo data restored: {} policies, {} claim.".format(
            len(SEED["policies"]), len(SEED["claims"])))
    elif command == "show":
        print(json.dumps(_load(), indent=2))
    else:
        print(__doc__)
