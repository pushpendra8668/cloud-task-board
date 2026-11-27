# Cloud Task Board (AWS mini capstone)

A small task-list web app for a one-hour team demo. The app runs on an EC2 Linux instance; tasks are stored in an S3 object. The EC2 instance gets S3 access through an IAM role, so there are no access keys in the code.

 

## Live demo

Open the app at: [http://18.234.132.128](http://18.234.132.128)


## AWS services demonstrated

| Service | Practical use in this project |
| --- | --- |
| Amazon EC2 | Runs the Flask web application |
| Amazon S3 | Stores `tasks.json` persistently |
| AWS IAM | EC2 instance role grants access to only the app's S3 bucket |
| Amazon VPC | EC2 instance is launched in a VPC subnet (use the default VPC for speed) |
| Amazon EBS | EC2 root volume stores the operating system and app files |

## One-hour build plan

Work in one AWS Region throughout (example: `ap-south-1`). AWS console labels can change slightly.

1. **Create an S3 bucket (8 min).** Give it a globally unique name, keep Block Public Access on, and leave versioning off for this short demo. It stores task data; the website is served by EC2.
2. **Create a scoped IAM role (8 min).** IAM → Roles → Create role → AWS service → EC2. Attach this inline policy after replacing `YOUR_BUCKET_NAME`:

   ```json
   {
     "Version": "2012-10-17",
     "Statement": [{
       "Effect": "Allow",
       "Action": ["s3:GetObject", "s3:PutObject"],
       "Resource": "arn:aws:s3:::YOUR_BUCKET_NAME/tasks.json"
     }]
   }
   ```

   Name the policy `CloudTaskBoardS3Access`, and the role `CloudTaskBoardEC2Role`. Attach this role when launching EC2. It can read/write only the one data object.
3. **Launch EC2 (10 min).** Choose Amazon Linux, a small eligible instance type, the default VPC and a public subnet. Enable auto-assigned public IPv4. Create a new key pair if you need SSH, and attach `CloudTaskBoardEC2Role`. Keep the default EBS root volume. In the security group allow inbound SSH (port 22) from **your own IP** and HTTP (port 80) from `0.0.0.0/0` for the classroom demo.
4. **Copy the project to EC2 and install (20 min).** From your computer, in this folder run the commands below, replacing the key and public IP. On Windows, `scp` is available in current OpenSSH installations; alternatively use EC2 Instance Connect and create the files there.

   ```bash
   scp -i YOUR_KEY.pem -r app.py requirements.txt templates ec2-user@YOUR_EC2_PUBLIC_IP:~/cloud-task-board
   ssh -i YOUR_KEY.pem ec2-user@YOUR_EC2_PUBLIC_IP
   ```

   On the EC2 terminal:

   ```bash
   sudo dnf install -y python3-pip
   cd ~/cloud-task-board
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   export TASKS_BUCKET=YOUR_BUCKET_NAME
   export AWS_REGION=ap-south-1
   sudo --preserve-env=TASKS_BUCKET,AWS_REGION .venv/bin/gunicorn --workers 2 --bind 0.0.0.0:80 app:app
   ```

   Keep the SSH terminal open while presenting. If port 80 is busy, stop the process using it or change the security group and app port together.
5. **Try it and prepare proof (10 min).** Open `http://YOUR_EC2_PUBLIC_IP`, add two tasks, mark one complete, then refresh. Show the tasks remain. In S3, open the bucket and show `tasks.json`; in IAM, show the role attached to EC2; in EC2 details, show the VPC and EBS volume.

## Presentation outline

- **Objective:** a simple shared task list that survives page refreshes.
- **Workflow:** browser → EC2/Flask API → IAM role credentials → private S3 `tasks.json`.
- **Architecture:** browser → security group/HTTP → EC2 in VPC (EBS root disk) → S3. IAM role authorizes the EC2-to-S3 requests.
- **Challenges and fixes:** S3 access denied → check the EC2 role and exact bucket/object ARN; website unreachable → check the EC2 public IP, running app, and port 80 security-group rule; empty/unreadable page → inspect the EC2 terminal logs.
- **Demo:** create, complete, delete a task, refresh the page, then inspect `tasks.json` in S3.

## Important

- Check the AWS account's billing/free-tier information with your teacher before launching resources. Stop or terminate the EC2 instance after the presentation and delete the demo bucket when finished if its contents are no longer needed. Costs and free-tier eligibility vary by account, region, and date.
- Do not share your AWS password, access keys, or private key. Do not put AWS access keys in this project. The S3 bucket stays private.
- For a real shared or public app, add HTTPS, authentication, input controls, and a database designed for concurrent updates. This is a classroom demo.
