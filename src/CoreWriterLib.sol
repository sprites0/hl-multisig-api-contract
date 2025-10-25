// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

interface ICoreWriter {
    function sendRawAction(bytes calldata data) external;
}

// Originally from hyper-evm-lib
library CoreWriterLib {
    ICoreWriter constant coreWriter = ICoreWriter(0x3333333333333333333333333333333333333333);

    // Core action IDs
    uint24 constant ADD_API_WALLET_ACTION = 9;

    // API wallet compatible action IDs
    uint24 constant LIMIT_ORDER_ACTION = 1;
    uint24 constant CANCEL_ORDER_ACTION = 2;
    uint24 constant MARKET_ORDER_ACTION = 3;
    uint24 constant USD_TRANSFER_ACTION = 4;

    // Fixed signature components for Nick's method
    // These don't need to be random - they just derive a deterministic phantom address
    uint8 constant FIXED_V = 27;
    bytes32 constant FIXED_R = bytes32(uint256(1));
    bytes32 constant FIXED_S = bytes32(uint256(1));

    /**
     * @notice Adds a regular API wallet that can execute multiple actions
     * @param wallet The address of the wallet to add
     * @param name The name for the API wallet
     */
    function addApiWallet(address wallet, string memory name) internal {
        coreWriter.sendRawAction(
            abi.encodePacked(uint8(1), ADD_API_WALLET_ACTION, abi.encode(wallet, name))
        );
    }

    /**
     * @notice Creates a one-time API wallet using Nick's method for keyless execution
     * @dev This function generates a phantom wallet address that can only execute ONE specific action
     * Uses fixed signature values - they don't need to be random for Nick's method
     * @param actionHash The hash of the specific action this wallet is authorized to execute
     * @param name The name for this one-time API wallet
     * @return phantomWallet The address of the one-time wallet
     */
    function addOneTimeApiWallet(
        bytes32 actionHash,
        string memory name
    ) internal returns (address phantomWallet) {
        return _addOneTimeApiWalletWithSignature(actionHash, FIXED_V, FIXED_R, FIXED_S, name);
    }

    /**
     * @notice Internal function to create a one-time API wallet with custom signature values
     * @dev Allows custom v,r,s if needed for specific use cases
     * @param actionHash The hash of the specific action this wallet is authorized to execute
     * @param v The recovery id (typically 27 or 28 for pre-EIP155)
     * @param r The r component of the signature (can be any fixed value)
     * @param s The s component of the signature (can be any fixed value)
     * @param name The name for this one-time API wallet
     * @return phantomWallet The address of the one-time wallet
     */
    function _addOneTimeApiWalletWithSignature(
        bytes32 actionHash,
        uint8 v,
        bytes32 r,
        bytes32 s,
        string memory name
    ) internal returns (address phantomWallet) {
        // Recover the phantom wallet address from the action hash and signature
        // This address is "keyless" - no one controls its private key
        phantomWallet = ecrecover(actionHash, v, r, s);

        require(phantomWallet != address(0), "CoreWriterLib: Invalid signature parameters");

        // Add this phantom wallet as an API wallet
        // It can only execute the ONE action whose hash matches actionHash
        addApiWallet(phantomWallet, name);

        return phantomWallet;
    }

    /**
     * @notice Helper to compute the action hash for a one-time API wallet
     * @dev Use this to generate the actionHash parameter for addOneTimeApiWallet
     * @param actionData The specific action data that will be executed once
     * @return The keccak256 hash of the action data
     */
    function computeActionHash(bytes memory actionData) internal pure returns (bytes32) {
        return keccak256(actionData);
    }
}
