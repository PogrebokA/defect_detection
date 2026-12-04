--
-- PostgreSQL database dump
--

\restrict 4AjKTIkxvnZILgMHQQkfbTrcf4BXfS6qqbIJ7nxjW1pXb9ODptT6NhM5iTwLavV

-- Dumped from database version 19.0
-- Dumped by pg_dump version 19.0

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: alembic_version; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.alembic_version (
    version_num character varying(32) NOT NULL
);


--
-- Name: defect_detections; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.defect_detections (
    id integer NOT NULL,
    image_filename character varying(255) NOT NULL,
    defect_class character varying(100) NOT NULL,
    confidence double precision NOT NULL,
    bbox_x double precision,
    bbox_y double precision,
    bbox_w double precision,
    bbox_h double precision,
    comment text,
    detected_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: defect_detections_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.defect_detections_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: defect_detections_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.defect_detections_id_seq OWNED BY public.defect_detections.id;


--
-- Name: defect_detections id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.defect_detections ALTER COLUMN id SET DEFAULT nextval('public.defect_detections_id_seq'::regclass);


--
-- Data for Name: alembic_version; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.alembic_version (version_num) FROM stdin;
de7ff5150a04
\.


--
-- Data for Name: defect_detections; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.defect_detections (id, image_filename, defect_class, confidence, bbox_x, bbox_y, bbox_w, bbox_h, comment, detected_at) FROM stdin;
1	steel_001.jpg	scratches	0.94	120.5	45	80	30	тест	2026-12-03 08:51:37.672535+05
2	steel_002.jpg	crack	0.88	10	20	15	40	повторная проверка 04.12	2026-12-04 16:51:48.99737+05
\.


--
-- Name: defect_detections_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.defect_detections_id_seq', 2, true);


--
-- Name: alembic_version alembic_version_pkc; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.alembic_version
    ADD CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num);


--
-- Name: defect_detections defect_detections_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.defect_detections
    ADD CONSTRAINT defect_detections_pkey PRIMARY KEY (id);


--
-- Name: ix_defect_detections_defect_class; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_defect_detections_defect_class ON public.defect_detections USING btree (defect_class);


--
-- Name: ix_defect_detections_id; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_defect_detections_id ON public.defect_detections USING btree (id);


--
-- PostgreSQL database dump complete
--

\unrestrict 4AjKTIkxvnZILgMHQQkfbTrcf4BXfS6qqbIJ7nxjW1pXb9ODptT6NhM5iTwLavV

