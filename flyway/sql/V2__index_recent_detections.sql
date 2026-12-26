-- The primary key already indexes id.
DROP INDEX public.ix_defect_detections_id;
CREATE INDEX ix_defect_detections_detected_at ON public.defect_detections (detected_at DESC);
