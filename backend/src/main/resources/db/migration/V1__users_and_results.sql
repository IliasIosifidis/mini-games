CREATE TABLE users (
    id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    provider         VARCHAR(32)  NOT NULL,          -- 'github', 'google'
    provider_subject VARCHAR(255) NOT NULL,          -- the provider's stable user id
    display_name     VARCHAR(255),
    created_at       TIMESTAMPTZ  NOT NULL DEFAULT now(),
    last_login_at    TIMESTAMPTZ  NOT NULL DEFAULT now(),
    CONSTRAINT uq_users_provider_subject UNIQUE (provider, provider_subject)
);

CREATE TABLE game_results (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id       UUID         NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    game_id       VARCHAR(64)  NOT NULL,
    outcome       VARCHAR(64)  NOT NULL,
    confidence    DOUBLE PRECISION NOT NULL,
    model_version VARCHAR(32)  NOT NULL,
    features      JSONB        NOT NULL,
    created_at    TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE INDEX ix_game_results_user_created ON game_results (user_id, created_at DESC);