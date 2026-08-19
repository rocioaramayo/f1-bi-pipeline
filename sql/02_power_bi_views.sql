CREATE OR ALTER VIEW bi.vw_driver_performance
AS
SELECT
    r.season,
    r.round_number,
    r.race_name,
    d.driver_id,
    CONCAT(d.given_name, ' ', d.family_name) AS driver_name,
    c.constructor_name,
    fr.grid_position,
    fr.finish_position,
    fr.points,
    fr.status,
    fr.fastest_lap_rank
FROM core.fact_result fr
INNER JOIN core.dim_race r ON r.race_id = fr.race_id
INNER JOIN core.dim_driver d ON d.driver_id = fr.driver_id
INNER JOIN core.dim_constructor c ON c.constructor_id = fr.constructor_id;
GO

CREATE OR ALTER VIEW bi.vw_season_points
AS
SELECT
    season,
    driver_id,
    constructor_id,
    SUM(points) AS total_points,
    COUNT(*) AS races_count,
    SUM(CASE WHEN finish_position = 1 THEN 1 ELSE 0 END) AS wins,
    SUM(CASE WHEN finish_position BETWEEN 1 AND 3 THEN 1 ELSE 0 END) AS podiums
FROM core.fact_result
GROUP BY season, driver_id, constructor_id;
GO

CREATE OR ALTER VIEW bi.vw_constructor_trend
AS
SELECT
    fcs.season,
    c.constructor_name,
    fcs.championship_position,
    fcs.points,
    fcs.wins
FROM core.fact_constructor_standing fcs
INNER JOIN core.dim_constructor c ON c.constructor_id = fcs.constructor_id;
GO

CREATE OR ALTER VIEW bi.vw_podiums
AS
SELECT
    r.season,
    r.race_name,
    CONCAT(d.given_name, ' ', d.family_name) AS driver_name,
    c.constructor_name,
    fr.finish_position,
    fr.points
FROM core.fact_result fr
INNER JOIN core.dim_race r ON r.race_id = fr.race_id
INNER JOIN core.dim_driver d ON d.driver_id = fr.driver_id
INNER JOIN core.dim_constructor c ON c.constructor_id = fr.constructor_id
WHERE fr.finish_position BETWEEN 1 AND 3;
GO

CREATE OR ALTER VIEW bi.vw_prediction_accuracy
AS
SELECT
    r.season,
    r.race_name,
    CONCAT(d.given_name, ' ', d.family_name) AS driver_name,
    p.model_version,
    p.predicted_position,
    p.predicted_points,
    fr.finish_position AS actual_position,
    fr.points AS actual_points,
    ABS(COALESCE(p.predicted_position, 0) - COALESCE(fr.finish_position, 0)) AS absolute_position_error,
    ABS(COALESCE(p.predicted_points, 0) - COALESCE(fr.points, 0)) AS absolute_points_error
FROM ml.race_predictions p
INNER JOIN core.fact_result fr
    ON fr.race_id = p.race_id
   AND fr.driver_id = p.driver_id
INNER JOIN core.dim_race r ON r.race_id = p.race_id
INNER JOIN core.dim_driver d ON d.driver_id = p.driver_id;
GO
