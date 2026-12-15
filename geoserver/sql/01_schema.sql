-- Air-quality sensor network: physical schema (PostgreSQL 16 + PostGIS 3)
-- All geometries are stored in ETRS89 / UTM zone 30N (EPSG:25830), so lengths,
-- areas and distances come out in metres. The API transforms to WGS84 (4326) for web maps.

CREATE EXTENSION IF NOT EXISTS postgis;

DROP TABLE IF EXISTS measurement, sensor, pollutant, station, road, green_area, district CASCADE;

-- Administrative areas -------------------------------------------------------
CREATE TABLE district (
    district_id  integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name         varchar(60) NOT NULL UNIQUE,
    population   integer     NOT NULL CHECK (population >= 0),
    geom         geometry(MultiPolygon, 25830) NOT NULL CHECK (ST_IsValid(geom))
);

-- Monitoring stations ---------------------------------------------------------
-- There is deliberately no district_id column: the district of a station is
-- *derived* from its location (ST_Contains). Storing it as well would be
-- redundant and could become inconsistent (a transitive dependency through geom).
CREATE TABLE station (
    station_id   integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code         varchar(10) NOT NULL UNIQUE,          -- natural key, e.g. CS-01
    name         varchar(80) NOT NULL,
    installed_on date        NOT NULL,
    active       boolean     NOT NULL DEFAULT true,
    geom         geometry(Point, 25830) NOT NULL
);

-- Lookup table: one row per pollutant, referenced by code ----------------------
CREATE TABLE pollutant (
    code          varchar(6)  PRIMARY KEY,
    name          varchar(60) NOT NULL,
    unit          varchar(10) NOT NULL,
    who_24h_limit numeric(6,1) NOT NULL CHECK (who_24h_limit > 0)  -- WHO 2021 air-quality guideline
);

-- A sensor measures one pollutant at one station --------------------------------
CREATE TABLE sensor (
    sensor_id      integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    station_id     integer     NOT NULL REFERENCES station ON DELETE CASCADE,
    pollutant_code varchar(6)  NOT NULL REFERENCES pollutant ON UPDATE CASCADE,
    model          varchar(40) NOT NULL,
    UNIQUE (station_id, pollutant_code)   -- at most one sensor per pollutant per station
);

-- Time series: weak entity identified by (sensor, time) ------------------------
CREATE TABLE measurement (
    sensor_id    integer     NOT NULL REFERENCES sensor ON DELETE CASCADE,
    measured_at  timestamptz NOT NULL,
    value        numeric(7,1) NOT NULL CHECK (value >= 0),
    PRIMARY KEY (sensor_id, measured_at)
);

-- Context layers --------------------------------------------------------------
CREATE TABLE road (
    road_id    integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name       varchar(80) NOT NULL,
    road_class varchar(12) NOT NULL CHECK (road_class IN ('primary', 'secondary', 'residential')),
    geom       geometry(LineString, 25830) NOT NULL
);

CREATE TABLE green_area (
    green_area_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name          varchar(80) NOT NULL,
    geom          geometry(Polygon, 25830) NOT NULL CHECK (ST_IsValid(geom))
);

-- Indexes ---------------------------------------------------------------------
-- GiST indexes make spatial predicates (ST_Intersects, ST_DWithin, <->) use a bounding-box tree.
CREATE INDEX district_geom_gix   ON district   USING gist (geom);
CREATE INDEX station_geom_gix    ON station    USING gist (geom);
CREATE INDEX road_geom_gix       ON road       USING gist (geom);
CREATE INDEX green_area_geom_gix ON green_area USING gist (geom);
-- The primary key of measurement already indexes (sensor_id, measured_at).
-- A BRIN index is tiny and fits append-only time series queried by time range.
CREATE INDEX measurement_time_brin ON measurement USING brin (measured_at);
