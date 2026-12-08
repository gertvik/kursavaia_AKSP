-- Database per Service: у каждого сервиса своя база и своя роль
CREATE USER auth_user WITH PASSWORD 'auth_pass';
CREATE DATABASE auth_db OWNER auth_user;

CREATE USER catalog_user WITH PASSWORD 'catalog_pass';
CREATE DATABASE catalog_db OWNER catalog_user;

CREATE USER loan_user WITH PASSWORD 'loan_pass';
CREATE DATABASE loan_db OWNER loan_user;
