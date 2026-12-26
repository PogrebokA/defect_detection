-- Equivalent to legacy revision de7ff5150a04.
CREATE TABLE public.defect_detections (
    id SERIAL PRIMARY KEY,
    image_filename VARCHAR(255) NOT NULL,
    defect_class VARCHAR(100) NOT NULL,
    confidence DOUBLE PRECISION NOT NULL,
    bbox_x DOUBLE PRECISION,
    bbox_y DOUBLE PRECISION,
    bbox_w DOUBLE PRECISION,
    bbox_h DOUBLE PRECISION,
    comment TEXT,
    detected_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX ix_defect_detections_defect_class ON public.defect_detections (defect_class);
CREATE INDEX ix_defect_detections_id ON public.defect_detections (id);
