Kubernetes: An orchestration system that manages many containers across multiple computers or servers.
    Purpose: Automates deploying, scaling, and managing containerized applications so they don't crash and can handle heavy traffic.

Docker: A tool used to package an application and everything it needs to run into a single container.
    Purpose: Makes sure the app runs the same way on any computer or server.

Minikube: A tool that runs a small Kubernetes cluster on my own computer.
    Purpose: Lets me learn and test Kubernetes locally without needing a real cloud cluster.

Git: A distributed version control system that saves the history of the project and lets me go back to older versions.
    Purpose: Tracks changes, lets me work on branches, and makes teamwork possible.

GitHub: A website that stores Git repositories online.
    Purpose: Keeps my project backed up, lets me share it, and runs the automatic workflows.

GitHub Actions: GitHub's tool for running automatic workflows written in YAML.
    Purpose: Builds and tests my project every time I push changes.

CI/CD: Continuous Integration and Continuous Delivery/Deployment. Changes are built, tested, and released automatically.
    Purpose: Catches mistakes early and cuts out manual work.

------------------------------------------------------------ BMI_PROJECT ------------------------------------------------------------
This repo holds a BMI calculator built in C. You can run it in the terminal, on a website, in Docker, or as a Kubernetes Job or CronJob. GitHub Actions automatically builds and tests it whenever I push.

# BMI Calculator

A C-based BMI calculator that runs in the terminal, on a local website, inside Docker, and in Kubernetes as a Job or CronJob.

## Project overview

The program takes a weight, height, and unit system (`metric` or `imperial`), calculates the BMI, and prints out which category it falls into.

## Project structure

| File | Purpose |
| ---- | ------- |
| `.gitignore` | Keeps generated files like `bmi.exe` out of Git. |
| `bmi.c` | Main C program that validates input and calculates BMI. |
| `Dockerfile` | Instructions for building the Docker image. |
| `index.html` | Website interface with the input form and category images. |
| `server.py` | Python server that runs the C program through the `/calculate` endpoint. |
| `Job.yaml` | Runs the calculator once in Kubernetes. |
| `CronJob.yaml` | Runs the calculator every five minutes. |
| `.github/workflows/ci.yml` | Main CI/CD pipeline (lint, Docker build, tests, Minikube, publish). |
| `.github/workflows/ci-website.yml` | Website test pipeline. |
| `test.sh` | Tests the Docker image. |
| `test-web.sh` | Tests the website. |

## How I built it

I built this step by step, starting with the repo and the C code, then adding the other ways to run it.

1. **Set up the repos:** Created the GitHub repo online and linked it to a local Git repo on my computer.
2. **Wrote the core program:** Built `bmi.c` to read the inputs, validate them, calculate BMI, and print the result.
3. **Added Docker:** Wrote the `Dockerfile` so the C program can be packaged into a container image.
4. **Built the website:** Made `index.html` for the page and `server.py` to connect the form to the C program, then tweaked the layout and images to make it my own.
5. **Added Kubernetes:** Created `Job.yaml` to run the calculator once and `CronJob.yaml` to run it every five minutes.
6. **Set up CI/CD:** Added `ci.yml` and `ci-website.yml` in GitHub Actions to automate building and checking the Docker/Kubernetes setup and the website.
7. **Added tests:** Wrote `test.sh` to test the Docker image and `test-web.sh` to test the website.

I also used Git the whole way through—staging, committing, and pushing after finishing each part.

### Git workflow

```bash
git add .
git commit -m "Describe the change"
git push
```

## Example

Running this in the terminal:

```bash
./bmi 70 1.75 metric
```

Gives this output:

```text
70 kg, 1.75 m: BMI = 22.86 (You're normal, keep it up!)
```

## Calculation

- **Metric:** weight (kg) ÷ height (m)²
- **Imperial:** 703 × weight (lb) ÷ height (in)²
- **Categories:** underweight (below 18.5), normal (below 25), overweight (below 30), obese (30 or above)

## How to run it

The command-line arguments always go in this order: **weight, height, unit**.

### 1. Run in the terminal

```bash
gcc bmi.c -o bmi -lm
./bmi 70 1.75 metric
```

### 2. Run the website

```bash
python3 server.py
```

Then open http://localhost:8000 in your browser. The server compiles `bmi.c` automatically if needed, so you need GCC installed.

### 3. Run with Docker

```bash
docker build -t bmi:1.0 .
docker run --rm bmi:1.0 70 1.75 metric
```

`-t` names and tags the image. `--rm` removes the container after it finishes running.

### 4. Run with Kubernetes

This project uses Minikube to run Kubernetes locally.

```bash
minikube start
docker build -t bmi:1.0 .
minikube image load bmi:1.0
kubectl apply -f Job.yaml
kubectl logs job/bmi-job
```

Minikube keeps its own image storage, so the image has to be loaded into it before the Job can run.

To run the CronJob:

```bash
kubectl apply -f CronJob.yaml
```

It runs every five minutes. A completed Job can't just be applied again, so delete it first if you want to rerun it:

```bash
kubectl delete -f Job.yaml
```

### 5. Run the tests

```bash
sh test.sh
```

This tests the Docker image. To test the website, start the server first and then run the web test script:

```bash
python3 server.py &
sh test-web.sh
```

## How the C program works

Before doing any math, the program checks that:

- Exactly three arguments were given.
- Weight and height are valid numbers.
- The unit is either `metric` or `imperial`.
- Weight and height are greater than zero.

The program returns exit codes so scripts, Docker, Kubernetes, and GitHub Actions can tell if a run passed or failed:

Since the program always does a fixed number of steps, its time complexity is **O(1)**.