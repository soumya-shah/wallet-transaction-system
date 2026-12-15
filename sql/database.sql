
use wallet_management;


drop table if exists fraud_alerts;
drop table if exists transactions;
drop table if exists wallets;
drop table if exists users;



CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    phone_number VARCHAR(15) UNIQUE not NULL,
    is_active BOOLEAN DEFAULT TRUE not null ,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP not null,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP not NULL
);

INSERT INTO users
(full_name, email, password_hash, phone_number)
VALUES
('Soumya Shah', 'soumya@gmail.com', 'dummy_hash_001', '9876543210'),
('Rahul Sharma', 'rahul@gmail.com', 'dummy_hash_002', '9876543211'),
('Aisha Mehta', 'aisha@gmail.com', 'dummy_hash_003', '9876543212');

create table wallets(
    wallet_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT  NOT NULL UNIQUE ,
    balance DECIMAL(15,2) NOT NULL DEFAULT 0.00,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    CHECK(balance >=0)
);

CREATE TABLE transactions (
    transaction_id INT PRIMARY KEY AUTO_INCREMENT,
    initiated_by INT NOT NULL,
    source_wallet_id INT NULL,
    destination_wallet_id INT NOT NULL,
    transaction_type ENUM('ADD_MONEY', 'TRANSFER') NOT NULL,
    amount DECIMAL(15, 2) NOT NULL,
    status ENUM('PENDING', 'SUCCESS', 'FAILED') NOT NULL DEFAULT 'PENDING',
    idempotency_key VARCHAR(64) NOT NULL,
    description VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP NOT NULL,
    FOREIGN KEY (initiated_by) REFERENCES users(user_id),
    FOREIGN KEY (source_wallet_id) REFERENCES wallets(wallet_id),
    FOREIGN KEY (destination_wallet_id) REFERENCES wallets(wallet_id),
    CHECK(amount>0),
    CHECK (
        (transaction_type = 'ADD_MONEY' AND source_wallet_id IS NULL)
        OR
        (transaction_type = 'TRANSFER'
            AND source_wallet_id IS NOT NULL
            AND source_wallet_id <> destination_wallet_id)
    ),
    UNIQUE KEY  (initiated_by, idempotency_key),
    INDEX (source_wallet_id, created_at),
    INDEX (destination_wallet_id, created_at),
    INDEX (status, created_at)
);



create table fraud_alerts(
    alert_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL ,
    transaction_id INT,
    alert_type VARCHAR(50) NOT NULL,
    description VARCHAR(255),
    severity ENUM("LOW","MEDIUM","HIGH") DEFAULT "MEDIUM" NOT NULL,
    status ENUM("OPEN","REVIEWED","DISMISSED") DEFAULT "OPEN" NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP NOT NULL,
    FOREIGN KEY(user_id) REFERENCES users(user_id),
    FOREIGN KEY(transaction_id) REFERENCES transactions(transaction_id),
    INDEX idx_alert_status_created (status, created_at)
);


DESCRIBE users;
SHOW CREATE TABLE users;

DESCRIBE wallets;
SHOW CREATE TABLE wallets;


DESCRIBE transactions;
SHOW CREATE TABLE transactions;


DESCRIBE fraud_alerts;
SHOW CREATE TABLE fraud_alerts;

show INDEX from fraud_alerts;


select * from users;
select * from wallets;
select * from transactions;
select * from fraud_alerts;










