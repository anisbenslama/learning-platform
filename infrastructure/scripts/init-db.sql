-- Initialisation des bases de données

-- Création des tables pour course-service
CREATE TABLE IF NOT EXISTS courses (
    id VARCHAR(36) PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    price FLOAT DEFAULT 0,
    instructor_id VARCHAR(255) NOT NULL,
    thumbnail VARCHAR(500),
    category VARCHAR(100),
    level VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS lessons (
    id VARCHAR(36) PRIMARY KEY,
    course_id VARCHAR(36) NOT NULL,
    title VARCHAR(255) NOT NULL,
    content TEXT,
    video_url VARCHAR(500),
    duration INTEGER DEFAULT 0,
    "order" INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS enrollments (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    course_id VARCHAR(36) NOT NULL,
    progress FLOAT DEFAULT 0,
    enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    UNIQUE(user_id, course_id)
);

-- Table pour les feedbacks analysés par n8n
CREATE TABLE IF NOT EXISTS feedback_analysis (
    id SERIAL PRIMARY KEY,
    feedback_id VARCHAR(36) NOT NULL,
    user_id VARCHAR(255) NOT NULL,
    course_id VARCHAR(36) NOT NULL,
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    comment TEXT,
    analysis TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Index pour les performances
CREATE INDEX idx_courses_category ON courses(category);
CREATE INDEX idx_courses_level ON courses(level);
CREATE INDEX idx_enrollments_user_id ON enrollments(user_id);
CREATE INDEX idx_enrollments_course_id ON enrollments(course_id);
CREATE INDEX idx_lessons_course_id ON lessons(course_id);

-- Insertion de cours exemple
INSERT INTO courses (id, title, description, price, instructor_id, category, level) VALUES
('course_001', 'Introduction à Python', 'Apprenez les bases de la programmation avec Python', 0, 'instructor_001', 'programming', 'beginner'),
('course_002', 'Développement Web avec React', 'Maîtrisez React et créez des applications modernes', 49.99, 'instructor_002', 'web', 'intermediate'),
('course_003', 'DevOps pour Débutants', 'Découvrez Docker, CI/CD et Kubernetes', 79.99, 'instructor_001', 'devops', 'beginner');
