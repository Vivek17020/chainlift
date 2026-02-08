import "@nomicfoundation/hardhat-toolbox";

/** @type import('hardhat/config').HardhatUserConfig */
export default {
  solidity: "0.8.20", // Use appropriate version
  networks: {
    monad: {
      url: "https://testnet.monad.dev", // Replace with actual Monad RPC
      accounts: [`0x${process.env.PRIVATE_KEY}`], // Add your private key
      chainId: 12345 // Replace with actual Monad chain ID
    },
    sepolia: {
      url: process.env.SEPOLIA_RPC || "https://rpc.sepolia.org",
      accounts: [`0x${process.env.PRIVATE_KEY}`],
    }
  },
  etherscan: {
    apiKey: {
      monad: "YOUR_ETHERSCAN_API_KEY", // Replace with actual key
    }
  }
};