-- 创建数据库
CREATE DATABASE IF NOT EXISTS campus_help;
USE campus_help;

-- 用户表
CREATE TABLE `user` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `openid` VARCHAR(64) UNIQUE NOT NULL,
    `nickname` VARCHAR(50) DEFAULT '',
    `avatar_url` VARCHAR(200) DEFAULT '',
    `school_id` VARCHAR(20) DEFAULT '',
    `preference` JSON DEFAULT '{}',          -- 智能体：用户偏好权重
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 任务表
CREATE TABLE `task` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `publisher_id` INT NOT NULL,
    `title` VARCHAR(100) NOT NULL,
    `description` TEXT,
    `reward` DECIMAL(10,2) DEFAULT 0,
    `location` VARCHAR(100),
    `tags` VARCHAR(200) DEFAULT '',          -- 智能体：任务标签，逗号分隔
    `status` TINYINT DEFAULT 0 COMMENT '0:待接单 1:进行中 2:已完成 3:已取消',
    `publisher_lat` DOUBLE DEFAULT NULL COMMENT '发布者实时纬度',
    `publisher_lng` DOUBLE DEFAULT NULL COMMENT '发布者实时经度',
    `taker_lat` DOUBLE DEFAULT NULL,
    `taker_lng` DOUBLE DEFAULT NULL,
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`publisher_id`) REFERENCES `user`(`id`) ON DELETE CASCADE
);

-- 接单记录表
CREATE TABLE `order_record` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `task_id` INT NOT NULL,
    `taker_id` INT NOT NULL,
    `status` TINYINT DEFAULT 0 COMMENT '0:进行中 1:已完成 2:已取消',
    `taken_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `completed_at` DATETIME,
    FOREIGN KEY (`task_id`) REFERENCES `task`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`taker_id`) REFERENCES `user`(`id`) ON DELETE CASCADE
);

-- 评价表
CREATE TABLE `evaluation` (
    `id` INT PRIMARY KEY AUTO_INCREMENT,
    `task_id` INT NOT NULL,
    `from_user_id` INT NOT NULL,
    `to_user_id` INT NOT NULL,
    `rating` TINYINT CHECK (rating BETWEEN 1 AND 5),
    `comment` TEXT,
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`task_id`) REFERENCES `task`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`from_user_id`) REFERENCES `user`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`to_user_id`) REFERENCES `user`(`id`) ON DELETE CASCADE
);
-- 插入默认用户（用于测试）
INSERT INTO user (id, openid, nickname) VALUES (1, 'test_openid_1', '测试发布者') ON DUPLICATE KEY UPDATE nickname='测试发布者';
INSERT INTO user (id, openid, nickname) VALUES (2, 'test_openid_2', '测试接单者') ON DUPLICATE KEY UPDATE nickname='测试接单者';
