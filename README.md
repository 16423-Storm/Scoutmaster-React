<p align="center">
  <img fill="currentColor" src="Scoutmaster\src\assets\images\branding\logobanner.svg" alt="Banner Logo">
</p>

---

# What Is Scoutmaster?

Scoutmaster is a revolutionary First Tech Challenge scouting tool developed by FTC Team #16423. It is jam-packed with features that will help your team compete better and stronger at all your competitions.

## Features

- Compatible with all devices!
- Realtime syncing across all devices!
- Prescout teams before matches to figure out unique details about each team!
- Scout matches to know <u>_EXACTLY_</u> how many points each team scores!
- Get a summary afterwards of that data to help with alliance selection!

## Why We Made It

Originally it started as an end of season project in the Into The Deep season in 2024. We had lots of issues with paper scouting, and wanted to fix them. We didn't find scouting tools that had everything we needed so we made a prototype online tool for our team to use. After we saw how useful it was, we decided to put in the work to add a proper account system and teams system and then we made it public!

## How We Made It

The original Scoutmaster was coded in raw HTML, and used Supabase as the backend database. We found that while this worked, it had a lot of issues, such as for technical reasons we had to lock a team after they were scouted, meaning if someone made a mistake, they would have to reset the entire competition. When anyone made a change, for it to sync, we had to make it so the entire portion had to be reloaded from the database (e.g. if someone scouted one match, all the other users had to reload the entire match scouting portion). This time around, we wanted to make sure that the tool was frictionless, and instant syncing. We knew that this was only possible with realtime synchronization. We decided to take what we learned from our other project we made for robotics, [Botbay](https://www.botbay.dev) and use a Python server to make it so any time a user made a change, it would send a signal to all other users to make the same change, while also telling the database to save the change.

### New Things We Added

We added on a lot of new things even while using existing systems we learned, these include:

- Strict schema enforcement
- Rate limits
- Proper CORS
- Optimization of realtime messages to make them smaller and put less load on the server

## Setup

### Prerequisites

Before getting started, ensure you have installed:

- Git
- Python 3.14.2
- Node.js 24.12.0
- A supabase project

Follow these instructions to set up and run the Scoutmaster locally.

### Clone the Repository

Clone the repository and navigate into the project directory:

```bash
git clone https://github.com/16423-Storm/Scoutmaster-React.git
cd Scoutmaster-React
```

The project contains two main directories:

- Backend/ – Python FastAPI backend.
- Scoutmaster/ – React frontend built with Vite.

### Recreate Supabase

In your new supabase project, go to SQL Editor, and create a new query. Copy schema.sql in Supabase/, paste it in, and run the query. Afterwards, copy rpc.sql from Supabase/ and paste it in another new query and run that too.

After that, go to Authentication, and then URL Configuration, add http://localhost:5173/choice to the list of allowed URLs.

### Backend Setup (Python / FastAPI)

Go to the Backend/ directory.

Install backend dependencies:

```bash
pip install -r requirements.txt
```

Create a .env file inside the Backend/ directory:

```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_key
```

Replace the placeholder values with credentials from your Supabase project.

### Start the backend server

While inside the Backend/ directory, run:

```bash
uvicorn main:app --reload
```

This now enables the server for the frontend at http://127.0.0.1:8000

### Frontend Setup (React / Vite)

Open a second terminal window, navigate to the project root directory, and enter the Scoutmaster/ directory

### Install frontend dependencies

```bash
npm install
```

### Configure frontend environment variables

Create a .env file inside the Scoutmaster/ directory:

```env
VITE_SUPABASE_URL=your_supabase_project_url
VITE_SUPABASE_PUBLISHABLE_KEY=your_supabase_publishable_key
VITE_PYTHON_SERVER_URL=http://127.0.0.1:8000
VITE_WEB_URL=http://localhost:5173
```

Replace the placeholder values with the correct values for your project.

### Start the React development server

While inside the Scoutmaster/ directory, run:

```bash
npm run dev
```

You can now view changes you make to the frontend at http://localhost:5173

### Final Note

Make sure to run both terminals at once while using it so that the frontend has a server to communicate with, and the backend has a frontend to communicate with, etc. A trick to test communication between users is to log in with two separate users on two separate browsers.
