-- Reusable objects that the API and QGIS read from.

-- Latest reading of every sensor, with its station and WHO limit.
CREATE OR REPLACE VIEW v_latest_reading AS
SELECT DISTINCT ON (se.sensor_id)
       st.station_id, st.code AS station_code, se.pollutant_code,
       m.measured_at, m.value, p.unit,
       m.value > p.who_24h_limit AS above_who_limit,
       st.geom
FROM sensor se
JOIN station st      ON st.station_id = se.station_id
JOIN pollutant p     ON p.code = se.pollutant_code
JOIN measurement m   ON m.sensor_id = se.sensor_id
ORDER BY se.sensor_id, m.measured_at DESC;

-- Daily means per station and pollutant (a materialised view: computed once, refreshed on demand).
DROP MATERIALIZED VIEW IF EXISTS mv_daily_mean;
CREATE MATERIALIZED VIEW mv_daily_mean AS
SELECT se.station_id, se.pollutant_code,
       (m.measured_at AT TIME ZONE 'Europe/Madrid')::date AS day,
       round(avg(m.value), 1) AS mean_value,
       count(*) AS n_readings
FROM measurement m
JOIN sensor se USING (sensor_id)
GROUP BY 1, 2, 3;
CREATE UNIQUE INDEX ON mv_daily_mean (station_id, pollutant_code, day);

-- Stations within a radius (metres) of a WGS84 point, nearest first.
CREATE OR REPLACE FUNCTION stations_near(lon double precision, lat double precision, radius_m double precision)
RETURNS TABLE (station_id integer, code varchar, distance_m double precision)
LANGUAGE sql STABLE AS $$
    WITH q AS (SELECT ST_Transform(ST_SetSRID(ST_MakePoint(lon, lat), 4326), 25830) AS g)
    SELECT s.station_id, s.code, round(ST_Distance(s.geom, q.g)::numeric, 1)::double precision
    FROM station s, q
    WHERE ST_DWithin(s.geom, q.g, radius_m)
    ORDER BY s.geom <-> q.g;
$$;
