#!/usr/bin/env python3
"""
One-Time API Wallet Generator using Nick's Method

This script helps generate the signature components (v, r, s) needed to create
a one-time API wallet that can only execute a single specific action.
"""

import os
import sys
from eth_utils import keccak, to_hex, to_bytes
from eth_account._utils.signing import to_standard_v
from eth_abi import encode


def generate_random_signature():
    """
    Generate random signature components for Nick's method

    Returns:
        dict: Contains v, r, s values
    """
    # Use v = 27 for pre-EIP155 (cross-chain compatible, no replay protection)
    v = 27

    # Generate cryptographically secure random values for r and s
    r_bytes = os.urandom(32)
    s_bytes = os.urandom(32)

    # Convert to hex strings (with 0x prefix)
    r = to_hex(r_bytes)
    s = to_hex(s_bytes)

    return {
        'v': v,
        'r': r,
        's': s
    }


def compute_action_hash(action_data_hex):
    """
    Compute the keccak256 hash of the action data

    Args:
        action_data_hex (str): Hex-encoded action data

    Returns:
        str: The keccak256 hash as hex string
    """
    action_bytes = to_bytes(hexstr=action_data_hex)
    return to_hex(keccak(action_bytes))


def compute_phantom_wallet_address(action_hash, v, r, s):
    """
    Compute the phantom wallet address using ecrecover logic

    This simulates what Solidity's ecrecover(actionHash, v, r, s) will return.

    Args:
        action_hash (str): The hash of the action
        v (int): Recovery id
        r (str): Signature component r
        s (str): Signature component s

    Returns:
        str: The phantom wallet address
    """
    from eth_account._utils.signing import recover_hash

    # Convert hex strings to integers for r and s
    r_int = int(r, 16) if isinstance(r, str) else r
    s_int = int(s, 16) if isinstance(s, str) else s

    # Create signature tuple (vrs format)
    signature_vrs = (v, r_int, s_int)

    # Remove 0x prefix from action_hash if present
    if action_hash.startswith('0x'):
        action_hash = action_hash[2:]

    # Recover the address
    phantom_address = recover_hash(
        message_hash=bytes.fromhex(action_hash),
        vrs=signature_vrs
    )

    return to_hex(phantom_address)


def encode_spot_send_action(to_address, token, amount_wei):
    """
    Encode a spot send action

    Args:
        to_address (str): Recipient address
        token (int): Token index
        amount_wei (int): Amount in wei

    Returns:
        str: Hex-encoded action data
    """
    # Action type (1 byte) + Action ID (3 bytes) + encoded parameters
    action_type = bytes([1])

    # SPOT_SEND_ACTION = 6 (from HLConstants)
    SPOT_SEND_ACTION = 6
    action_id = SPOT_SEND_ACTION.to_bytes(3, byteorder='big')

    # Encode the parameters (address, uint64, uint64)
    params = encode(['address', 'uint64', 'uint64'], [to_address, token, amount_wei])

    action_data = action_type + action_id + params

    return to_hex(action_data)


def encode_limit_order_action(asset, is_buy, limit_px, sz, reduce_only, encoded_tif, cloid):
    """
    Encode a limit order action

    Args:
        asset (int): Asset index
        is_buy (bool): True for buy, False for sell
        limit_px (int): Limit price
        sz (int): Size
        reduce_only (bool): Reduce only flag
        encoded_tif (int): Time in force
        cloid (int): Client order ID

    Returns:
        str: Hex-encoded action data
    """
    # Action type (1 byte) + Action ID (3 bytes) + encoded parameters
    action_type = bytes([1])

    # LIMIT_ORDER_ACTION = 1 (from HLConstants)
    LIMIT_ORDER_ACTION = 1
    action_id = LIMIT_ORDER_ACTION.to_bytes(3, byteorder='big')

    # Encode the parameters
    params = encode(
        ['uint32', 'bool', 'uint64', 'uint64', 'bool', 'uint8', 'uint128'],
        [asset, is_buy, limit_px, sz, reduce_only, encoded_tif, cloid]
    )

    action_data = action_type + action_id + params

    return to_hex(action_data)


def create_one_time_spot_send_wallet(to_address, token, amount_wei):
    """
    Complete workflow to create a one-time spot send wallet

    Args:
        to_address (str): Recipient address
        token (int): Token index
        amount_wei (int): Amount in wei

    Returns:
        dict: Complete information for creating the one-time wallet
    """
    # 1. Encode the action
    action_data = encode_spot_send_action(to_address, token, amount_wei)

    # 2. Hash the action
    action_hash = compute_action_hash(action_data)

    # 3. Generate random signature
    signature = generate_random_signature()

    # 4. Compute phantom wallet address
    phantom_wallet = compute_phantom_wallet_address(
        action_hash,
        signature['v'],
        signature['r'],
        signature['s']
    )

    return {
        'action_data': action_data,
        'action_hash': action_hash,
        'v': signature['v'],
        'r': signature['r'],
        's': signature['s'],
        'phantom_wallet': phantom_wallet,
        'action_description': f"SpotSend {amount_wei} wei of token {token} to {to_address}"
    }


def main():
    """Example usage"""
    print("=" * 80)
    print("One-Time API Wallet Generator (Nick's Method)")
    print("=" * 80)
    print()

    # Example 1: Create a one-time spot send wallet
    print("Example 1: One-Time Spot Send Wallet")
    print("-" * 80)

    result = create_one_time_spot_send_wallet(
        to_address="0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
        token=0,  # HYPE token
        amount_wei=1000000000  # 1 HYPE (10 decimals on core)
    )

    print(f"Action: {result['action_description']}")
    print(f"\nAction Data: {result['action_data']}")
    print(f"Action Hash: {result['action_hash']}")
    print(f"\nSignature Components (for Solidity):")
    print(f"  v: {result['v']}")
    print(f"  r: {result['r']}")
    print(f"  s: {result['s']}")
    print(f"\nPhantom Wallet Address: {result['phantom_wallet']}")

    print("\n" + "=" * 80)
    print("Solidity Usage:")
    print("=" * 80)
    print(f"""
address phantomWallet = CoreWriterLib.addOneTimeApiWallet(
    {result['action_hash']},
    {result['v']},
    {result['r']},
    {result['s']},
    "OneTime-SpotSend"
);

// Expected result: {result['phantom_wallet']}
    """)

    # Example 2: Just generate random signature components
    print("\n" + "=" * 80)
    print("Example 2: Generate Random Signature Components")
    print("=" * 80)

    sig = generate_random_signature()
    print(f"v: {sig['v']}")
    print(f"r: {sig['r']}")
    print(f"s: {sig['s']}")
    print("\nUse these with your own action hash in Solidity!")


if __name__ == "__main__":
    main()
