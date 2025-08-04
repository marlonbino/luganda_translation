# Deployment Plan: Luganda-Translator on AWS EC2

## Overview
This plan describes how to deploy the Luganda-Translator FastAPI app to an AWS EC2 instance so it is accessible to anyone on the internet.

---

## 1. Prepare Your Application
- Ensure your app runs locally with `uvicorn` (e.g., `uvicorn app:app --host 0.0.0.0 --port 8000`).
- Confirm all dependencies are listed in `requirements.txt`.
- (Optional) Add a `start.sh` script for easy startup.

## 2. Launch an EC2 Instance
- Log in to the AWS Console.
- Go to EC2 and launch a new instance:
  - Choose Ubuntu 22.04 LTS (or Amazon Linux 2).
  - Select instance type (e.g., t2.medium or larger for ML workloads).
  - Create or select a key pair for SSH access.
  - Configure security group:
    - Allow inbound TCP on ports 22 (SSH), 80 (HTTP), and 8000 (FastAPI, optional).
- Launch the instance.

## 3. Connect to Your EC2 Instance
- Download your key pair (if new).
- SSH into your instance:
  ```bash
  ssh -i /path/to/your-key.pem ubuntu@<EC2-PUBLIC-IP>
  ```

## 4. Install System Dependencies
- Update and install Python, pip, and other tools:
  ```bash
  sudo apt update && sudo apt upgrade -y
  sudo apt install python3 python3-pip git -y
  ```

## 5. Copy Your Application to the Server
- Use `scp`, `rsync`, or `git clone` to transfer your code:
  ```bash
  scp -i /path/to/your-key.pem -r /local/path/to/luganda-translator ubuntu@<EC2-PUBLIC-IP>:/home/ubuntu/
  # or
  git clone <your-repo-url>
  ```

## 6. Install Python Dependencies
- Navigate to your app directory and install requirements:
  ```bash
  cd luganda-translator
  pip3 install -r requirements.txt
  ```

## 7. Run the App
- Start the app with Uvicorn:
  ```bash
  uvicorn app:app --host 0.0.0.0 --port 80
  ```
- (If port 80 is restricted, use 8000 and update security group.)
- (Optional) Use `screen`, `tmux`, or `nohup` to keep the app running after logout.

## 8. (Optional) Set Up a Reverse Proxy (Nginx)
- Install Nginx:
  ```bash
  sudo apt install nginx -y
  ```
- Configure Nginx to proxy requests to Uvicorn (port 8000).
- (Optional) Set up SSL with Let’s Encrypt.

## 9. (Optional) Set Up a Domain Name
- Point your domain’s A record to your EC2 public IP.
- Update Nginx config for your domain.

## 10. Test Public Access
- Visit `http://<EC2-PUBLIC-IP>/` in your browser.
- Confirm the Luganda-Translator app loads and works.

---

**End of Plan**