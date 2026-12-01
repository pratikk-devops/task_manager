# Task Manager – Python REST API + MongoDB + Frontend + AWS

A full-stack CRUD project.

| Layer     | Tech                                   |
|-----------|----------------------------------------|
| Frontend  | HTML, CSS, JavaScript (no framework)   |
| Backend   | Python + Flask (REST API)              |
| Database  | MongoDB (local or MongoDB Atlas)       |
| Hosting   | AWS EC2 (Ubuntu) + gunicorn + nginx    |

```
task-manager/
├── backend/
│   ├── app.py            <- the REST API (all CRUD routes)
│   ├── requirements.txt  <- Python packages
│   └── .env.example      <- settings template
├── frontend/
│   ├── index.html        <- page structure
│   ├── style.css         <- look
│   └── app.js            <- calls the API with fetch()
├── deploy_nginx.conf     <- used on AWS
└── deploy_taskapp.service<- used on AWS
```

## How it works (the 30-second version)

1. Browser loads `index.html` from Flask.
2. `app.js` sends HTTP requests (`GET/POST/PUT/DELETE`) to `/api/tasks`.
3. Flask (`app.py`) reads/writes documents in MongoDB and replies with JSON.
4. `app.js` draws the JSON as a list on the page.

| CRUD   | HTTP method | URL              |
|--------|-------------|------------------|
| Create | POST        | /api/tasks       |
| Read   | GET         | /api/tasks, /api/tasks/<id> |
| Update | PUT         | /api/tasks/<id>  |
| Delete | DELETE      | /api/tasks/<id>  |

---

## PART 1 – Run locally in VS Code

### Step 1: Install the tools
- **Python 3.10+** – https://www.python.org/downloads/ (Windows: tick "Add Python to PATH")
- **VS Code** – https://code.visualstudio.com/ then install the **Python** extension (Extensions icon on the left bar → search "Python" → Install).
- **Database – pick ONE:**
  - **Option A (easiest, no install): MongoDB Atlas** free cloud database
    1. Go to https://www.mongodb.com/cloud/atlas/register and sign up.
    2. Create a free **M0** cluster.
    3. *Database Access* → Add a database user (username + password, save them).
    4. *Network Access* → Add IP address → **Add Current IP** (for local testing).
    5. *Database* → **Connect** → **Drivers** → copy the connection string, e.g.
       `mongodb+srv://myuser:<password>@cluster0.abcde.mongodb.net/?retryWrites=true&w=majority`
       and replace `<password>` with your real password.
  - **Option B: Local MongoDB** – install "MongoDB Community Server" from https://www.mongodb.com/try/download/community, keep default settings (it runs as a service). Your connection string is `mongodb://localhost:27017`.

### Step 2: Open the project in VS Code
`File → Open Folder…` → choose the `task-manager` folder.
Open the built-in terminal: `Terminal → New Terminal` (shortcut: Ctrl + `).

### Step 3: Go into the backend folder
```bash
cd backend
```

### Step 4: Create a virtual environment
A virtual environment keeps this project's packages separate from everything else.

Windows:
```bash
python -m venv .venv
.venv\Scripts\activate
```
Mac / Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```
You should now see `(.venv)` at the start of your terminal line.
(If VS Code asks "We noticed a new environment…" click **Yes**.)
If you run the file using VS Code's **Run Python File** button, select this `.venv` as the Python interpreter.

> Windows PowerShell error about scripts being disabled? Run
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then activate again.

### Step 5: Install the packages
```bash
pip install -r requirements.txt
```

### Step 6: Add your settings
Copy `.env.example` to a new file named `.env` (inside `backend/`):

Windows: `copy .env.example .env`  Mac/Linux: `cp .env.example .env`

Open `.env` and set `MONGO_URI` to your Atlas string (Option A) or leave the local default (Option B).

### Step 7: Start the server
```bash
python app.py
```
You should see `Running on http://127.0.0.1:5001`.

### Step 8: Use the app
- Open **http://localhost:5001** in your browser → add, tick, edit, delete tasks.
- Check the database link: http://localhost:5001/api/health should show `{"database":"connected","status":"ok"}`.
- Stop the server any time with **Ctrl + C**.

### Step 9 (optional): Test the API directly
Install the **Thunder Client** VS Code extension, or use curl in a second terminal:

```bash
# Create
curl -X POST http://localhost:5001/api/tasks -H "Content-Type: application/json" -d "{\"title\":\"Learn Flask\",\"description\":\"Read docs\"}"
# Read all
curl http://localhost:5001/api/tasks
# Update (replace <id> with an id from the previous output)
curl -X PUT http://localhost:5001/api/tasks/<id> -H "Content-Type: application/json" -d "{\"done\":true}"
# Delete
curl -X DELETE http://localhost:5001/api/tasks/<id>
```

### Common problems
| Problem | Fix |
|---|---|
| `ServerSelectionTimeoutError` | MongoDB not running (local) or your IP isn't allowed in Atlas Network Access; also check the password in `MONGO_URI` (special characters must be URL-encoded). |
| `python` not found | Reinstall Python with "Add to PATH", or try `py` (Windows) / `python3`. |
| `ModuleNotFoundError: flask` | Virtual environment not active – run the activate command again, then `pip install -r requirements.txt`. |
| `ModuleNotFoundError: bson` | Activate the backend `.venv` and run `pip install -r requirements.txt`; `bson` is provided by PyMongo, so do not install a separate `bson` package. |
| Page loads but "Could not load tasks" | Backend crashed – read the terminal for the error. |

---

## PART 2 – Put it live on AWS

We use **MongoDB Atlas** (database) + **one AWS EC2 server** (runs Flask + frontend). Free-tier eligible.

### Before deploying: push the project to GitHub
Create an empty GitHub repository. From the project root, run:
```bash
git init
git add .
git commit -m "Initial task manager app"
git branch -M main
git remote add origin https://github.com/<your-username>/task-manager.git
git push -u origin main
```
Use a public repository for the simple HTTPS clone below. Never commit `backend/.env` or your EC2 `.pem` key.

### Step 1: Allow AWS to reach Atlas
In Atlas → *Network Access*, you'll add the EC2 server's public IP after Step 3 (or temporarily allow `0.0.0.0/0` while learning – tighten it later).

### Step 2: Launch an EC2 server
1. Sign in at https://aws.amazon.com → search **EC2** → **Launch instance**.
2. Name: `task-manager`. Image: **Ubuntu Server 22.04 LTS**. Type: **t2.micro / t3.micro** (free tier).
3. **Key pair** → Create new (RSA, `.pem`) and download it. Keep it safe.
4. **Network settings** → allow **SSH (22)** from *My IP*, and tick **Allow HTTP traffic from the internet (80)**.
5. Launch. Copy the instance's **Public IPv4 address** (e.g. `3.110.20.45`).
6. Add that IP to Atlas *Network Access* as `3.110.20.45/32`.

### Step 3: Connect to the server
In your VS Code terminal (Mac/Linux; on Windows use PowerShell/Windows Terminal):
```bash
chmod 400 your-key.pem          # Mac/Linux only
ssh -i your-key.pem ubuntu@3.110.20.45
```

### Step 4: Install Git so you can fetch the project
```bash
sudo apt update
sudo apt install -y git
```

### Step 5: Upload your project
Easiest: push the project to GitHub and clone it on the server:
```bash
git clone https://github.com/<your-username>/task-manager.git
```
(Or from your own computer: `scp -i your-key.pem -r task-manager ubuntu@3.110.20.45:~/`)

### Step 6: Install server prerequisites
From the project directory, run the setup script. It installs Python, venv support, and nginx, then enables nginx:
```bash
cd ~/task_manager
sudo bash setup_ec2.sh
```

The script supports Ubuntu and does not install MongoDB; this project is configured to use MongoDB Atlas or another MongoDB instance.

### Step 7: Set up the backend on the server
```bash
cd ~/task-manager/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
nano .env        # paste your Atlas MONGO_URI; save with Ctrl+O, Enter, Ctrl+X
```
Quick test: `gunicorn -b 0.0.0.0:8000 app:app` (Ctrl+C to stop).

### Step 8: Keep it running with systemd
```bash
sudo cp ~/task-manager/deploy_taskapp.service /etc/systemd/system/taskapp.service
sudo systemctl daemon-reload
sudo systemctl enable --now taskapp
sudo systemctl status taskapp      # should say "active (running)"
```

### Step 9: Put nginx in front (port 80)
```bash
sudo cp ~/task-manager/deploy_nginx.conf /etc/nginx/sites-available/taskapp
sudo ln -sfn /etc/nginx/sites-available/taskapp /etc/nginx/sites-enabled/taskapp
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl restart nginx
```

### Step 10: Open it
Visit **http://3.110.20.45** (your server's IP). 🎉 Your app is live.

### Updating later
```bash
cd ~/task-manager && git pull origin main
sudo systemctl restart taskapp
```

### Next steps (when you're ready)
- Attach an **Elastic IP** so the address never changes.
- Add a domain (Route 53) and free HTTPS with `sudo apt install certbot python3-certbot-nginx && sudo certbot --nginx`.
- Restrict Atlas access to just your server's IP.
- Never commit `.env` (already in `.gitignore`).
- **Cost warning:** stop/terminate the EC2 instance when you're done experimenting.
# task_manager
