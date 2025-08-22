-- Database Migration for Enhanced Donation System
-- Run this after the initial db_setup.sql

-- Add new fields to donor_acceptances table
ALTER TABLE donor_acceptances 
ADD COLUMN units_donated INT NULL COMMENT 'How many units this donor actually donated',
ADD COLUMN completed_at DATETIME NULL COMMENT 'When hospital marked as completed';

-- Update existing records to have default values
UPDATE donor_acceptances SET units_donated = 0 WHERE units_donated IS NULL;
UPDATE donor_acceptances SET completed_at = accepted_at WHERE completed_at IS NULL AND status = 'completed';

-- Add index for better performance
CREATE INDEX idx_donor_acceptances_status ON donor_acceptances(status);
CREATE INDEX idx_donor_acceptances_request ON donor_acceptances(request_id);

