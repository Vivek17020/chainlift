"""
Smart Contract Deployment Script for Monad
Using Web3.py for deployment to Monad testnet
"""

import json
import os
from web3 import Web3
from solcx import compile_source, install_solc

def compile_contract(contract_name="SimpleToken"):
    """Compile the specified Solidity contract"""
    # Install Solidity compiler if not present
    install_solc('0.8.20')
    
    # Read the contract source code
    contract_file = f'./contracts/{contract_name}.sol'
    with open(contract_file, 'r') as file:
        contract_source_code = file.read()
    
    # Compile the contract
    compiled_sol = compile_source(
        contract_source_code,
        solc_version='0.8.20',
        output_values=['abi', 'bin']
    )
    
    # Extract contract interface
    contract_interface = compiled_sol[f'<stdin>:{contract_name}']
    
    return contract_interface

def deploy_token_contract():
    """Deploy the SimpleToken contract to Monad testnet"""
    # Connect to Monad testnet
    # Note: Replace with actual Monad testnet RPC URL when available
    w3 = Web3(Web3.HTTPProvider(os.getenv('MONAD_RPC_URL', 'https://testnet.monad.dev')))
    
    # Check connection
    if not w3.is_connected():
        print("Failed to connect to Monad testnet")
        return None
    
    print(f"Connected to Monad testnet. Block number: {w3.eth.block_number}")
    
    # Compile the contract
    contract_interface = compile_contract("SimpleToken")
    
    # Get the contract ABI and bytecode
    abi = contract_interface['abi']
    bytecode = contract_interface['bin']
    
    # Get the private key from environment variable
    private_key = os.getenv('PRIVATE_KEY')
    if not private_key:
        print("PRIVATE_KEY environment variable not set")
        return None
    
    # Get the account from the private key
    account = w3.eth.account.from_key(private_key)
    address = account.address
    
    print(f"Deploying SimpleToken from address: {address}")
    
    # Create contract instance
    contract = w3.eth.contract(abi=abi, bytecode=bytecode)
    
    # Build transaction
    constructor_args = [
        "My Token",                    # name
        "MTK",                         # symbol
        18,                            # decimals
        w3.to_wei(1000000, 'ether')   # initial supply (1M tokens)
    ]
    
    # Get transaction count
    nonce = w3.eth.get_transaction_count(address)
    
    # Estimate gas
    estimated_gas = contract.constructor(*constructor_args).estimate_gas({
        'from': address
    })
    
    # Build transaction
    transaction = contract.constructor(*constructor_args).build_transaction({
        'from': address,
        'nonce': nonce,
        'gas': estimated_gas * 2,  # Add buffer
        'gasPrice': w3.eth.gas_price
    })
    
    # Sign transaction
    signed_txn = w3.eth.account.sign_transaction(transaction, private_key=private_key)
    
    print("Sending SimpleToken deployment transaction...")
    
    # Send transaction
    tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)
    
    print(f"Transaction sent. Hash: {tx_hash.hex()}")
    
    # Wait for transaction receipt
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    
    print(f"SimpleToken deployed at address: {receipt.contractAddress}")
    
    return {
        'address': receipt.contractAddress,
        'transaction_hash': tx_hash.hex(),
        'abi': abi,
        'name': 'SimpleToken'
    }

def deploy_governance_contract(token_address=None):
    """Deploy the SimpleGovernance contract to Monad testnet"""
    # Connect to Monad testnet
    # Note: Replace with actual Monad testnet RPC URL when available
    w3 = Web3(Web3.HTTPProvider(os.getenv('MONAD_RPC_URL', 'https://testnet.monad.dev')))
    
    # Check connection
    if not w3.is_connected():
        print("Failed to connect to Monad testnet")
        return None
    
    print(f"Connected to Monad testnet. Block number: {w3.eth.block_number}")
    
    # Compile the contract
    contract_interface = compile_contract("SimpleGovernance")
    
    # Get the contract ABI and bytecode
    abi = contract_interface['abi']
    bytecode = contract_interface['bin']
    
    # Get the private key from environment variable
    private_key = os.getenv('PRIVATE_KEY')
    if not private_key:
        print("PRIVATE_KEY environment variable not set")
        return None
    
    # Get the account from the private key
    account = w3.eth.account.from_key(private_key)
    address = account.address
    
    print(f"Deploying SimpleGovernance from address: {address}")
    
    # Create contract instance
    contract = w3.eth.contract(abi=abi, bytecode=bytecode)
    
    # Build transaction - governance contract with 7 day voting period (in seconds)
    voting_period = 7 * 24 * 60 * 60  # 7 days in seconds
    constructor_args = [voting_period]
    
    # Get transaction count
    nonce = w3.eth.get_transaction_count(address)
    
    # Estimate gas
    estimated_gas = contract.constructor(*constructor_args).estimate_gas({
        'from': address
    })
    
    # Build transaction
    transaction = contract.constructor(*constructor_args).build_transaction({
        'from': address,
        'nonce': nonce,
        'gas': estimated_gas * 2,  # Add buffer
        'gasPrice': w3.eth.gas_price
    })
    
    # Sign transaction
    signed_txn = w3.eth.account.sign_transaction(transaction, private_key=private_key)
    
    print("Sending SimpleGovernance deployment transaction...")
    
    # Send transaction
    tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)
    
    print(f"Transaction sent. Hash: {tx_hash.hex()}")
    
    # Wait for transaction receipt
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    
    print(f"SimpleGovernance deployed at address: {receipt.contractAddress}")
    
    return {
        'address': receipt.contractAddress,
        'transaction_hash': tx_hash.hex(),
        'abi': abi,
        'name': 'SimpleGovernance'
    }

def deploy_all_contracts():
    """Deploy all contracts in the proper order"""
    print("Starting deployment of all contracts to Monad...")
    
    # Deploy SimpleToken first
    token_result = deploy_token_contract()
    if not token_result:
        print("Token deployment failed!")
        return None
    
    print(f"Token deployed successfully at: {token_result['address']}")
    
    # Deploy SimpleGovernance
    gov_result = deploy_governance_contract()
    if not gov_result:
        print("Governance deployment failed!")
        return None
        
    print(f"Governance deployed successfully at: {gov_result['address']}")
    
    return {
        'SimpleToken': token_result,
        'SimpleGovernance': gov_result
    }

if __name__ == "__main__":
    results = deploy_all_contracts()
    
    if results:
        print("\nAll deployments successful!")
        for contract_name, result in results.items():
            print(f"{contract_name} Address: {result['address']}")
            print(f"{contract_name} Transaction Hash: {result['transaction_hash']}")
        
        # Save deployment info
        deployment_info = {
            'contracts': results,
            'network': 'monad_testnet'
        }
        
        with open('./deployment.json', 'w') as f:
            json.dump(deployment_info, f, indent=2)
        
        print("Deployment info saved to deployment.json")
    else:
        print("One or more deployments failed!")