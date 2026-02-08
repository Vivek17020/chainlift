// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title Simple Governance Contract
 * @dev A basic governance contract for voting and proposal management
 */
contract SimpleGovernance {
    struct Proposal {
        uint256 id;
        string description;
        uint256 voteCount;
        uint256 endTime;
        bool executed;
        address proposer;
    }

    struct Vote {
        bool hasVoted;
        bool support;
    }

    mapping(uint256 => Proposal) public proposals;
    mapping(uint256 => mapping(address => Vote)) public votes;
    mapping(address => uint256) public votingPower;
    
    uint256 public proposalCount;
    address public owner;
    uint256 public votingPeriod; // Duration of voting in seconds

    event ProposalCreated(uint256 indexed id, string description, address proposer);
    event Voted(uint256 indexed proposalId, address voter, bool support);
    event ProposalExecuted(uint256 indexed id);

    modifier onlyOwner() {
        require(msg.sender == owner, "Not the owner");
        _;
    }

    modifier proposalExists(uint256 proposalId) {
        require(proposalId <= proposalCount && proposalId > 0, "Proposal does not exist");
        _;
    }

    modifier votingPeriodActive(uint256 proposalId) {
        require(block.timestamp <= proposals[proposalId].endTime, "Voting period has ended");
        require(!proposals[proposalId].executed, "Proposal already executed");
        _;
    }

    constructor(uint256 _votingPeriod) {
        owner = msg.sender;
        votingPeriod = _votingPeriod; // Voting period in seconds
    }

    /**
     * @notice Give voting power to an address
     * @param to Address to give voting power to
     * @param amount Amount of voting power to give
     */
    function setVotingPower(address to, uint256 amount) external onlyOwner {
        votingPower[to] = amount;
    }

    /**
     * @notice Create a new proposal
     * @param description Description of the proposal
     */
    function createProposal(string memory description) external returns (uint256) {
        require(bytes(description).length > 0, "Description cannot be empty");

        proposalCount++;
        uint256 proposalId = proposalCount;

        proposals[proposalId] = Proposal({
            id: proposalId,
            description: description,
            voteCount: 0,
            endTime: block.timestamp + votingPeriod,
            executed: false,
            proposer: msg.sender
        });

        emit ProposalCreated(proposalId, description, msg.sender);

        return proposalId;
    }

    /**
     * @notice Vote on a proposal
     * @param proposalId ID of the proposal to vote on
     * @param support Whether to support the proposal
     */
    function castVote(uint256 proposalId, bool support) 
        external 
        proposalExists(proposalId) 
        votingPeriodActive(proposalId) 
    {
        require(votingPower[msg.sender] > 0, "No voting power");
        require(!votes[proposalId][msg.sender].hasVoted, "Already voted");

        votes[proposalId][msg.sender] = Vote({
            hasVoted: true,
            support: support
        });

        if (support) {
            proposals[proposalId].voteCount += votingPower[msg.sender];
        } else {
            proposals[proposalId].voteCount -= votingPower[msg.sender];
        }

        emit Voted(proposalId, msg.sender, support);
    }

    /**
     * @notice Execute a proposal after voting period ends
     * @param proposalId ID of the proposal to execute
     */
    function executeProposal(uint256 proposalId) external proposalExists(proposalId) {
        require(block.timestamp > proposals[proposalId].endTime, "Voting period not ended");
        require(!proposals[proposalId].executed, "Proposal already executed");

        // Simple majority wins
        require(proposals[proposalId].voteCount > 0, "Proposal did not pass");

        proposals[proposalId].executed = true;
        emit ProposalExecuted(proposalId);
    }

    /**
     * @notice Get proposal details
     * @param proposalId ID of the proposal
     */
    function getProposal(uint256 proposalId) external view returns (
        uint256 id,
        string memory description,
        uint256 voteCount,
        uint256 endTime,
        bool executed,
        address proposer
    ) {
        Proposal memory proposal = proposals[proposalId];
        return (
            proposal.id,
            proposal.description,
            proposal.voteCount,
            proposal.endTime,
            proposal.executed,
            proposal.proposer
        );
    }
}