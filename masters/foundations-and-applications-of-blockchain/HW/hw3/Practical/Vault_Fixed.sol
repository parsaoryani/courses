// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract SimpleERC20 {
    address public admin;
    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;
    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);

    constructor() {
        admin = msg.sender;
    }

    modifier onlyAdmin() {
        require(msg.sender == admin, "Only admin can call this function !");
        _;
    }

    function mint(address to, uint256 amount) external onlyAdmin {
        balanceOf[to] += amount;
        emit Transfer(address(0), to, amount);
    }

    function approve(address spender, uint256 amount) external returns (bool) {
        allowance[msg.sender][spender] = amount;
        emit Approval(msg.sender, spender, amount);
        return true;
    }

    function transfer(address to, uint256 amount) external returns (bool) {
        require(balanceOf[msg.sender] >= amount, "Insufficient balance !");
        balanceOf[msg.sender] -= amount;
        balanceOf[to] += amount;
        emit Transfer(msg.sender, to, amount);
        return true;
    }

    function transferFrom(address from, address to, uint256 amount) external returns (bool) {
        require(balanceOf[from] >= amount, "Insufficient balance !");
        require(allowance[from][msg.sender] >= amount, "Insufficient allowance !");
        balanceOf[from] -= amount;
        balanceOf[to] += amount;
        allowance[from][msg.sender] -= amount;
        emit Transfer(from, to, amount);
        return true;
    }
}

contract TheVaultFixed {
    SimpleERC20 public immutable depositToken;
    mapping(address => uint256) public shareBalance;
    uint256 public totalShares;
    uint256 public managedAssets; 

    constructor(address _depositToken) {
        depositToken = SimpleERC20(_depositToken);
    }

    function deposit(uint256 amount) external returns (uint256 shares) {
        require(amount > 0, "Amount must be > 0");
        shares = totalShares == 0
            ? amount
            : (amount * totalShares) / managedAssets;
        require(shares > 0, "Zero shares minted");
        require(depositToken.transferFrom(msg.sender, address(this), amount));
        managedAssets += amount;
        shareBalance[msg.sender] += shares;
        totalShares += shares;
    }

    function withdraw(uint256 shares) external returns (uint256 amount) {
        require(shares > 0 && shareBalance[msg.sender] >= shares,
            "Invalid share amount");
        amount = (shares * managedAssets) / totalShares;
        shareBalance[msg.sender] -= shares;
        totalShares -= shares;
        managedAssets -= amount;
        require(depositToken.transfer(msg.sender, amount));
    }
}
