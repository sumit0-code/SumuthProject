-- Users table (for students and admins)
IF OBJECT_ID(N'dbo.users', N'U') IS NULL
BEGIN
CREATE TABLE dbo.users (
    id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(255) NOT NULL,
    email NVARCHAR(255) UNIQUE NOT NULL,
    password NVARCHAR(255) NOT NULL,
    role NVARCHAR(20) CHECK(role IN ('student', 'admin')) NOT NULL,
    department NVARCHAR(255),
    year NVARCHAR(50),
    created_at DATETIME2 DEFAULT SYSUTCDATETIME()
-- Events table
IF OBJECT_ID(N'dbo.events', N'U') IS NULL
BEGIN
CREATE TABLE dbo.events (
    id INT IDENTITY(1,1) PRIMARY KEY,
    title NVARCHAR(255) NOT NULL,
    description NVARCHAR(MAX),
    date_time DATETIME2 NOT NULL,
    venue NVARCHAR(255) NOT NULL,
    category NVARCHAR(100),
    max_participants INT,
    status NVARCHAR(50) DEFAULT 'open', -- open, closed, cancelled
    created_at DATETIME2 DEFAULT SYSUTCDATETIME()
);
END;

-- Registrations table
IF OBJECT_ID(N'dbo.registrations', N'U') IS NULL
BEGIN
CREATE TABLE dbo.registrations (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL,
    event_id INT NOT NULL,
    registration_date DATETIME2 DEFAULT SYSUTCDATETIME(),
    FOREIGN KEY (user_id) REFERENCES dbo.users(id),
    FOREIGN KEY (event_id) REFERENCES dbo.events(id),
    CONSTRAINT UQ_registrations_user_event UNIQUE(user_id, event_id)
);
END;
