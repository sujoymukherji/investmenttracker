ALTER TABLE users ADD COLUMN IF NOT EXISTS profile_name VARCHAR;

UPDATE users
SET profile_name = email
WHERE profile_name IS NULL;

CREATE UNIQUE INDEX IF NOT EXISTS idx_users_profile_name ON users(profile_name);
