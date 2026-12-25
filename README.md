# Blockchain Voting Console App

A menu-driven Python console application that records votes as transactions on a SHA-256 linked blockchain, with built-in input validation and chain integrity verification.

## Features

- **Entities**
  - `Voter`: `voter_id`, `name`, `has_voted`
  - `Candidate`: `candidate_id`, `name`
- **Menu-Driven Loop**
  1. **Add Candidate** — Register candidates (prevents duplicate candidate IDs and empty fields).
  2. **Add Voter** — Register voters (prevents duplicate voter IDs and empty fields).
  3. **Cast Vote** — Record a vote from a registered voter to a registered candidate as a new blockchain block (prevents double-voting and unknown IDs).
  4. **Print Blockchain** — Display every block's index, timestamp, transactions, previous hash, and SHA-256 block hash.
  5. **Validate Chain** — Recompute and verify all block hashes and `previous_hash` links starting from the genesis block.
  6. **Exit** — Cleanly exit the application.

## Setup & Usage

Uses only the Python 3 standard library (`dataclasses`, `hashlib`, `json`, `time`) — no external packages required.

```bash
python app.py
```
