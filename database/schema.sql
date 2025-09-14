CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,  -- Stores plain text passwords
    image_file VARCHAR(100) DEFAULT 'default-avatar.png',
    is_admin BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE user_profiles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    full_name VARCHAR(100),
    bio TEXT,
    location VARCHAR(100),
    website VARCHAR(100),
    github VARCHAR(100),
    linkedin VARCHAR(100),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    image_url VARCHAR(100) DEFAULT 'default-category.jpg',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE quizzes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category_id INT NOT NULL,
    question TEXT NOT NULL,
    option1 VARCHAR(255) NOT NULL,
    option2 VARCHAR(255) NOT NULL,
    option3 VARCHAR(255) NOT NULL,
    option4 VARCHAR(255) NOT NULL,
    correct_option INT NOT NULL,
    explanation TEXT,
    difficulty ENUM('easy', 'medium', 'hard') DEFAULT 'medium',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
);

CREATE TABLE results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    category_id INT NOT NULL,
    score INT NOT NULL,
    total_questions INT NOT NULL,
    time_taken INT,
    taken_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
);

-- Insert sample data with plain text passwords
INSERT INTO users (username, email, password, is_admin) VALUES
('admin', 'admin@devopsquiz.com', 'admin123', 1),
('user1', 'user1@example.com', 'user1123', 0);

INSERT INTO user_profiles (user_id, full_name, bio, location) VALUES
(1, 'Admin User', 'System Administrator', 'Remote'),
(2, 'John Doe', 'DevOps Enthusiast', 'New York');

INSERT INTO categories (name, description) VALUES
('Git', 'Version control system questions'),
('Docker', 'Containerization platform questions'),
('Kubernetes', 'Container orchestration questions'),
('CI/CD', 'Continuous Integration/Deployment questions'),
('Linux', 'Linux operating system questions'),
('Networking', 'Networking concepts questions');

-- Insert sample quizzes for Git category
INSERT INTO quizzes (category_id, question, option1, option2, option3, option4, correct_option, explanation, difficulty) VALUES
(1, 'What does Git stand for?', 'Global Information Tracker', 'Global Internet Tool', 'Graphical Interface Tool', 'Git Is Tool', 1, 'Git stands for Global Information Tracker', 'easy'),
(1, 'Which command creates a new Git repository?', 'git init', 'git start', 'git new', 'git create', 1, 'git init initializes a new Git repository', 'easy'),
(1, 'Which command stages all changes in Git?', 'git add .', 'git stage all', 'git commit -a', 'git update', 1, 'git add . stages all changes in the current directory', 'easy');

-- Insert sample quizzes for Docker category
INSERT INTO quizzes (category_id, question, option1, option2, option3, option4, correct_option, explanation, difficulty) VALUES
(2, 'What is Docker?', 'A virtualization platform', 'A containerization platform', 'A programming language', 'An operating system', 2, 'Docker is a containerization platform', 'easy'),
(2, 'Which command lists all running containers?', 'docker ps', 'docker list', 'docker containers', 'docker show', 1, 'docker ps lists running containers', 'easy'),
(2, 'What is a Dockerfile?', 'A file that contains Docker container settings', 'A script to build Docker images', 'A database of Docker images', 'A Docker configuration file', 2, 'A Dockerfile is a text document that contains all the commands to build a Docker image', 'medium');