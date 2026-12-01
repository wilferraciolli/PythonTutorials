CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    external_user_id TEXT UNIQUE,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    created_date TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS user_roles (
    user_id TEXT NOT NULL,
    role_id TEXT NOT NULL,
    PRIMARY KEY (user_id, role_id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- One row per user with their roles comma-joined; wiltech-labs-auth's
-- get_caller reads this view (id, external_user_id, role_ids).
CREATE VIEW IF NOT EXISTS user_detail_view AS
SELECT
    u.id, u.external_user_id, u.name, u.email, u.created_date,
    COALESCE(GROUP_CONCAT(r.role_id), '') AS role_ids
FROM users u
LEFT JOIN user_roles r ON r.user_id = u.id
GROUP BY u.id;
