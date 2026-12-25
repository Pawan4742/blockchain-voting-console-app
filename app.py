"""
Blockchain-Based Voting Console Application.

A menu-driven CLI application implementing:
- Voter and Candidate management (admin actions)
- Vote casting recorded as transactions on a SHA-256 linked blockchain
- Blockchain inspection (blocks, transactions, previous hashes, and block hashes)
- Full chain integrity validation
- Input validation (no duplicate voter IDs, no duplicate candidate IDs, no double-voting)
"""

from dataclasses import dataclass, field
import hashlib
import json
import time
from typing import Dict, List


# ---------------------------------------------------------------------------
# Entities
# ---------------------------------------------------------------------------

@dataclass
class Voter:
    """Represents a registered voter."""
    voter_id: str
    name: str
    has_voted: bool = False


@dataclass
class Candidate:
    """Represents a registered election candidate."""
    candidate_id: str
    name: str


# ---------------------------------------------------------------------------
# Blockchain Core
# ---------------------------------------------------------------------------

@dataclass
class Block:
    """Represents a single block in the voting blockchain."""
    index: int
    timestamp: float
    transactions: List[Dict[str, str]]
    previous_hash: str
    hash: str = field(init=False)

    def __post_init__(self) -> None:
        self.hash = self.compute_hash()

    def compute_hash(self) -> str:
        """Compute the SHA-256 hash of the block's contents."""
        block_payload = json.dumps(
            {
                "index": self.index,
                "timestamp": self.timestamp,
                "transactions": self.transactions,
                "previous_hash": self.previous_hash,
            },
            sort_keys=True,
        )
        return hashlib.sha256(block_payload.encode("utf-8")).hexdigest()


class Blockchain:
    """Simple linked blockchain for storing and validating vote transactions."""

    def __init__(self) -> None:
        self.chain: List[Block] = [self._create_genesis_block()]

    def _create_genesis_block(self) -> Block:
        """Create the initial genesis block."""
        return Block(
            index=0,
            timestamp=time.time(),
            transactions=[{"type": "GENESIS", "message": "Voting Blockchain Initialized"}],
            previous_hash="0" * 64,
        )

    @property
    def last_block(self) -> Block:
        """Return the latest block on the chain."""
        return self.chain[-1]

    def add_vote_block(self, voter: Voter, candidate: Candidate) -> Block:
        """Create and append a new block containing a single vote transaction."""
        transaction = {
            "voter_id": voter.voter_id,
            "voter_name": voter.name,
            "candidate_id": candidate.candidate_id,
            "candidate_name": candidate.name,
        }
        new_block = Block(
            index=len(self.chain),
            timestamp=time.time(),
            transactions=[transaction],
            previous_hash=self.last_block.hash,
        )
        self.chain.append(new_block)
        return new_block

    def is_valid(self) -> tuple[bool, str]:
        """Validate every block's hash and previous_hash link across the chain."""
        if not self.chain:
            return False, "Blockchain is empty."

        genesis = self.chain[0]
        if genesis.previous_hash != "0" * 64:
            return False, "Genesis block has an invalid previous hash."
        if genesis.hash != genesis.compute_hash():
            return False, "Genesis block hash has been tampered with."

        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]

            if current.hash != current.compute_hash():
                return (
                    False,
                    f"Block #{current.index} hash mismatch (block data was altered).",
                )
            if current.previous_hash != previous.hash:
                return (
                    False,
                    f"Block #{current.index} previous_hash does not match Block #{previous.index} hash.",
                )

        return True, f"Blockchain is valid ({len(self.chain)} block(s) verified)."


# ---------------------------------------------------------------------------
# Voting System Actions
# ---------------------------------------------------------------------------

def normalize_id(raw_id: str) -> str:
    """Normalize an ID by trimming whitespace and converting to uppercase."""
    return raw_id.strip().upper()


def add_candidate(candidates: Dict[str, Candidate]) -> None:
    """Register a new candidate with duplicate-ID protection."""
    print("\n--- Add Candidate ---")
    candidate_id = normalize_id(input("Enter Candidate ID: "))
    if not candidate_id:
        print("Error: Candidate ID cannot be empty.")
        return

    if candidate_id in candidates:
        print(f"Error: Candidate ID '{candidate_id}' already exists.")
        return

    name = input("Enter Candidate Name: ").strip()
    if not name:
        print("Error: Candidate Name cannot be empty.")
        return

    candidates[candidate_id] = Candidate(candidate_id=candidate_id, name=name)
    print(f"Success: Candidate '{name}' (ID: {candidate_id}) added.")


def add_voter(voters: Dict[str, Voter]) -> None:
    """Register a new voter with duplicate-ID protection."""
    print("\n--- Add Voter ---")
    voter_id = normalize_id(input("Enter Voter ID: "))
    if not voter_id:
        print("Error: Voter ID cannot be empty.")
        return

    if voter_id in voters:
        print(f"Error: Voter ID '{voter_id}' already exists.")
        return

    name = input("Enter Voter Name: ").strip()
    if not name:
        print("Error: Voter Name cannot be empty.")
        return

    voters[voter_id] = Voter(voter_id=voter_id, name=name, has_voted=False)
    print(f"Success: Voter '{name}' (ID: {voter_id}) registered.")


def cast_vote(
    voters: Dict[str, Voter],
    candidates: Dict[str, Candidate],
    blockchain: Blockchain,
) -> None:
    """Allow a registered voter to cast one vote for a registered candidate."""
    print("\n--- Cast Vote ---")
    if not voters:
        print("Error: No voters registered yet. Please add a voter first.")
        return
    if not candidates:
        print("Error: No candidates registered yet. Please add a candidate first.")
        return

    voter_id = normalize_id(input("Enter Voter ID: "))
    if not voter_id:
        print("Error: Voter ID cannot be empty.")
        return

    voter = voters.get(voter_id)
    if voter is None:
        print(f"Error: Voter ID '{voter_id}' not found.")
        return

    if voter.has_voted:
        print(f"Error: Voter '{voter.name}' (ID: {voter_id}) has already voted. Double-voting is not allowed.")
        return

    print("\nAvailable Candidates:")
    for cand in candidates.values():
        print(f"  - {cand.candidate_id}: {cand.name}")

    candidate_id = normalize_id(input("\nEnter Candidate ID to vote for: "))
    if not candidate_id:
        print("Error: Candidate ID cannot be empty.")
        return

    candidate = candidates.get(candidate_id)
    if candidate is None:
        print(f"Error: Candidate ID '{candidate_id}' not found.")
        return

    block = blockchain.add_vote_block(voter, candidate)
    voter.has_voted = True
    print(
        f"Success: Vote recorded for '{candidate.name}' (ID: {candidate.candidate_id}) "
        f"in Block #{block.index}."
    )
    print(f"Block Hash: {block.hash}")


def print_blockchain(blockchain: Blockchain) -> None:
    """Display all blocks, transactions, and hashes in the blockchain."""
    print("\n--- Blockchain Contents ---")
    for block in blockchain.chain:
        formatted_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(block.timestamp))
        print("-" * 60)
        print(f"Block Index   : {block.index}")
        print(f"Timestamp     : {formatted_time}")
        print(f"Previous Hash : {block.previous_hash}")
        print(f"Block Hash    : {block.hash}")
        print("Transactions  :")
        for tx in block.transactions:
            print(f"  {json.dumps(tx)}")
    print("-" * 60)


def validate_chain(blockchain: Blockchain) -> None:
    """Validate the blockchain and report the result."""
    print("\n--- Validate Blockchain ---")
    valid, message = blockchain.is_valid()
    status = "VALID" if valid else "INVALID"
    print(f"Status: {status} — {message}")


# ---------------------------------------------------------------------------
# Main Menu Loop
# ---------------------------------------------------------------------------

def print_menu() -> None:
    """Display the main menu."""
    print("\n" + "=" * 50)
    print("       Blockchain Voting Console App")
    print("=" * 50)
    print("1. Add Candidate")
    print("2. Add Voter")
    print("3. Cast Vote")
    print("4. Print Blockchain")
    print("5. Validate Chain")
    print("6. Exit")
    print("=" * 50)


def main() -> None:
    """Run the menu-driven console loop."""
    candidates: Dict[str, Candidate] = {}
    voters: Dict[str, Voter] = {}
    blockchain = Blockchain()

    while True:
        print_menu()
        choice = input("Select an option (1-6): ").strip()

        if choice == "1":
            add_candidate(candidates)
        elif choice == "2":
            add_voter(voters)
        elif choice == "3":
            cast_vote(voters, candidates, blockchain)
        elif choice == "4":
            print_blockchain(blockchain)
        elif choice == "5":
            validate_chain(blockchain)
        elif choice == "6":
            print("Exiting Blockchain Voting App. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 6.")


if __name__ == "__main__":
    main()
