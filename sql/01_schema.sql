IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'audit')
    EXEC('CREATE SCHEMA audit');
GO
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'stage')
    EXEC('CREATE SCHEMA stage');
GO
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'core')
    EXEC('CREATE SCHEMA core');
GO
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'ml')
    EXEC('CREATE SCHEMA ml');
GO
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name = 'bi')
    EXEC('CREATE SCHEMA bi');
GO

IF OBJECT_ID('audit.pipeline_run', 'U') IS NULL
BEGIN
    CREATE TABLE audit.pipeline_run (
        pipeline_run_id INT IDENTITY(1,1) PRIMARY KEY,
        pipeline_name NVARCHAR(100) NOT NULL,
        run_mode NVARCHAR(30) NOT NULL,
        status NVARCHAR(20) NOT NULL,
        message NVARCHAR(4000) NULL,
        started_at_utc DATETIME2 NOT NULL,
        completed_at_utc DATETIME2 NULL
    );
END;
GO

IF OBJECT_ID('core.dim_driver', 'U') IS NULL
BEGIN
    CREATE TABLE core.dim_driver (
        driver_id NVARCHAR(100) NOT NULL PRIMARY KEY,
        permanent_number NVARCHAR(20) NULL,
        driver_code NVARCHAR(10) NULL,
        given_name NVARCHAR(100) NOT NULL,
        family_name NVARCHAR(100) NOT NULL,
        date_of_birth DATE NULL,
        nationality NVARCHAR(100) NULL,
        source_updated_at DATETIME2 NOT NULL
    );
END;
GO

IF OBJECT_ID('stage.dim_driver', 'U') IS NULL
BEGIN
    SELECT TOP 0 *
    INTO stage.dim_driver
    FROM core.dim_driver;
END;
GO

IF OBJECT_ID('core.dim_constructor', 'U') IS NULL
BEGIN
    CREATE TABLE core.dim_constructor (
        constructor_id NVARCHAR(100) NOT NULL PRIMARY KEY,
        constructor_name NVARCHAR(150) NOT NULL,
        constructor_nationality NVARCHAR(100) NULL,
        source_updated_at DATETIME2 NOT NULL
    );
END;
GO

IF OBJECT_ID('stage.dim_constructor', 'U') IS NULL
BEGIN
    SELECT TOP 0 *
    INTO stage.dim_constructor
    FROM core.dim_constructor;
END;
GO

IF OBJECT_ID('core.dim_race', 'U') IS NULL
BEGIN
    CREATE TABLE core.dim_race (
        race_id NVARCHAR(50) NOT NULL PRIMARY KEY,
        season INT NOT NULL,
        round_number INT NOT NULL,
        race_name NVARCHAR(200) NOT NULL,
        race_date DATE NOT NULL,
        race_time_utc NVARCHAR(20) NULL,
        circuit_id NVARCHAR(100) NULL,
        circuit_name NVARCHAR(200) NULL,
        locality NVARCHAR(100) NULL,
        country NVARCHAR(100) NULL,
        source_updated_at DATETIME2 NOT NULL,
        CONSTRAINT uq_dim_race UNIQUE (season, round_number)
    );
END;
GO

IF OBJECT_ID('stage.dim_race', 'U') IS NULL
BEGIN
    SELECT TOP 0 *
    INTO stage.dim_race
    FROM core.dim_race;
END;
GO

IF OBJECT_ID('core.fact_result', 'U') IS NULL
BEGIN
    CREATE TABLE core.fact_result (
        result_id NVARCHAR(100) NOT NULL PRIMARY KEY,
        race_id NVARCHAR(50) NOT NULL,
        season INT NOT NULL,
        round_number INT NOT NULL,
        driver_id NVARCHAR(100) NOT NULL,
        constructor_id NVARCHAR(100) NOT NULL,
        grid_position INT NULL,
        finish_position INT NULL,
        finish_position_text NVARCHAR(20) NULL,
        points DECIMAL(9,2) NULL,
        laps INT NULL,
        status NVARCHAR(100) NULL,
        fastest_lap_rank INT NULL,
        fastest_lap_number INT NULL,
        fastest_lap_time NVARCHAR(20) NULL,
        average_speed DECIMAL(9,3) NULL,
        average_speed_units NVARCHAR(20) NULL,
        source_updated_at DATETIME2 NOT NULL,
        CONSTRAINT fk_fact_result_race FOREIGN KEY (race_id) REFERENCES core.dim_race (race_id),
        CONSTRAINT fk_fact_result_driver FOREIGN KEY (driver_id) REFERENCES core.dim_driver (driver_id),
        CONSTRAINT fk_fact_result_constructor FOREIGN KEY (constructor_id) REFERENCES core.dim_constructor (constructor_id)
    );
END;
GO

IF OBJECT_ID('stage.fact_result', 'U') IS NULL
BEGIN
    SELECT TOP 0 *
    INTO stage.fact_result
    FROM core.fact_result;
END;
GO

IF OBJECT_ID('core.fact_driver_standing', 'U') IS NULL
BEGIN
    CREATE TABLE core.fact_driver_standing (
        standing_id NVARCHAR(100) NOT NULL PRIMARY KEY,
        season INT NOT NULL,
        driver_id NVARCHAR(100) NOT NULL,
        constructor_id NVARCHAR(100) NULL,
        championship_position INT NOT NULL,
        points DECIMAL(9,2) NOT NULL,
        wins INT NOT NULL,
        source_updated_at DATETIME2 NOT NULL,
        CONSTRAINT fk_driver_standing_driver FOREIGN KEY (driver_id) REFERENCES core.dim_driver (driver_id),
        CONSTRAINT fk_driver_standing_constructor FOREIGN KEY (constructor_id) REFERENCES core.dim_constructor (constructor_id)
    );
END;
GO

IF OBJECT_ID('stage.fact_driver_standing', 'U') IS NULL
BEGIN
    SELECT TOP 0 *
    INTO stage.fact_driver_standing
    FROM core.fact_driver_standing;
END;
GO

IF OBJECT_ID('core.fact_constructor_standing', 'U') IS NULL
BEGIN
    CREATE TABLE core.fact_constructor_standing (
        standing_id NVARCHAR(100) NOT NULL PRIMARY KEY,
        season INT NOT NULL,
        constructor_id NVARCHAR(100) NOT NULL,
        championship_position INT NOT NULL,
        points DECIMAL(9,2) NOT NULL,
        wins INT NOT NULL,
        source_updated_at DATETIME2 NOT NULL,
        CONSTRAINT fk_constructor_standing_constructor FOREIGN KEY (constructor_id) REFERENCES core.dim_constructor (constructor_id)
    );
END;
GO

IF OBJECT_ID('stage.fact_constructor_standing', 'U') IS NULL
BEGIN
    SELECT TOP 0 *
    INTO stage.fact_constructor_standing
    FROM core.fact_constructor_standing;
END;
GO

IF OBJECT_ID('ml.race_predictions', 'U') IS NULL
BEGIN
    CREATE TABLE ml.race_predictions (
        prediction_id NVARCHAR(100) NOT NULL PRIMARY KEY,
        race_id NVARCHAR(50) NOT NULL,
        driver_id NVARCHAR(100) NOT NULL,
        predicted_position INT NULL,
        predicted_points DECIMAL(9,2) NULL,
        model_version NVARCHAR(100) NOT NULL,
        prediction_generated_at DATETIME2 NOT NULL
    );
END;
GO
