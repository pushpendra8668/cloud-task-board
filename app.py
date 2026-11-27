import json
import os

import boto3
from botocore.exceptions import ClientError
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
REGION = os.environ.get("AWS_REGION", "ap-south-1")
BUCKET = os.environ.get("TASKS_BUCKET", "")
KEY = "tasks.json"


def s3_object():
    if not BUCKET:
        raise RuntimeError("Set TASKS_BUCKET to your S3 bucket name.")
    return boto3.client("s3", region_name=REGION)


def load_tasks():
    try:
        response = s3_object().get_object(Bucket=BUCKET, Key=KEY)
        return json.loads(response["Body"].read().decode("utf-8"))
    except ClientError as error:
        if error.response.get("Error", {}).get("Code") in ("NoSuchKey", "404"):
            return []
        raise


def save_tasks(tasks):
    s3_object().put_object(
        Bucket=BUCKET,
        Key=KEY,
        Body=json.dumps(tasks, ensure_ascii=False).encode("utf-8"),
        ContentType="application/json; charset=utf-8",
    )


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/tasks")
def get_tasks():
    try:
        return jsonify(load_tasks())
    except Exception as error:
        app.logger.exception("Could not load tasks")
        return jsonify(error=str(error)), 500


@app.post("/api/tasks")
def add_task():
    title = (request.json or {}).get("title", "").strip()
    if not title or len(title) > 120:
        return jsonify(error="Task must be 1–120 characters."), 400
    try:
        tasks = load_tasks()
        tasks.append({"id": os.urandom(8).hex(), "title": title, "done": False})
        save_tasks(tasks)
        return jsonify(tasks), 201
    except Exception as error:
        app.logger.exception("Could not save task")
        return jsonify(error=str(error)), 500


@app.patch("/api/tasks/<task_id>")
def toggle_task(task_id):
    try:
        tasks = load_tasks()
        for task in tasks:
            if task["id"] == task_id:
                task["done"] = not task["done"]
                save_tasks(tasks)
                return jsonify(tasks)
        return jsonify(error="Task not found."), 404
    except Exception as error:
        app.logger.exception("Could not update task")
        return jsonify(error=str(error)), 500


@app.delete("/api/tasks/<task_id>")
def delete_task(task_id):
    try:
        tasks = [task for task in load_tasks() if task["id"] != task_id]
        save_tasks(tasks)
        return jsonify(tasks)
    except Exception as error:
        app.logger.exception("Could not delete task")
        return jsonify(error=str(error)), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "80")))
