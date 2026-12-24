CREATE TABLE IF NOT EXISTS blocks (
    block          VARCHAR(10)  NOT NULL,
    street         VARCHAR(100) NOT NULL,
    town           VARCHAR(50),
    year_completed INTEGER,
    lat            DOUBLE PRECISION,
    lon            DOUBLE PRECISION,
    PRIMARY KEY (block, street)
);

CREATE TABLE IF NOT EXISTS reports (
    id            SERIAL PRIMARY KEY,
    block         VARCHAR(10)  NOT NULL,
    street        VARCHAR(100) NOT NULL,
    location_note VARCHAR(200),
    defect_type   VARCHAR(20)  NOT NULL,
    confidence    REAL         NOT NULL,
    priority      VARCHAR(20)  NOT NULL,
    status        VARCHAR(10)  NOT NULL DEFAULT 'open',
    created_at    TIMESTAMP    NOT NULL DEFAULT NOW(),
    fixed_at      TIMESTAMP,
    FOREIGN KEY (block, street) REFERENCES blocks (block, street)
);