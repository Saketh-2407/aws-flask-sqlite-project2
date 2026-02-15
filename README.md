# AWS Flask SQLite Web Application

This project is a Flask-based web application deployed on an AWS EC2 instance
using Apache and mod_wsgi. It demonstrates user registration, login, data storage
using SQLite, file upload, word count processing, and file download.

## Features
- User registration with username and password
- Stores user details (name, email, address)
- Re-login functionality
- Upload Limerick.txt file
- Displays word count of uploaded file
- Download uploaded file
- SQLite database backend
- Deployed on AWS EC2 with Apache + mod_wsgi

## Tech Stack
- AWS EC2 (Ubuntu 24.04 LTS)
- Python 3
- Flask
- SQLite3
- Apache2 with mod_wsgi

## How to Run (EC2)
```bash
sudo apt update
sudo apt install apache2 libapache2-mod-wsgi-py3 python3-flask sqlite3
sudo systemctl restart apache2
