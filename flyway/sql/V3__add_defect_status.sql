ALTER TABLE public.defect_detections
    ADD COLUMN status VARCHAR(16) NOT NULL DEFAULT 'new'
    CHECK (status IN ('new', 'confirmed', 'rejected'));
