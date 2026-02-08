const hre = require("hardhat");

async function main() {
  console.log("Deploying contracts to Monad...");

  // Get the contract factory
  const SimpleToken = await hre.ethers.getContractFactory("SimpleToken");
  
  // Deploy the contract
  const simpleToken = await SimpleToken.deploy(
    "My Token",      // name
    "MTK",           // symbol
    18,              // decimals
    hre.ethers.parseEther("1000000") // initial supply (1M tokens)
  );

  await simpleToken.waitForDeployment();
  
  console.log(`SimpleToken deployed to: ${simpleToken.target}`);
  
  // Verify the contract (optional)
  try {
    await hre.run("verify:verify", {
      address: simpleToken.target,
      constructorArguments: [
        "My Token",
        "MTK",
        18,
        hre.ethers.parseEther("1000000")
      ],
    });
  } catch (error) {
    console.log("Verification failed:", error);
  }
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });