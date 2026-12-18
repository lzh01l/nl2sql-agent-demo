SET NAMES utf8mb4;
CREATE DATABASE IF NOT EXISTS dw DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE dw;

CREATE TABLE dim_region
(
    region_id   VARCHAR(20) PRIMARY KEY COMMENT '地区ID',
    province    VARCHAR(50) COMMENT '省份',
    region_name VARCHAR(50) COMMENT '大区名称',
    country     VARCHAR(50) COMMENT '国家'
);

CREATE TABLE dim_customer
(
    customer_id   VARCHAR(20) PRIMARY KEY COMMENT '游客ID',
    customer_name VARCHAR(50) COMMENT '游客姓名',
    gender        VARCHAR(10) COMMENT '性别',
    member_level  VARCHAR(20) COMMENT '会员等级'
);

CREATE TABLE dim_product
(
    product_id   VARCHAR(20) PRIMARY KEY COMMENT '产品ID',
    product_name VARCHAR(200) COMMENT '产品名称',
    category     VARCHAR(50) COMMENT '产品品类',
    brand        VARCHAR(50) COMMENT '品牌/供应商'
);

CREATE TABLE dim_date
(
    date_id INT PRIMARY KEY COMMENT '日期ID，格式YYYYMMDD',
    year    INT COMMENT '年份',
    quarter VARCHAR(2) COMMENT '季度',
    month   INT COMMENT '月份',
    day     INT COMMENT '日'
);

CREATE TABLE fact_order
(
    order_id       VARCHAR(30) PRIMARY KEY COMMENT '订单ID',
    customer_id    VARCHAR(20) COMMENT '游客ID，外键→dim_customer',
    product_id     VARCHAR(20) COMMENT '产品ID，外键→dim_product',
    date_id        INT COMMENT '日期ID，外键→dim_date',
    region_id      VARCHAR(20) COMMENT '目的地ID，外键→dim_region',
    order_quantity INT COMMENT '预订人数',
    order_amount   FLOAT COMMENT '订单总金额'
);
