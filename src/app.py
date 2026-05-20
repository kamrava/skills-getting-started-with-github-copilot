"""
High School Management System API

A super simple FastAPI application that allows students to view and sign up
for extracurricular activities at Mergington High School.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
import os
from pathlib import Path

from src.agent import assign_activity, create_agent, get_agent, get_agents

app = FastAPI(title="Mergington High School API",
              description="API for viewing and signing up for extracurricular activities and managing activity agents")

# Mount the static files directory
current_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=os.path.join(Path(__file__).parent,
          "static")), name="static")

# In-memory activity database
activities = {
    "Chess Club": {
        "description": "Learn strategies and compete in chess tournaments",
        "schedule": "Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 12,
        "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
    },
    "Programming Class": {
        "description": "Learn programming fundamentals and build software projects",
        "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
        "max_participants": 20,
        "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
    },
    "Gym Class": {
        "description": "Physical education and sports activities",
        "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
        "max_participants": 30,
        "participants": ["john@mergington.edu", "olivia@mergington.edu"]
    },
    "Soccer Team": {
        "description": "Practice drills, play matches, and build teamwork on the field",
        "schedule": "Wednesdays and Fridays, 4:00 PM - 5:30 PM",
        "max_participants": 18,
        "participants": ["alex@mergington.edu", "taylor@mergington.edu"]
    },
    "Swimming Club": {
        "description": "Swim laps, learn strokes, and prepare for friendly swim meets",
        "schedule": "Mondays and Thursdays, 5:00 PM - 6:00 PM",
        "max_participants": 16,
        "participants": ["nina@mergington.edu", "brandon@mergington.edu"]
    },
    "Art Studio": {
        "description": "Explore painting, drawing, and mixed media projects",
        "schedule": "Tuesdays, 4:00 PM - 5:30 PM",
        "max_participants": 14,
        "participants": ["maya@mergington.edu", "isabella@mergington.edu"]
    },
    "Drama Club": {
        "description": "Rehearse scenes, learn stagecraft, and perform short plays",
        "schedule": "Thursdays, 4:30 PM - 6:00 PM",
        "max_participants": 20,
        "participants": ["logan@mergington.edu", "harper@mergington.edu"]
    },
    "Science Olympiad": {
        "description": "Prepare experiments, solve science challenges, and compete in tournaments",
        "schedule": "Mondays, 3:30 PM - 5:00 PM",
        "max_participants": 15,
        "participants": ["sam@mergington.edu", "riley@mergington.edu"]
    },
    "Robotics Club": {
        "description": "Build robots, program autonomous systems, and test engineering designs",
        "schedule": "Fridays, 4:00 PM - 5:30 PM",
        "max_participants": 12,
        "participants": ["jordan@mergington.edu", "quinn@mergington.edu"]
    }
}


@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


class AgentCreateRequest(BaseModel):
    name: str
    role: str


@app.get("/activities")
def get_activities():
    return activities


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(activity_name: str, email: str):
    """Sign up a student for an activity"""
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Get the specific activity
    activity = activities[activity_name]

    # Validate student is not already signed up
    if email in activity["participants"]:
        raise HTTPException(status_code=400, detail="Student is already signed up for this activity")

    # Add student
    activity["participants"].append(email)
    return {"message": f"Signed up {email} for {activity_name}"}


@app.get("/agents")
def list_agents():
    return [agent.__dict__ for agent in get_agents()]


@app.post("/agents")
def create_new_agent(request: AgentCreateRequest):
    agent = create_agent(name=request.name, role=request.role)
    return agent.__dict__


@app.post("/agents/{agent_id}/assign")
def assign_agent(agent_id: str, activity_name: str):
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    try:
        agent = assign_activity(agent_id=agent_id, activity_name=activity_name)
    except KeyError:
        raise HTTPException(status_code=404, detail="Agent not found")

    return agent.__dict__


@app.get("/agents/{agent_id}")
def get_agent_by_id(agent_id: str):
    agent = get_agent(agent_id)
    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent.__dict__
