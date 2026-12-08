-- Additive migration for existing FitZone installations.
-- Run once against the existing database before deploying the updated app.
-- This preserves all existing leads and adds storage for optional UTM details.
ALTER TABLE leads ADD COLUMN IF NOT EXISTS utm_data TEXT;
