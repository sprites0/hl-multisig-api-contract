// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

import {CoreWriterLib} from "./CoreWriterLib.sol";

/**
 * @title OneTimeApiWalletExample
 * @notice Example demonstrating how to use Nick's method to create a one-time API wallet
 * @dev A one-time API wallet can only execute ONE specific pre-authorized action
 */
contract OneTimeApiWalletExample {
    using CoreWriterLib for *;

    event OneTimeWalletCreated(address indexed phantomWallet, string name, bytes32 actionHash);

    /**
     * @notice Example: Create a one-time API wallet for a custom action
     * @dev Demonstrates the simplified API - no need to provide v,r,s values
     * @param actionData The encoded action data
     * @param name The name for the wallet
     */
    function createOneTimeWallet(
        bytes memory actionData,
        string memory name
    ) external returns (address phantomWallet) {
        // Compute the hash of the action
        bytes32 actionHash = CoreWriterLib.computeActionHash(actionData);

        // Create the one-time API wallet using fixed signature values
        phantomWallet = CoreWriterLib.addOneTimeApiWallet(actionHash, name);

        emit OneTimeWalletCreated(phantomWallet, name, actionHash);

        return phantomWallet;
    }

    /**
     * @notice Example: Create a one-time API wallet with custom signature values
     * @dev Use this if you need specific v,r,s values for some reason
     * @param actionData The encoded action data
     * @param v Recovery id (typically 27 or 28)
     * @param r The r component (can be any fixed value)
     * @param s The s component (can be any fixed value)
     * @param name The name for the wallet
     */
    function createOneTimeWalletWithCustomSignature(
        bytes memory actionData,
        uint8 v,
        bytes32 r,
        bytes32 s,
        string memory name
    ) external returns (address phantomWallet) {
        // Compute the hash of the action
        bytes32 actionHash = CoreWriterLib.computeActionHash(actionData);

        // Create the one-time API wallet with custom signature
        phantomWallet = CoreWriterLib._addOneTimeApiWalletWithSignature(actionHash, v, r, s, name);

        emit OneTimeWalletCreated(phantomWallet, name, actionHash);

        return phantomWallet;
    }

    /**
     * @notice Convert address to hex string for naming
     */
    function _toHexString(uint160 value) internal pure returns (string memory) {
        bytes memory buffer = new bytes(40);
        for (uint256 i = 0; i < 20; i++) {
            uint8 b = uint8(value >> ((19 - i) * 8));
            buffer[i * 2] = _hexChar(b >> 4);
            buffer[i * 2 + 1] = _hexChar(b & 0x0f);
        }
        return string(buffer);
    }

    function _hexChar(uint8 b) internal pure returns (bytes1) {
        return b < 10 ? bytes1(b + 0x30) : bytes1(b + 0x57);
    }
}
