# Melbourne Community Centre Booking System (MCCBS)

MCCBS lets residents search for rooms, request bookings and submit free community events. Staff manage booking requests, room availability, reports and event approvals.

## Requirements

- Node.js 20 or later (Node.js 22 recommended)
- PostgreSQL
- pgAdmin or psql
- Windows Command Prompt for the commands below

## First-time setup

1. Start PostgreSQL and create a database named `mccbs_task3`.
2. Open the database in pgAdmin's Query Tool and execute `database/schema.sql` once.
3. Open Command Prompt in the `backend` folder.

```cmd
copy .env.example .env
notepad .env
```

Set `PGDATABASE` to your database name, `PGPASSWORD` to your PostgreSQL password, `JWT_SECRET` to a random secret of at least 32 characters and `DEMO_PASSWORD` to a password of at least 10 characters.

To generate a random JWT secret:

```cmd
node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"
```

Keep the default backend port (3001) and frontend origin (`http://127.0.0.1:5173`).

## Start the backend

In the `backend` folder:

```cmd
npm install
npm run seed
npm start
```

Seed the database only during initial setup. Keep the terminal open.

Check http://127.0.0.1:3001/api/health. A working connection returns:

```json
{"ok":true,"database":"connected"}
```

## Start the frontend

Open a second Command Prompt in the `frontend` folder.

```cmd
npm install
npm run dev
```

Open http://127.0.0.1:5173 in your browser.

After setup, you can start the website using `RUN_BACKEND.bat` followed by `RUN_FRONTEND.bat`. Keep both terminals open.

## Demo accounts

| Account | Email |
| --- | --- |
| Resident | community.demo@mccbs.example |
| Staff | staff.demo@mccbs.example |

Both accounts use the password set in `DEMO_PASSWORD`.

For local registration without SMTP, enter the verification code shown in the backend terminal. Real email delivery requires SMTP configuration.

## Troubleshooting

If rooms or facilities fail to load, check the backend health URL first. If it fails, check that PostgreSQL and the backend are running and that `backend/.env` contains the correct database settings.

If the backend health URL works, check http://127.0.0.1:5173/api/health and restart Vite if needed.

Do not commit `backend/.env` or `node_modules`.

## Project structure

- `frontend/`: React interface and Vite configuration
- `backend/`: Express API, authentication and database operations
- `database/`: PostgreSQL schema
