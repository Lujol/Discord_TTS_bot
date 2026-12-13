
CREATE TABLE IF NOT EXISTS tts_channel (
    channel_id  INTEGER PRIMARY KEY,
    guild_id    INTEGER NOT NULL,
    created_at  INTEGER NOT NULL DEFAULT (unixepoch())
) STRICT;

CREATE TABLE IF NOT EXISTS user_settings (
    guild_id    INTEGER NOT NULL,
    user_id     INTEGER NOT NULL,
    language    TEXT    NOT NULL DEFAULT 'ko-KR',
    gender      TEXT    NOT NULL DEFAULT 'neutral',
    type        TEXT    NOT NULL DEFAULT 'default',
    voice       TEXT,                       -- google voice_id 또는 custom voice_id
    speed       REAL    NOT NULL DEFAULT 1.0,
    PRIMARY KEY (guild_id, user_id)
) STRICT;

CREATE TABLE IF NOT EXISTS custom_voice (
    id          INTEGER PRIMARY KEY,
    guild_id    INTEGER NOT NULL,
    label       TEXT    NOT NULL,
    voice_id    TEXT    NOT NULL,           -- ElevenLabs voice id
    model       TEXT    NOT NULL,
    provider    TEXT    NOT NULL DEFAULT 'elevenlabs',
    created_by  INTEGER,                    -- 학습시킨 유저 (기존 데이터는 NULL)
    created_at  INTEGER NOT NULL DEFAULT (unixepoch()),
    UNIQUE (guild_id, label)
) STRICT;

CREATE TABLE IF NOT EXISTS google_voice (
    voice_id    TEXT    PRIMARY KEY,        -- Google TTS voice name (ko-KR-Standard-A)
    label       TEXT    NOT NULL,           -- 화면에 보여줄 이름 (여성 1)
    language    TEXT    NOT NULL DEFAULT 'ko-KR',
    gender      TEXT    NOT NULL,
    model       TEXT    NOT NULL           -- Standard / Wavenet / Neural2 / Chirp3-HD
) STRICT;

CREATE TABLE IF NOT EXISTS party (
    id          INTEGER PRIMARY KEY,
    guild_id    INTEGER NOT NULL,
    channel_id  INTEGER NOT NULL,
    message_id  INTEGER UNIQUE,             -- 메시지를 보낸 뒤 채움 (persistent view 복구용)
    leader_id   INTEGER NOT NULL,
    game        TEXT    NOT NULL,
    max_person  INTEGER NOT NULL,
    start_at    INTEGER NOT NULL,
    detail      TEXT,
    status      TEXT    NOT NULL DEFAULT 'open',   -- open / disbanded / close
    created_at  INTEGER NOT NULL DEFAULT (unixepoch())
) STRICT;

CREATE TABLE IF NOT EXISTS party_member (
    party_id    INTEGER NOT NULL REFERENCES party(id) ON DELETE CASCADE,
    user_id     INTEGER NOT NULL,
    joined_at   INTEGER NOT NULL DEFAULT (unixepoch()),
    PRIMARY KEY (party_id, user_id)
) STRICT;


CREATE TABLE IF NOT EXISTS recording (
    id          INTEGER PRIMARY KEY,
    user_id     INTEGER NOT NULL,
    file_name   TEXT    NOT NULL UNIQUE,    -- lu_jol_2773..._1766008952.wav
    duration    REAL    NOT NULL,           -- 초
    created_at  INTEGER NOT NULL DEFAULT (unixepoch())
) STRICT;

CREATE INDEX IF NOT EXISTS idx_recording_user ON recording (user_id, created_at);


-- ============================================================
-- 고정 데이터: Google 목소리 목록 (기존 google_voice_list.json)
-- 앱 시작마다 실행됨. 이 목록을 수정하면 다음 시작 때 DB에 반영됨.
-- ============================================================
INSERT INTO google_voice (voice_id, label, gender, model) VALUES
    ('ko-KR-Chirp3-HD-Achernar', '여성 3', 'female', 'Chirp3-HD'),
    ('ko-KR-Chirp3-HD-Aoede',    '여성 4', 'female', 'Chirp3-HD'),
    ('ko-KR-Chirp3-HD-Autonoe',  '여성 5', 'female', 'Chirp3-HD'),
    ('ko-KR-Chirp3-HD-Achird',   '남성 3', 'male',   'Chirp3-HD'),
    ('ko-KR-Chirp3-HD-Algenib',  '남성 4', 'male',   'Chirp3-HD'),
    ('ko-KR-Chirp3-HD-Algieba',  '남성 5', 'male',   'Chirp3-HD'),
    ('ko-KR-Neural2-A',          '여성 6', 'female', 'Neural2'),
    ('ko-KR-Neural2-B',          '여성 7', 'female', 'Neural2'),
    ('ko-KR-Neural2-C',          '남성 6', 'male',   'Neural2'),
    ('ko-KR-Standard-A',         '여성 1', 'female', 'Standard'),
    ('ko-KR-Standard-B',         '여성 2', 'female', 'Standard'),
    ('ko-KR-Standard-C',         '남성 1', 'male',   'Standard'),
    ('ko-KR-Standard-D',         '남성 2', 'male',   'Standard'),
    ('ko-KR-Wavenet-A',          '여성 8', 'female', 'Wavenet'),
    ('ko-KR-Wavenet-B',          '여성 9', 'female', 'Wavenet'),
    ('ko-KR-Wavenet-C',          '남성 7', 'male',   'Wavenet'),
    ('ko-KR-Wavenet-D',          '남성 8', 'male',   'Wavenet')
ON CONFLICT (voice_id) DO UPDATE SET
    label      = excluded.label,
    gender     = excluded.gender,
    model      = excluded.model;
